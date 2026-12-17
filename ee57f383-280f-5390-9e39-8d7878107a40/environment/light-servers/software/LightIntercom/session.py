from shortuuid import uuid
from typing import Dict

try:
    from intercom import IntercomSession
except ImportError:
    from software.LightIntercom.intercom import IntercomSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightIntercomSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = IntercomSession(os_cfg=os_cfg, seed=seed)
        self.intercom_session = _WORLD
