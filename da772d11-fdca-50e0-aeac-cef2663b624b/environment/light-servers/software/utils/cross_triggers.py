"""Cross-app trigger state propagation for light-servers.

When LightNotion fires a task trigger defined in
``$COMPLEXMCP_WORLD_DATA/_LightNotion.rule.json``, its trigger id is recorded
atomically to a shared state file (``$ATLAS_TRIGGER_STATE`` or
``/tmp/atlas_fired_triggers.json``). Other light-server processes
(LightServiceNow, LightGmail, LightConfluence, LightGoogleCalendar) call
``apply(app_name, session)`` on reads and ``get_session_dict()`` to materialize
any ``cross`` operations belonging to that app for triggers that have fired.

When ``COMPLEXMCP_WORLD_DATA`` is empty/unset or ``_LightNotion.rule.json``
does not exist, every function in this module is a strict no-op.
"""
from __future__ import annotations

import copy
import json
import os
import tempfile
from typing import Any, Dict, List, Set

_RULE_CACHE: Dict[str, Any] = {"path": "", "mtime_ns": None, "data": {}}


def _rule_path() -> str:
    d = os.environ.get("COMPLEXMCP_WORLD_DATA", "").strip()
    if not d:
        return ""
    p = os.path.join(d, "_LightNotion.rule.json")
    return p if os.path.isfile(p) else ""


def _load_rule() -> Dict[str, Any]:
    path = _rule_path()
    if not path:
        return {}
    try:
        st = os.stat(path)
    except OSError:
        return {}
    if _RULE_CACHE["path"] == path and _RULE_CACHE["mtime_ns"] == st.st_mtime_ns:
        return _RULE_CACHE["data"]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    _RULE_CACHE["path"] = path
    _RULE_CACHE["mtime_ns"] = st.st_mtime_ns
    _RULE_CACHE["data"] = data
    return data


def _state_path() -> str:
    return os.environ.get("ATLAS_TRIGGER_STATE", "/tmp/atlas_fired_triggers.json")


def _read_fired_list(path: str) -> List[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("fired"), list):
            return [str(x) for x in data["fired"]]
    except (OSError, ValueError):
        pass
    return []


def fired_ids() -> Set[str]:
    """Return the set of trigger ids currently recorded as fired."""
    if not _load_rule():
        return set()
    return set(_read_fired_list(_state_path()))


def record_fired(tid: str) -> None:
    """Atomically add ``tid`` to ``{"fired": [...]}`` in the trigger state file."""
    if not _load_rule():
        return
    tid = str(tid)
    state_path = _state_path()
    existing = _read_fired_list(state_path)
    if tid in existing:
        return
    updated = existing + [tid]
    parent = os.path.dirname(os.path.abspath(state_path))
    os.makedirs(parent, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            dir=parent,
            prefix=".atlas_fired_",
            suffix=".tmp",
            delete=False,
            encoding="utf-8",
        ) as fh:
            tmp_path = fh.name
            json.dump({"fired": updated}, fh)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, state_path)
        tmp_path = None
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def _apply_op(app_name: str, session: Any, op: Dict[str, Any]) -> None:
    kind = op.get("op")
    if app_name == "LightServiceNow" and kind == "update_incident":
        incidents = getattr(session, "incidents", None)
        if not isinstance(incidents, list):
            return
        sys_id = op.get("sys_id")
        number = op.get("number")
        target = None
        if sys_id:
            target = next((r for r in incidents if r.get("sys_id") == sys_id), None)
        if target is None and number:
            target = next((r for r in incidents if r.get("number") == number), None)
        if target is not None:
            for k, v in (op.get("fields") or {}).items():
                target[k] = copy.deepcopy(v)

    elif app_name == "LightGmail" and kind == "add_message":
        raw_msg = op.get("message")
        if not isinstance(raw_msg, dict) or not raw_msg.get("id"):
            return
        msg = copy.deepcopy(raw_msg)
        thread = op.get("thread")
        if isinstance(thread, dict) and thread.get("id"):
            msg.setdefault("thread_id", thread["id"])
        msg.setdefault("thread_id", f"thr-{msg['id']}")
        msg.setdefault("cc_addr", "")
        msg.setdefault("labels", ["INBOX"])
        msg.setdefault("is_unread", False)
        msg.setdefault("is_starred", False)
        msg.setdefault("body", "")
        msg.setdefault("subject", "")
        msg.setdefault("from_addr", "")
        msg.setdefault("to_addr", "")
        msg.setdefault("date", msg.get("internal_date", ""))
        msg.setdefault("internal_date", msg.get("date", ""))
        msg.setdefault("snippet", msg["body"][:90])
        msg.setdefault("size_estimate", len(msg["body"]) + len(msg["subject"]))

        messages = getattr(session, "messages", None)
        if isinstance(messages, list):
            if not any(m.get("id") == msg["id"] for m in messages):
                messages.append(msg)

        threads = getattr(session, "threads", None)
        if isinstance(thread, dict) and isinstance(threads, list):
            tid_val = thread.get("id") or msg["thread_id"]
            existing_thr = next((t for t in threads if t.get("id") == tid_val), None)
            if existing_thr is not None:
                if isinstance(existing_thr.get("message_ids"), list):
                    if msg["id"] not in existing_thr["message_ids"]:
                        existing_thr["message_ids"].append(msg["id"])
                elif isinstance(existing_thr.get("messages"), list):
                    if msg["id"] not in existing_thr["messages"]:
                        existing_thr["messages"].append(msg["id"])
            else:
                threads.append(copy.deepcopy(thread))

    elif app_name == "LightConfluence" and kind == "update_content":
        pages = getattr(session, "pages", None)
        if not isinstance(pages, list):
            return
        content_id = op.get("content_id")
        target = next((p for p in pages if p.get("id") == content_id), None)
        if target is not None:
            if "body" in op and op["body"] is not None:
                target["body"] = op["body"]
            if "title" in op and op["title"] is not None:
                target["title"] = op["title"]
            if "status" in op and op["status"] is not None:
                target["status"] = op["status"]
            if op.get("version_bump"):
                cur = target.get("version", 1)
                if isinstance(cur, dict):
                    cur["number"] = int(cur.get("number", 1)) + 1
                else:
                    try:
                        target["version"] = int(cur) + 1
                    except (TypeError, ValueError):
                        target["version"] = 2

    elif app_name == "LightGoogleCalendar" and kind == "update_event":
        events = getattr(session, "events", None)
        if not isinstance(events, list):
            return
        event_id = op.get("event_id")
        calendar_id = op.get("calendar_id")
        fields = op.get("fields") or {}
        for ev in events:
            if ev.get("id") != event_id:
                continue
            if calendar_id and ev.get("calendar_id") != calendar_id:
                continue
            for k, v in fields.items():
                ev[k] = copy.deepcopy(v)
            break


def apply(app_name: str, session: Any) -> None:
    """Apply any fired cross-app trigger operations for ``app_name`` onto ``session``."""
    rule = _load_rule()
    if not rule:
        return
    fired = fired_ids()
    if not fired:
        return
    applied = getattr(session, "_cross_applied", None)
    if applied is None:
        applied = set()
        session._cross_applied = applied
    for trig in rule.get("triggers", []):
        tid = str(trig.get("id", ""))
        key = (tid, app_name)
        if not tid or tid not in fired or key in applied:
            continue
        applied.add(key)
        for op in trig.get("cross", []):
            if not isinstance(op, dict) or op.get("app") != app_name:
                continue
            _apply_op(app_name, session, op)
