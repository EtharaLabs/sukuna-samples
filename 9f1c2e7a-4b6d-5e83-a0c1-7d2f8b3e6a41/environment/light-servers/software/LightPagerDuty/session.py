from shortuuid import uuid
from typing import Dict

try:
    from pagerduty import PagerDutySession
except ImportError:
    from software.LightPagerDuty.pagerduty import PagerDutySession


class LightPagerDutySession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightPagerDutySession._world is None:
            LightPagerDutySession._world = PagerDutySession(os_cfg=os_cfg, seed=seed)
        self.pagerduty_session = LightPagerDutySession._world
