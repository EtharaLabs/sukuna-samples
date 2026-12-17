"""Task-local faults for the crew audit, installed into the Notion server process through sitecustomize.

Three deterministic faults on LightNotion.query_database, read from the task's world data
(_faults.json); without that file nothing is installed:

- rate limit: the Nth query in a session fails once with a rate-limit error and a retry interval;
- authorization: queries on the archive actuals database are refused; get_page still serves its records;
- truncation: the roster page that covers a fixed row index is cut at that row and reports no further page.
"""
from __future__ import annotations

import copy
import functools
import importlib.abc
import importlib.util
import json
import os
import sys

TARGETS = {
    "notion",
    "software.LightNotion.notion",
    "pagerduty",
    "software.LightPagerDuty.pagerduty",
    "gmail",
    "software.LightGmail.gmail",
}

_RULE_CACHE: tuple[str, int, dict] | None = None


def _faults() -> dict:
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    path = os.path.join(d, "_faults.json") if d else ""
    if path and os.path.isfile(path):
        with open(path) as fh:
            return json.load(fh)
    return {}


def _rule() -> dict:
    global _RULE_CACHE
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    if not d:
        return {}
    path = os.path.join(d, "_LightNotion.rule.json")
    try:
        st = os.stat(path)
    except OSError:
        return {}
    if _RULE_CACHE is not None and _RULE_CACHE[0] == path and _RULE_CACHE[1] == st.st_mtime_ns:
        return _RULE_CACHE[2]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    _RULE_CACHE = (path, st.st_mtime_ns, data)
    return data


def _trigger_signal_path() -> str:
    return os.environ.get("ATLAS_TRIGGER_SIGNAL", "/tmp/.atlas_triggers.json")


def _apply_pagerduty_ops(session, ops) -> None:
    incidents = getattr(session, "incidents", None)
    if not isinstance(incidents, list):
        return
    world = getattr(session, "_world", None)
    world_incidents = (
        world["incidents"]
        if isinstance(world, dict) and isinstance(world.get("incidents"), list) and world["incidents"] is not incidents
        else None
    )
    for op in ops:
        if not isinstance(op, dict):
            continue
        target_id = op.get("incident_id") or op.get("id")
        fields = op.get("fields")
        if not target_id or not isinstance(fields, dict):
            continue
        for inc in incidents:
            if isinstance(inc, dict) and (inc.get("incident_id") == target_id or inc.get("id") == target_id):
                for k, v in fields.items():
                    inc[k] = copy.deepcopy(v)
        if world_incidents is not None:
            for inc in world_incidents:
                if isinstance(inc, dict) and (inc.get("incident_id") == target_id or inc.get("id") == target_id):
                    for k, v in fields.items():
                        inc[k] = copy.deepcopy(v)


def _apply_gmail_ops(session, msgs) -> None:
    messages = getattr(session, "messages", None)
    if not isinstance(messages, list):
        return
    existing_ids = {m.get("id") for m in messages if isinstance(m, dict)}
    threads = getattr(session, "threads", None)
    for msg in msgs:
        if not isinstance(msg, dict) or not msg.get("id"):
            continue
        if msg["id"] in existing_ids:
            continue
        m = copy.deepcopy(msg)
        body = m.get("body", "")
        subject = m.get("subject", "")
        m.setdefault("thread_id", f"thr-{m['id']}")
        m.setdefault("from_addr", "")
        m.setdefault("to_addr", "")
        m.setdefault("cc_addr", "")
        m.setdefault("subject", subject)
        m.setdefault("body", body)
        m.setdefault("snippet", (body[:140] + "...") if len(body) > 140 else body)
        m.setdefault("date", m.get("internal_date", ""))
        m.setdefault("internal_date", m.get("date", ""))
        m.setdefault("size_estimate", len(body) + len(subject))
        m.setdefault("labels", ["INBOX"])
        m.setdefault("is_unread", True)
        m.setdefault("is_starred", False)
        messages.append(m)
        existing_ids.add(m["id"])
        tid = m.get("thread_id")
        if tid and isinstance(threads, dict):
            bucket = threads.setdefault(tid, [])
            if isinstance(bucket, list) and not any(isinstance(x, dict) and x.get("id") == m["id"] for x in bucket):
                bucket.append(m)
        elif tid and isinstance(threads, list):
            entry = next((t for t in threads if isinstance(t, dict) and t.get("id") == tid), None)
            if entry is None:
                threads.append({"id": tid, "messages": [m]})
            elif isinstance(entry.get("messages"), list) and not any(
                isinstance(x, dict) and x.get("id") == m["id"] for x in entry["messages"]
            ):
                entry["messages"].append(m)


def _sync_cross_triggers(session, app_kind: str) -> None:
    rule = _rule()
    triggers = rule.get("triggers") or []
    if not triggers:
        return
    sig_path = _trigger_signal_path()
    try:
        with open(sig_path, encoding="utf-8") as fh:
            payload = json.load(fh)
    except (OSError, json.JSONDecodeError, ValueError):
        return
    fired = payload.get("fired") if isinstance(payload, dict) else None
    if not isinstance(fired, list) or not fired:
        return
    fired_set = set(fired)
    applied = getattr(session, "_atlas_applied_triggers", None)
    if applied is None:
        applied = set()
        session._atlas_applied_triggers = applied
    for trig in triggers:
        if not isinstance(trig, dict):
            continue
        tid = trig.get("id")
        if not tid or tid not in fired_set or tid in applied:
            continue
        if app_kind == "pagerduty" and trig.get("pagerduty_set"):
            _apply_pagerduty_ops(session, trig["pagerduty_set"])
        elif app_kind == "gmail" and trig.get("gmail_append"):
            _apply_gmail_ops(session, trig["gmail_append"])
        applied.add(tid)


def _wrap_cross_triggers(cls, app_kind: str, methods: tuple[str, ...]) -> None:
    if cls is None or getattr(cls, "_cross_triggers_installed", False):
        return
    for name in methods:
        orig = getattr(cls, name, None)
        if orig is None:
            continue

        def _make_wrapper(fn):
            @functools.wraps(fn)
            def wrapper(self, *args, **kwargs):
                _sync_cross_triggers(self, app_kind)
                return fn(self, *args, **kwargs)
            return wrapper

        setattr(cls, name, _make_wrapper(orig))
    cls._cross_triggers_installed = True


def _patch_notion(cls) -> None:
    faults = _faults()
    if cls is None or not faults or getattr(cls, "_faults_installed", False):
        return
    orig = cls.query_database

    def query_database(self, database_id, filter_status=None, filter_assignee=None, sort_by=None, start_cursor=None, page_size=250):
        n = getattr(self, "_fault_queries", 0) + 1
        self._fault_queries = n
        rl = faults.get("rate_limit", {})
        if n == int(rl.get("call", 0)):
            return {"status": "failed", "output": rl["message"]}
        auth = faults.get("authorization", {})
        if database_id == auth.get("database") and not (filter_status or filter_assignee or sort_by):
            return {"status": "failed", "output": auth["message"]}
        res = orig(self, database_id, filter_status, filter_assignee, sort_by, start_cursor, page_size)
        tr = faults.get("truncation", {})
        if database_id == tr.get("database") and res.get("status") == "ok" and not (filter_status or filter_assignee or sort_by):
            try:
                offset = int(start_cursor) if start_cursor else 0
            except (TypeError, ValueError):
                offset = 0
            total = sum(1 for p in self.pages if p["parent_type"] == "database" and p["parent_id"] == database_id and not p["archived"])
            cut = total - int(tr["rows_hidden"])
            out = res["output"]
            if offset <= cut < offset + len(out["results"]):
                out["results"] = out["results"][: cut - offset]
                out["next_cursor"] = None
                out["has_more"] = False
        return res

    cls.query_database = query_database
    cls._faults_installed = True


def _patch(module) -> None:
    _patch_notion(getattr(module, "NotionSession", None))
    _wrap_cross_triggers(
        getattr(module, "PagerDutySession", None),
        "pagerduty",
        ("list_incidents", "get_incident", "get_session_dict"),
    )
    _wrap_cross_triggers(
        getattr(module, "GmailSession", None),
        "gmail",
        ("list_messages", "get_message", "list_threads", "get_thread", "get_session_dict"),
    )


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name not in TARGETS:
            return None
        sys.meta_path.remove(self)
        try:
            spec = importlib.util.find_spec(name)
        finally:
            sys.meta_path.insert(0, self)
        if spec is None or spec.loader is None:
            return spec
        loader = spec.loader
        orig_exec = loader.exec_module

        def exec_module(module):
            orig_exec(module)
            _patch(module)
        loader.exec_module = exec_module
        return spec


def install() -> None:
    for name in TARGETS:
        if name in sys.modules:
            _patch(sys.modules[name])
    if not any(isinstance(f, _Finder) for f in sys.meta_path):
        sys.meta_path.insert(0, _Finder())
