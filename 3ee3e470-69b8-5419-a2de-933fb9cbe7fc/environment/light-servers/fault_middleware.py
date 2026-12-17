"""Task-local faults for the response audit, installed into the server processes through sitecustomize.

Every fault is deterministic and read from the task's world data (_faults.json); without that
file nothing is installed.

Three faults land on LightNotion.query_database:

- rate limit: the Nth query on the server's one world fails once with a rate-limit error and a retry interval;
- authorization: queries on the archive actuals database are refused; get_page still serves its records;
- truncation: the roster page that covers a fixed row index is cut at that row and reports no further page.

One fault lands on a whole app rather than one call, and models a vendor withdrawing a tool part
way through a long job:

- retirement: the app's world tools are counted as they serve. Once the count passes the
  configured threshold, every further call to the named tool answers with a withdrawal notice
  instead of records. A second tool on the same app has served the same records from the start
  and is left alone; the notice does not say which one it is, because finding it is the work.

The retirement counter is a module global, one entry per app. Each app runs as its own single
server process, so a process-wide count is a per-app count.
"""
from __future__ import annotations

import importlib.abc
import importlib.util
import json
import os
import sys

NOTION_TARGETS = {"notion", "software.LightNotion.notion"}
MONDAY_TARGETS = {"monday", "software.LightMonday.monday"}
CALENDAR_TARGETS = {"google_calendar", "software.LightGoogleCalendar.google_calendar"}
OUTLOOK_TARGETS = {"outlook", "software.LightOutlook.outlook"}
SLACK_TARGETS = {"slack", "software.LightSlack.slack"}
TARGETS = NOTION_TARGETS | MONDAY_TARGETS | CALENDAR_TARGETS | OUTLOOK_TARGETS | SLACK_TARGETS

NEVER_COUNTED = {"get_session_dict", "uuid"}
TRIGGER_BUS_PATH = "/tmp/.atlas_trigger_bus.json"

_served: dict = {}


def _faults() -> dict:
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    path = os.path.join(d, "_faults.json") if d else ""
    if path and os.path.isfile(path):
        with open(path) as fh:
            return json.load(fh)
    return {}


def _cross_app_rules() -> dict:
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    path = os.path.join(d, "_cross_app_rules.json") if d else ""
    if path and os.path.isfile(path):
        with open(path) as fh:
            return json.load(fh)
    return {}


def _patch_notion(module, faults) -> None:
    cls = getattr(module, "NotionSession", None)
    if cls is None or getattr(cls, "_faults_installed", False):
        return
    orig = cls.query_database
    orig_update = cls.update_page
    orig_get = cls.get_page

    def query_database(self, database_id, filter_status=None, filter_assignee=None, sort_by=None, start_cursor=None, page_size=50):
        n = getattr(self, "_fault_queries", 0) + 1
        self._fault_queries = n
        rl = faults.get("rate_limit", {})
        if n == int(rl.get("call", 0)):
            return {"status": "failed", "output": rl["message"]}
        auth = faults.get("authorization", {})
        if database_id == auth.get("database"):
            return {"status": "failed", "output": auth["message"]}
        res = orig(self, database_id, filter_status, filter_assignee, sort_by, start_cursor, page_size)
        if res.get("status") == "ok":
            pending = getattr(self, "_conflict_pending", None)
            if pending:
                for p in res.get("output", {}).get("results", []):
                    pending.discard(p.get("id"))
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

    def get_page(self, page_id):
        pending = getattr(self, "_conflict_pending", None)
        if pending:
            pending.discard(page_id)
        return orig_get(self, page_id)

    def update_page(self, page_id, title=None, archived=None, properties=None):
        cf = faults.get("conflict", {})
        call_n = int(cf.get("call", 0) or 0)
        if call_n > 0:
            pending = getattr(self, "_conflict_pending", None)
            if pending is None:
                pending = set()
                self._conflict_pending = pending
            if page_id in pending:
                msg = str(cf.get("message", "409 conflict: stale Version on page {page_id}; re-read with get_page before retrying.")).format(page_id=page_id)
                return {"status": "failed", "output": msg}
            u = getattr(self, "_conflict_updates", 0) + 1
            self._conflict_updates = u
            if u == call_n:
                pending.add(page_id)
                msg = str(cf.get("message", "409 conflict: stale Version on page {page_id}; re-read with get_page before retrying.")).format(page_id=page_id)
                return {"status": "failed", "output": msg}
        return orig_update(self, page_id, title, archived, properties)

    cls.query_database = query_database
    cls.get_page = get_page
    cls.update_page = update_page
    cls._faults_installed = True


def _install_retirement(cls, app: str, plan: dict) -> None:
    """Count the app's world tools, then answer the retired one once the count is past its threshold.

    Every public method of the session class is wrapped, so the threshold is reached by any mix of
    calls rather than by repeating one tool. A wrapped method takes its call through *args and
    **kwargs: the platform has already validated the arguments by this point, and passing them
    straight through keeps a tool's own signature the only description of it that matters.
    """
    retired = plan.get("tool", "")
    after = int(plan.get("after_call", 0) or 0)
    notice = plan.get("message", "")
    if not retired or not hasattr(cls, retired) or after <= 0 or not notice:
        return
    _served.setdefault(app, 0)

    def wrap(name, func):
        def counted(self, *args, **kwargs):
            _served[app] = _served.get(app, 0) + 1
            if name == retired and _served[app] > after:
                return {"status": "failed", "output": notice}
            return func(self, *args, **kwargs)

        counted.__name__ = name
        return counted

    for name in sorted(vars(cls)):
        if name.startswith("_") or name in NEVER_COUNTED:
            continue
        func = vars(cls)[name]
        if callable(func):
            setattr(cls, name, wrap(name, func))


def _patch_monday(module, faults) -> None:
    cls = getattr(module, "MondaySession", None)
    plan = faults.get("retirement", {})
    if cls is None or getattr(cls, "_faults_installed", False):
        return
    if plan.get("app") == "LightMonday":
        _install_retirement(cls, "LightMonday", plan)
    cls._faults_installed = True


def _sync_cross_app(session, app_name: str, rules: dict) -> None:
    trigs = [t for t in rules.get("triggers", []) if t.get("app") == app_name]
    if not trigs or not os.path.isfile(TRIGGER_BUS_PATH):
        return
    try:
        with open(TRIGGER_BUS_PATH, encoding="utf-8") as fh:
            bus = json.load(fh)
    except (OSError, ValueError):
        return
    close_creates = int(bus.get("close_creates", 0) or 0)
    for trig in trigs:
        if close_creates < int(trig.get("close_count", 999999)):
            continue
        if app_name == "LightGoogleCalendar":
            ev = trig.get("append_event")
            if ev and not any(e.get("id") == ev.get("id") for e in session.events):
                session.events.append(dict(ev))
        elif app_name == "LightOutlook":
            msg = trig.get("append_message")
            if msg and not any(m.get("id") == msg.get("id") for m in session.messages):
                session.messages.append(dict(msg))
        elif app_name == "LightSlack":
            msg = trig.get("append_message")
            if msg and not any(m.get("ts") == msg.get("ts") for m in session.messages):
                session.messages.append(dict(msg))


def _patch_cross_app(cls, app_name: str, methods: tuple, rules: dict) -> None:
    if cls is None or getattr(cls, "_cross_app_installed", False):
        return
    for name in methods:
        orig = getattr(cls, name, None)
        if not callable(orig):
            continue

        def wrap(fn):
            def wrapped(self, *args, **kwargs):
                _sync_cross_app(self, app_name, rules)
                return fn(self, *args, **kwargs)
            wrapped.__name__ = fn.__name__
            return wrapped

        setattr(cls, name, wrap(orig))
    cls._cross_app_installed = True


def _patch(module) -> None:
    faults = _faults()
    if faults:
        if getattr(module, "NotionSession", None) is not None:
            _patch_notion(module, faults)
        if getattr(module, "MondaySession", None) is not None:
            _patch_monday(module, faults)
    rules = _cross_app_rules()
    if rules:
        if getattr(module, "GoogleCalendarSession", None) is not None:
            _patch_cross_app(module.GoogleCalendarSession, "LightGoogleCalendar",
                             ("list_events", "get_event", "freebusy", "get_session_dict"), rules)
        if getattr(module, "OutlookSession", None) is not None:
            _patch_cross_app(module.OutlookSession, "LightOutlook",
                             ("list_messages", "get_message", "get_session_dict"), rules)
        if getattr(module, "SlackSession", None) is not None:
            _patch_cross_app(module.SlackSession, "LightSlack",
                             ("conversations_history", "conversations_replies", "search_messages", "get_session_dict"),
                             rules)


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
