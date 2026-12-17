from shortuuid import uuid
from typing import Dict

try:
    from servicenow import ServicenowSession
except ImportError:
    from software.LightServiceNow.servicenow import ServicenowSession


# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightServiceNowSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = ServicenowSession(os_cfg=os_cfg, seed=seed)
        self.servicenow_session = _WORLD
