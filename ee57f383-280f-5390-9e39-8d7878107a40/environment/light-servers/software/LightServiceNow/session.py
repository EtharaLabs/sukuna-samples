from shortuuid import uuid
from typing import Dict

try:
    from servicenow import ServicenowSession
except ImportError:
    from software.LightServiceNow.servicenow import ServicenowSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightServiceNowSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = ServicenowSession(os_cfg=os_cfg, seed=seed)
        self.servicenow_session = _WORLD
