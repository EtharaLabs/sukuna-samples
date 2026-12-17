from shortuuid import uuid
from typing import Dict

try:
    from box import BoxSession
except ImportError:
    from software.LightBox.box import BoxSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightBoxSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = BoxSession(os_cfg=os_cfg, seed=seed)
        self.box_session = _WORLD
