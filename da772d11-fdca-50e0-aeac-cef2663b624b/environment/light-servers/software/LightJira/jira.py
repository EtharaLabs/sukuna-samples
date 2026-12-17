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

# The JQL subset search() evaluates: `field = value` and `field IN (a, b)` on the fields below (case-insensitive, values
# quoted or bare), joined by AND / OR with parentheses, then an optional ORDER BY. Any other clause fails the search as
# "unsupported JQL: <clause>"; a clause is never skipped, so a search never answers ok with results it did not filter.
_JQL_FIELDS = {"project": "project_key", "status": "status", "key": "key", "issuekey": "key",
               "assignee": "assignee", "issuetype": "issue_type", "type": "issue_type"}
_JQL_ORDER = {**_JQL_FIELDS, "created": "created", "updated": "updated"}
_JQL_STOP = ("AND", "OR", "ORDER")
_JQL_TOKEN = re.compile(r"""\s*(?:"(?P<dq>[^"]*)"|'(?P<sq>[^']*)'|(?P<op>!=|!~|<=|>=|[=~<>(),])|(?P<word>[^\s"'=!~<>(),]+))""")


class _JQLError(ValueError):
    pass


class _JQL:
    """Recursive-descent parser for the subset above. parse() returns (match, order): match(values) is True when an
    issue matches, values(attr) giving the issue's lowercase values for an attribute; order is [(attr, descending)]."""

    def __init__(self, jql: str):
        self.jql, self.toks, self.i = jql, [], 0
        pos = 0
        while jql[pos:].strip():
            m = _JQL_TOKEN.match(jql, pos)
            if not m:
                raise _JQLError(jql[pos:].strip())
            start, pos = m.end() - len(m.group(0).lstrip()), m.end()
            quoted = m.group("dq") if m.group("dq") is not None else m.group("sq")
            kind = "value" if quoted is not None else "op" if m.group("op") else "word"
            self.toks.append((kind, quoted if quoted is not None else m.group(kind), start, pos))

    def parse(self):
        match = (lambda values: True) if not self.toks or self._at("ORDER") else self._or()
        order = self._order() if self._at("ORDER") else []
        if self.i < len(self.toks):
            raise _JQLError(self._clause(self.i))
        return match, order

    def _at(self, *words):
        return self.i < len(self.toks) and self.toks[self.i][0] != "value" and self.toks[self.i][1].upper() in words

    def _clause(self, s):
        """The text of the clause that starts at token s, up to the next AND / OR / ORDER outside its brackets."""
        if s >= len(self.toks):
            return self.jql.strip()
        e, depth = s, 0
        while e < len(self.toks):
            kind, text = self.toks[e][:2]
            if kind == "word" and text.upper() in _JQL_STOP and depth == 0 and e > s:
                break
            depth += {"(": 1, ")": -1}.get(text, 0) if kind == "op" else 0
            if depth < 0:
                break
            e += 1
        return self.jql[self.toks[s][2]:self.toks[max(e, s + 1) - 1][3]]

    def _or(self):
        terms = [self._and()]
        while self._at("OR"):
            self.i += 1
            terms.append(self._and())
        return lambda values: any(t(values) for t in terms)

    def _and(self):
        terms = [self._term()]
        while self._at("AND"):
            self.i += 1
            terms.append(self._term())
        return lambda values: all(t(values) for t in terms)

    def _term(self):
        s = self.i
        if self._at("("):
            self.i += 1
            inner = self._or()
            if not self._at(")"):
                raise _JQLError(self._clause(s))
            self.i += 1
            return inner
        field = self.toks[s][1].lower() if s < len(self.toks) and self.toks[s][0] == "word" else None
        self.i += 1
        if field in _JQL_FIELDS and self._at("="):
            self.i += 1
            wanted = [self._value(s)]
        elif field in _JQL_FIELDS and self._at("IN"):
            self.i += 1
            if not self._at("("):
                raise _JQLError(self._clause(s))
            self.i += 1
            wanted = [self._value(s)]
            while self._at(","):
                self.i += 1
                wanted.append(self._value(s))
            if not self._at(")"):
                raise _JQLError(self._clause(s))
            self.i += 1
        else:
            raise _JQLError(self._clause(s))
        attr, wanted = _JQL_FIELDS[field], {w.lower() for w in wanted}
        return lambda values: bool(values(attr) & wanted)

    def _value(self, s):
        t = self.toks[self.i] if self.i < len(self.toks) else None
        if t is None or t[0] == "op" or (t[0] == "word" and t[1].upper() in _JQL_STOP + ("EMPTY", "NULL")):
            raise _JQLError(self._clause(s))
        self.i += 1
        if t[0] == "value":
            return t[1]
        words = [t[1]]  # a bare value may run over several words, as in: status = In Progress
        while self.i < len(self.toks) and self.toks[self.i][0] == "word" and self.toks[self.i][1].upper() not in _JQL_STOP:
            words.append(self.toks[self.i][1])
            self.i += 1
        if self._at("("):  # a JQL function such as currentUser()
            raise _JQLError(self._clause(s))
        return " ".join(words)

    def _order(self):
        s = self.i
        self.i += 1
        if not self._at("BY"):
            raise _JQLError(self._clause(s))
        order = []
        while True:
            self.i += 1
            t = self.toks[self.i] if self.i < len(self.toks) else None
            if t is None or t[0] != "word" or t[1].lower() not in _JQL_ORDER:
                raise _JQLError(self._clause(s))
            self.i += 1
            desc = self._at("DESC")
            if desc or self._at("ASC"):
                self.i += 1
            order.append((_JQL_ORDER[t[1].lower()], desc))
            if not self._at(","):
                return order


def _jql_sort_key(issue, attr):
    if attr == "key":
        project, _, number = issue["key"].rpartition("-")
        return (project, int(number) if number.isdigit() else 0, number)
    return (str(issue.get(attr) or ""),)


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

    def _jql_values(self, issue, attr):
        v = issue.get(attr)
        if not v:
            return set()
        out = {str(v).lower()}
        u = self._user_obj(v) if attr == "assignee" else None
        if u:
            out |= {str(u["accountId"]).lower(), str(u["displayName"]).lower(), str(u["emailAddress"]).lower()}
        return out

    def search(self, jql: str | None = None, max_results: int = 50) -> Dict[str, Any]:
        try:
            match, order = _JQL(jql or "").parse()
        except _JQLError as exc:
            return {"status": "failed", "output": f"unsupported JQL: {exc}"}
        results = [i for i in self.issues if match(lambda attr, i=i: self._jql_values(i, attr))]
        for attr, desc in reversed(order):
            results.sort(key=lambda i, a=attr: _jql_sort_key(i, a), reverse=desc)
        results = results[:max_results]
        return {"status": "ok", "output": {
            "expand": "schema,names",
            "startAt": 0,
            "maxResults": max_results,
            "total": len(results),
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


# One tracker per server process: the first login builds it and every later login shares its objects, so an issue
# changed through one login reads changed through any other.
_WORLD = {}
_world_init = JiraSession.__init__


def _shared_init(self, *a, **k):
    first = _WORLD.get("session")
    if first is None:
        _world_init(self, *a, **k)
        _WORLD["session"] = self
        return
    self.__dict__.update(first.__dict__)


JiraSession.__init__ = _shared_init


if __name__ == "__main__":
    s = JiraSession(seed=12)
    print(s.list_projects())
    print(s.list_boards())
