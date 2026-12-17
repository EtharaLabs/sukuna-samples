from shortuuid import uuid
from typing import Dict

try:
    from outlook import OutlookSession
except ImportError:
    from software.LightOutlook.outlook import OutlookSession


class LightOutlookSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightOutlookSession._world is None:
            LightOutlookSession._world = OutlookSession(os_cfg=os_cfg, seed=seed)
        self.outlook_session = LightOutlookSession._world
