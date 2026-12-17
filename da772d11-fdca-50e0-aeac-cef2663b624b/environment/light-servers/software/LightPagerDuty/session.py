from shortuuid import uuid
from typing import Dict

try:
    from pagerduty import PagerDutySession
except ImportError:
    from software.LightPagerDuty.pagerduty import PagerDutySession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightPagerDutySession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = PagerDutySession(os_cfg=os_cfg, seed=seed)
        self.pagerduty_session = _WORLD["session"]
