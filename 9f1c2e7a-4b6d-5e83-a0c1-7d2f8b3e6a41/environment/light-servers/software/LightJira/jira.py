import random
import re
from typing import Dict, List, Any
from pathlib import Path
import sys
from datetime import datetime

WORK_DIR = Path('.').__str__()
if WORK_DIR not in sys.path:
    sys.path.append(WORK_DIR)

from software.utils import corpus_registry
from software.utils.core import OSConnector, DummyOSConnector, connect_os
from software.utils.world_snapshot import restore_into, seed_mode, resolve_seed
from software.utils.time import TimeMachine

CORPUS_PATH = Path(__file__).resolve().parent / "corpus"


_TRUE_TOKENS = {"true", "1", "yes"}
_FALSE_TOKENS = {"false", "0", "no"}


def _strict_int(v) -> int:
    return int(str(v).strip())


def _strict_bool(v) -> bool:
    token = str(v).strip().lower()
    if token in _TRUE_TOKENS:
        return True
    if token in _FALSE_TOKENS:
        return False
    return False


def _opt_int(v, default=None):
    if v is None or (isinstance(v, str) and v.strip() == ""):
        return default
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return default


def _opt_str(v, default=""):
    if v is None:
        return default
    return str(v)


# Workflow: status name -> {transition_id: target_status}
_WORKFLOW = {
    "To Do": {"11": "In Progress"},
    "In Progress": {"21": "Done", "31": "To Do"},
    "Done": {"41": "In Progress"},
}

_STATUS_CATEGORY = {
    "To Do": {"id": 2, "key": "new", "name": "To Do"},
    "In Progress": {"id": 4, "key": "indeterminate", "name": "In Progress"},
    "Done": {"id": 3, "key": "done", "name": "Done"},
}


# --- JQL ------------------------------------------------------------------
# The JQL search evaluates: `field = value`, `field != value`, `field ~ text` (summary, description, text),
# `field IN (a, b)` and `field NOT IN (a, b)`, joined by AND and OR (AND binds tighter) and grouped with parentheses,
# then an optional ORDER BY. Values compare case-insensitively, quoted or bare. Anything else is refused with the clause
# it cannot evaluate, so no part of a query is ever silently ignored.
_JQL_ATTR = {"project": "project_key", "status": "status", "key": "key", "issuekey": "key", "issuetype": "issue_type",
             "type": "issue_type", "priority": "priority", "summary": "summary", "description": "description"}
_JQL_FIELDS = set(_JQL_ATTR) | {"assignee", "reporter", "text"}
_JQL_TEXT_FIELDS = {"summary", "description", "text"}
_JQL_ORDER_FIELDS = set(_JQL_ATTR) | {"created", "updated"}
_JQL_TOKEN = re.compile(r"""\s*(?:(?P<punct>[(),])|(?P<op>!=|=|~)|"(?P<dq>(?:[^"\\]|\\.)*)"|'(?P<sq>(?:[^'\\]|\\.)*)'|(?P<word>[^\s(),=!~"']+))""")


class _JqlUnsupported(ValueError):
    """A part of a JQL query the search cannot evaluate; the message is that part as written."""


class _Jql:
    def __init__(self, session, jql: str):
        self.session, self.jql, self.toks, self.i = session, jql, [], 0
        pos = 0
        while jql[pos:].strip():
            m = _JQL_TOKEN.match(jql, pos)
            if not m:
                raise _JqlUnsupported(jql[pos:].strip())
            kind, text = m.lastgroup, m.group(m.lastgroup)
            if kind in ("dq", "sq"):
                kind, text = "str", re.sub(r"\\(.)", r"\1", text)
            self.toks.append((kind, text, m.end() - len(m.group(0).lstrip()), m.end()))
            pos = m.end()

    def run(self, issues):
        pred = self._or() if self.toks and not self._at("ORDER") else None
        order = self._order() if self._at("ORDER") else []
        if self.i < len(self.toks):
            raise self._unsupported(self.i)
        out = [i for i in issues if pred is None or pred(i)]
        for field, desc in reversed(order):
            out.sort(key=lambda i, f=field: self._sort_key(i, f), reverse=desc)
        return out

    def _at(self, *words):
        """The next token when it is one of these keywords (unquoted, any case) or punctuation/operators, else None."""
        if self.i < len(self.toks):
            kind, text = self.toks[self.i][:2]
            if (kind == "word" and text.upper() in words) or (kind in ("punct", "op") and text in words):
                return text.upper()
        return None

    def _unsupported(self, start):
        """The query text from token `start` to the end of its clause (the next AND, OR or ORDER outside parentheses)."""
        depth, end = 0, start
        while end < len(self.toks):
            kind, text = self.toks[end][:2]
            if kind == "punct" and text in "()":
                depth += 1 if text == "(" else -1
                if depth < 0:
                    break
            elif kind == "word" and depth == 0 and end > start and text.upper() in ("AND", "OR", "ORDER"):
                break
            end += 1
        end = max(end, start + 1)
        return _JqlUnsupported(self.jql[self.toks[start][2]:self.toks[end - 1][3]])

    def _or(self):
        parts = [self._and()]
        while self._at("OR"):
            self.i += 1
            parts.append(self._and())
        return parts[0] if len(parts) == 1 else (lambda issue: any(p(issue) for p in parts))

    def _and(self):
        parts = [self._factor()]
        while self._at("AND"):
            self.i += 1
            parts.append(self._factor())
        return parts[0] if len(parts) == 1 else (lambda issue: all(p(issue) for p in parts))

    def _factor(self):
        if not self._at("("):
            return self._clause()
        start = self.i
        self.i += 1
        inner = self._or()
        if not self._at(")"):
            raise self._unsupported(start)
        self.i += 1
        return inner

    def _value(self, start):
        if self.i >= len(self.toks) or self.toks[self.i][0] not in ("str", "word") \
                or (self.toks[self.i][0] == "word" and self.toks[self.i][1].upper() in ("AND", "OR", "ORDER")):
            raise self._unsupported(start)
        self.i += 1
        if self.toks[self.i - 1][0] == "word" and self._at("("):  # a JQL function such as currentUser()
            raise self._unsupported(start)
        return self.toks[self.i - 1][1].lower()

    def _clause(self):
        start = self.i
        if self.i >= len(self.toks) or self.toks[self.i][0] != "word" or self.toks[self.i][1].lower() not in _JQL_FIELDS:
            raise self._unsupported(start)
        field = self.toks[self.i][1].lower()
        self.i += 1
        negate = bool(self._at("NOT"))
        self.i += negate
        if self._at("IN"):
            self.i += 1
            if not self._at("("):
                raise self._unsupported(start)
            self.i += 1
            wanted = [self._value(start)]
            while self._at(","):
                self.i += 1
                wanted.append(self._value(start))
            if not self._at(")"):
                raise self._unsupported(start)
            self.i += 1
            op = "in"
        elif not negate and self._at("=", "!=", "~"):
            op = self.toks[self.i][1]
            self.i += 1
            wanted = [self._value(start)]
            if op == "~" and field not in _JQL_TEXT_FIELDS:
                raise self._unsupported(start)
        else:
            raise self._unsupported(start)

        def match(issue):
            have = [str(v).lower() for v in self.session._jql_values(issue, field) if v]
            hit = any(w in h for w in wanted for h in have) if op == "~" else any(w in have for w in wanted)
            return hit != (negate or op == "!=")
        return match

    def _order(self):
        start = self.i
        self.i += 1
        if not self._at("BY"):
            raise self._unsupported(start)
        self.i += 1
        order = []
        while True:
            if self.i >= len(self.toks) or self.toks[self.i][0] != "word" or self.toks[self.i][1].lower() not in _JQL_ORDER_FIELDS:
                raise self._unsupported(start)
            field = self.toks[self.i][1].lower()
            self.i += 1
            direction = self._at("ASC", "DESC")
            self.i += bool(direction)
            order.append((field, direction == "DESC"))
            if not self._at(","):
                return order
            self.i += 1

    def _sort_key(self, issue, field):
        if field in ("key", "issuekey"):
            project, _, number = issue["key"].partition("-")
            return project, int(number) if number.isdigit() else 0
        if field in ("created", "updated"):
            return str(issue[field] or "")
        return str(issue[_JQL_ATTR[field]] or "").lower()


class JiraSession:
    """Deterministic sandbox for the Jira mock, ported from the FastAPI service.

    State is loaded from the corpus at init; subsequent calls read and mutate the
    in-memory tables so repeated calls within a session stay consistent.
    """

    def __init__(self, os_cfg, seed=None):
        # Seedless: world loaded verbatim from a frozen snapshot next to
        # this module; `seed` is accepted for client compat and ignored.
        if seed_mode():
            # Seed architecture: world rolled from a seed (re-armed).
            self.rng = random.Random(resolve_seed(seed))
            self.os = connect_os(os_cfg)
            self.time_machine = TimeMachine(rng=self.rng)

            info = corpus_registry.load(CORPUS_PATH / "jira.yaml")

            self.projects: List[Dict[str, Any]] = [
                {**p, "id": p["id"]} for p in info.get("projects", [])
            ]
            self.users: List[Dict[str, Any]] = [
                {**u, "active": _strict_bool(u.get("active"))} for u in info.get("users", [])
            ]
            self.boards: List[Dict[str, Any]] = [
                {**b, "id": _strict_int(b["id"])} for b in info.get("boards", [])
            ]
            self.sprints: List[Dict[str, Any]] = [
                {
                    **s,
                    "id": _strict_int(s["id"]),
                    "board_id": _strict_int(s["board_id"]),
                    "start_date": _opt_str(s.get("start_date"), default="") or None,
                    "end_date": _opt_str(s.get("end_date"), default="") or None,
                }
                for s in info.get("sprints", [])
            ]
            self.issues: List[Dict[str, Any]] = [
                {
                    **i,
                    "id": i["id"],
                    "sprint_id": _opt_int(i.get("sprint_id"), default=0),
                    "story_points": _opt_int(i.get("story_points"), default=0),
                    "assignee": _opt_str(i.get("assignee"), default="") or None,
                }
                for i in info.get("issues", [])
            ]
            from software.utils.world_data import hydrate as _hydrate_world_data
            _hydrate_world_data(self, 'LightJira')
        else:
            # Seedless: world loaded verbatim from the frozen snapshot.
            restore_into(self, Path(__file__).resolve().parent / "world.pkl")
            self.os = connect_os(os_cfg)

    def get_session_dict(self):
        return {"issues": self.issues}

    # --- helpers -----------------------------------------------------------
    def _now(self) -> str:
        return self.os.now()

    def uuid(self) -> str:
        alphabet = "0123456789"
        return ''.join(self.rng.choices(alphabet, k=16))

    def _user_obj(self, account_id):
        u = next((x for x in self.users if x["account_id"] == account_id), None)
        if not u:
            return None
        return {
            "accountId": u["account_id"],
            "displayName": u["display_name"],
            "emailAddress": u["email"],
            "active": u["active"],
        }

    def _serialize_issue(self, i):
        status_cat = _STATUS_CATEGORY.get(i["status"], _STATUS_CATEGORY["To Do"])
        return {
            "id": i["id"],
            "key": i["key"],
            "fields": {
                "summary": i["summary"],
                "description": i["description"],
                "issuetype": {"name": i["issue_type"]},
                "project": {"key": i["project_key"]},
                "status": {"name": i["status"], "statusCategory": status_cat},
                "priority": {"name": i["priority"]},
                "assignee": self._user_obj(i["assignee"]) if i["assignee"] else None,
                "reporter": self._user_obj(i["reporter"]),
                "customfield_10016": i["story_points"],
                "created": i["created"],
                "updated": i["updated"],
            },
        }

    def _serialize_project(self, p):
        return {
            "id": p["id"],
            "key": p["key"],
            "name": p["name"],
            "projectTypeKey": p["project_type_key"],
            "lead": self._user_obj(p["lead"]),
            "description": p["description"],
        }

    def _next_issue_key(self, project_key):
        nums = []
        for i in self.issues:
            if i["project_key"] == project_key and "-" in i["key"]:
                try:
                    nums.append(int(i["key"].split("-")[1]))
                except ValueError:
                    pass
        return f"{project_key}-{max(nums, default=100) + 1}"

    # --- API methods -------------------------------------------------------
    def list_projects(self) -> Dict[str, Any]:
        return {"status": "ok", "output": [self._serialize_project(p) for p in self.projects]}

    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        for i in self.issues:
            if i["key"] == issue_key:
                return {"status": "ok", "output": self._serialize_issue(i)}
        return {"status": "failed", "output": f"Issue {issue_key} does not exist"}

    def create_issue(self, project_key: str, summary: str, issue_type: str = "Task",
                     description: str = "", priority: str = "Medium",
                     assignee: str | None = None, reporter: str = "user-amelia") -> Dict[str, Any]:
        proj = next((p for p in self.projects if p["key"] == project_key), None)
        if not proj:
            return {"status": "failed", "output": f"Project {project_key} not found"}
        if assignee and not any(u["account_id"] == assignee for u in self.users):
            return {"status": "failed", "output": "Invalid assignee"}
        key = self._next_issue_key(project_key)
        new_id = str(max(int(i["id"]) for i in self.issues) + 1)
        issue = {
            "id": new_id,
            "key": key,
            "project_key": project_key,
            "issue_type": issue_type,
            "summary": summary,
            "description": description or "",
            "status": "To Do",
            "priority": priority,
            "assignee": assignee,
            "reporter": reporter,
            "sprint_id": None,
            "story_points": None,
            "created": self._now(),
            "updated": self._now(),
        }
        self.issues.append(issue)
        return {"status": "ok", "output": {"id": new_id, "key": key, "self": f"/rest/api/3/issue/{new_id}"}}

    def update_issue(self, issue_key: str, summary: str | None = None, description: str | None = None,
                     priority: str | None = None, assignee: str | None = None) -> Dict[str, Any]:
        for idx, issue in enumerate(self.issues):
            if issue["key"] == issue_key:
                if summary is not None:
                    self.issues[idx]["summary"] = summary
                if description is not None:
                    self.issues[idx]["description"] = description
                if priority is not None:
                    self.issues[idx]["priority"] = priority
                if assignee is not None:
                    self.issues[idx]["assignee"] = assignee or None
                self.issues[idx]["updated"] = self._now()
                return {"status": "ok", "output": {"key": issue_key, "updated": True}}
        return {"status": "failed", "output": f"Issue {issue_key} does not exist"}

    def get_transitions(self, issue_key: str) -> Dict[str, Any]:
        issue = next((i for i in self.issues if i["key"] == issue_key), None)
        if not issue:
            return {"status": "failed", "output": f"Issue {issue_key} does not exist"}
        transitions = []
        for tid, target in _WORKFLOW.get(issue["status"], {}).items():
            transitions.append({"id": tid, "name": f"To {target}", "to": {"name": target}})
        return {"status": "ok", "output": {"transitions": transitions}}

    def transition_issue(self, issue_key: str, transition_id: str) -> Dict[str, Any]:
        for idx, issue in enumerate(self.issues):
            if issue["key"] == issue_key:
                allowed = _WORKFLOW.get(issue["status"], {})
                if transition_id not in allowed:
                    return {"status": "failed", "output": f"Transition {transition_id} not valid from {issue['status']}"}
                self.issues[idx]["status"] = allowed[transition_id]
                self.issues[idx]["updated"] = self._now()
                return {"status": "ok", "output": {"key": issue_key, "status": allowed[transition_id], "transitioned": True}}
        return {"status": "failed", "output": f"Issue {issue_key} does not exist"}

    def _jql_values(self, issue, field):
        """The issue's values a JQL field compares against (field is one of _JQL_FIELDS)."""
        if field in ("assignee", "reporter"):
            user = self._user_obj(issue[field]) if issue[field] else None
            return [issue[field], user and user["displayName"], user and user["emailAddress"]]
        if field == "text":
            return [issue["summary"], issue["description"]]
        return [issue[_JQL_ATTR[field]]]

    def search(self, jql: str | None = None, max_results: int = 50) -> Dict[str, Any]:
        try:
            matches = _Jql(self, jql or "").run(list(self.issues))
        except _JqlUnsupported as exc:
            return {"status": "failed", "output": f"unsupported JQL: {exc}"}
        results = matches[:max_results]
        return {"status": "ok", "output": {
            "expand": "schema,names",
            "startAt": 0,
            "maxResults": max_results,
            "total": len(matches),
            "issues": [self._serialize_issue(i) for i in results],
        }}

    def list_boards(self) -> Dict[str, Any]:
        return {"status": "ok", "output": {
            "maxResults": 50,
            "startAt": 0,
            "total": len(self.boards),
            "values": [
                {"id": b["id"], "name": b["name"], "type": b["type"],
                 "location": {"projectKey": b["project_key"]}}
                for b in self.boards
            ],
        }}

    def list_sprints(self, board_id: int, state: str | None = None) -> Dict[str, Any]:
        if not any(b["id"] == board_id for b in self.boards):
            return {"status": "failed", "output": f"Board {board_id} not found"}
        sprints = [s for s in self.sprints if s["board_id"] == board_id]
        if state:
            sprints = [s for s in sprints if s["state"] == state]
        return {"status": "ok", "output": {
            "maxResults": 50,
            "startAt": 0,
            "total": len(sprints),
            "values": [
                {"id": s["id"], "name": s["name"], "state": s["state"],
                 "originBoardId": s["board_id"], "startDate": s["start_date"],
                 "endDate": s["end_date"], "goal": s["goal"]}
                for s in sprints
            ],
        }}


    def delete_issue(self, issue_key: str) -> Dict[str, Any]:
        for idx, issue in enumerate(self.issues):
            if issue["key"] == issue_key:
                self.issues.pop(idx)
                return {"status": "ok", "output": {"key": issue_key, "deleted": True}}
        return {"status": "failed", "output": f"Issue {issue_key} does not exist"}


if __name__ == "__main__":
    s = JiraSession(seed=12)
    print(s.list_projects())
    print(s.list_boards())
