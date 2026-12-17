"""Task-local faults and cross-app Wave-2 event delivery, installed into Light server processes through atlas_middleware.

Deterministic faults on LightNotion.query_database, read from $COMPLEXMCP_WORLD_DATA/_faults.json:
- rate limit: the Nth query in a session fails once with a rate-limit error;
- authorization: queries on one configured database are refused; get_page still serves its records;
- truncation: the listing page covering a fixed row index stops short with has_more=False.

Cross-app Wave-2 event delivery, read from $COMPLEXMCP_WORLD_DATA/_wave2.json (when present):
- When the configured Notion update trigger fires (e.g. trace report first set to Complete), LightNotion atomically
  writes a private marker file in /tmp (never mounted into the agent container).
- LightGmail and LightMicrosoftTeams idempotently pull the configured Wave-2 inbox / channel messages on any read
  or state dump (get_session_dict) once that marker exists, without logging synthetic tool calls.
"""
from __future__ import annotations

import copy
import importlib.abc
import importlib.util
import json
import os
import sys

TARGETS = {
    "notion", "software.LightNotion.notion",
    "gmail", "software.LightGmail.gmail",
    "microsoft_teams", "software.LightMicrosoftTeams.microsoft_teams",
}


def _world_json(filename: str) -> dict:
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    path = os.path.join(d, filename) if d else ""
    if path and os.path.isfile(path):
        with open(path) as fh:
            return json.load(fh)
    return {}


def _wave2_flag() -> str:
    return os.environ.get("ATLAS_WAVE2_FLAG", "/tmp/atlas_wave2.fired")


def _fire_wave2() -> None:
    flag = _wave2_flag()
    if os.path.exists(flag):
        return
    tmp = f"{flag}.{os.getpid()}.tmp"
    try:
        with open(tmp, "w") as fh:
            fh.write("1\n")
        os.replace(tmp, flag)
    except OSError:
        pass


def _sync_gmail(session, wave2: dict) -> None:
    if getattr(session, "_wave2_applied", False) or not os.path.exists(_wave2_flag()):
        return
    existing = {m["id"] for m in session.messages}
    added = 0
    for msg in wave2.get("gmail_messages", []):
        if msg["id"] not in existing:
            session.messages.append(copy.deepcopy(msg))
            existing.add(msg["id"])
            added += 1
    if added:
        for lbl in getattr(session, "labels", []):
            if lbl.get("id") == "INBOX":
                for k in ("messagesTotal", "messages_total", "threadsTotal", "threads_total"):
                    if k in lbl and isinstance(lbl[k], int):
                        lbl[k] += added
    session._wave2_applied = True


def _sync_teams(session, wave2: dict) -> None:
    if getattr(session, "_wave2_applied", False) or not os.path.exists(_wave2_flag()):
        return
    existing = {m["id"] for m in session.messages}
    for msg in wave2.get("teams_messages", []):
        if msg["id"] not in existing:
            session.messages.append(copy.deepcopy(msg))
            existing.add(msg["id"])
    session._wave2_applied = True


def _patch_notion(module) -> None:
    cls = getattr(module, "NotionSession", None)
    if cls is None or getattr(cls, "_faults_installed", False):
        return
    faults = _world_json("_faults.json")
    wave2 = _world_json("_wave2.json")

    if faults:
        orig_q = cls.query_database

        def query_database(self, database_id, filter_status=None, filter_assignee=None, sort_by=None, start_cursor=None, page_size=50):
            n = getattr(self, "_fault_queries", 0) + 1
            self._fault_queries = n
            rl = faults.get("rate_limit", {})
            if n == int(rl.get("call", 0)):
                return {"status": "failed", "output": rl["message"]}
            auth = faults.get("authorization", {})
            if database_id == auth.get("database"):
                return {"status": "failed", "output": auth["message"]}
            res = orig_q(self, database_id, filter_status, filter_assignee, sort_by, start_cursor, page_size)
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

    trig = wave2.get("trigger") if wave2 else None
    if trig:
        orig_upd = cls.update_page

        def update_page(self, page_id, title=None, archived=None, properties=None):
            res = orig_upd(self, page_id, title=title, archived=archived, properties=properties)
            if res.get("status") == "ok" and page_id == trig.get("page") and isinstance(properties, dict):
                v = properties.get(trig.get("field"))
                v = v.get("value") if isinstance(v, dict) else v
                if str(v) == str(trig.get("value")):
                    _fire_wave2()
            return res

        cls.update_page = update_page

    cls._faults_installed = True


def _patch_gmail(module) -> None:
    cls = getattr(module, "GmailSession", None)
    wave2 = _world_json("_wave2.json")
    if cls is None or not wave2 or not wave2.get("gmail_messages") or getattr(cls, "_wave2_installed", False):
        return
    for name in ("list_messages", "get_message", "list_threads", "get_thread", "list_labels", "get_label", "get_session_dict"):
        orig = getattr(cls, name, None)
        if orig is None:
            continue

        def _wrap(fn):
            def wrapped(self, *a, **k):
                _sync_gmail(self, wave2)
                return fn(self, *a, **k)
            return wrapped

        setattr(cls, name, _wrap(orig))
    cls._wave2_installed = True


def _patch_teams(module) -> None:
    cls = getattr(module, "MicrosoftTeamsSession", None)
    wave2 = _world_json("_wave2.json")
    if cls is None or not wave2 or not wave2.get("teams_messages") or getattr(cls, "_wave2_installed", False):
        return
    for name in ("list_messages", "list_channels", "get_session_dict"):
        orig = getattr(cls, name, None)
        if orig is None:
            continue

        def _wrap(fn):
            def wrapped(self, *a, **k):
                _sync_teams(self, wave2)
                return fn(self, *a, **k)
            return wrapped

        setattr(cls, name, _wrap(orig))
    cls._wave2_installed = True


def _patch(module) -> None:
    _patch_notion(module)
    _patch_gmail(module)
    _patch_teams(module)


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
