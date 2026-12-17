from shortuuid import uuid
from typing import Dict

try:
    from monday import MondaySession
except ImportError:
    from software.LightMonday.monday import MondaySession


class LightMondaySession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightMondaySession._world is None:
            LightMondaySession._world = MondaySession(os_cfg=os_cfg, seed=seed)
        self.monday_session = LightMondaySession._world
