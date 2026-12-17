from shortuuid import uuid
from typing import Dict

try:
    from box import BoxSession
except ImportError:
    from software.LightBox.box import BoxSession


class LightBoxSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightBoxSession._world is None:
            LightBoxSession._world = BoxSession(os_cfg=os_cfg, seed=seed)
        self.box_session = LightBoxSession._world
