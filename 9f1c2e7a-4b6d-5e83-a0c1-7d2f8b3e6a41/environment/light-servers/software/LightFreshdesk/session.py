from shortuuid import uuid
from typing import Dict

try:
    from freshdesk import FreshdeskSession
except ImportError:
    from software.LightFreshdesk.freshdesk import FreshdeskSession


class LightFreshdeskSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightFreshdeskSession._world is None:
            LightFreshdeskSession._world = FreshdeskSession(os_cfg=os_cfg, seed=seed)
        self.freshdesk_session = LightFreshdeskSession._world
