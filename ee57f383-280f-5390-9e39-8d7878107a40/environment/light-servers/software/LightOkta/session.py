from shortuuid import uuid
from typing import Dict

try:
    from okta import OktaSession
except ImportError:
    from software.LightOkta.okta import OktaSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightOktaSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = OktaSession(os_cfg=os_cfg, seed=seed)
        self.okta_session = _WORLD
