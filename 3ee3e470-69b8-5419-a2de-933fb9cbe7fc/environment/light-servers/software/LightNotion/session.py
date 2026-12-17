from shortuuid import uuid
from typing import Dict

try:
    from notion import NotionSession
except ImportError:
    from software.LightNotion.notion import NotionSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightNotionSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = NotionSession(os_cfg=os_cfg, seed=seed)
        self.notion_session = _WORLD
