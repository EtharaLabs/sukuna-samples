from shortuuid import uuid
from typing import Dict

try:
    from jira import JiraSession
except ImportError:
    from software.LightJira.jira import JiraSession


# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightJiraSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = JiraSession(os_cfg=os_cfg, seed=seed)
        self.jira_session = _WORLD
