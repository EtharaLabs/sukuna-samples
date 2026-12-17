from shortuuid import uuid
from typing import Dict

try:
    from slack import SlackSession
except ImportError:
    from software.LightSlack.slack import SlackSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightSlackSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = SlackSession(os_cfg=os_cfg, seed=seed)
        self.slack_session = _WORLD
