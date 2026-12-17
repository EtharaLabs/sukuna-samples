from shortuuid import uuid
from typing import Dict

try:
    from notion import NotionSession
except ImportError:
    from software.LightNotion.notion import NotionSession


class LightNotionSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightNotionSession._world is None:
            LightNotionSession._world = NotionSession(os_cfg=os_cfg, seed=seed)
        self.notion_session = LightNotionSession._world
