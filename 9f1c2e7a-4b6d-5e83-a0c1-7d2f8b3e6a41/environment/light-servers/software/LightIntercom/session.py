from shortuuid import uuid
from typing import Dict

try:
    from intercom import IntercomSession
except ImportError:
    from software.LightIntercom.intercom import IntercomSession


class LightIntercomSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightIntercomSession._world is None:
            LightIntercomSession._world = IntercomSession(os_cfg=os_cfg, seed=seed)
        self.intercom_session = LightIntercomSession._world
