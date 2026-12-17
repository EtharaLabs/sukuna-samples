from shortuuid import uuid
from typing import Dict

try:
    from outlook import OutlookSession
except ImportError:
    from software.LightOutlook.outlook import OutlookSession


# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightOutlookSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = OutlookSession(os_cfg=os_cfg, seed=seed)
        self.outlook_session = _WORLD
