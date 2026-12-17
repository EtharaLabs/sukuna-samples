from shortuuid import uuid
from typing import Dict

try:
    from gmail import GmailSession
except ImportError:
    from software.LightGmail.gmail import GmailSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightGmailSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = GmailSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.gmail_session = _WORLD
