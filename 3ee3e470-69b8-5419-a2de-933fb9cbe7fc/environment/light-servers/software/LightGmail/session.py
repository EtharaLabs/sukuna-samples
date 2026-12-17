from shortuuid import uuid
from typing import Dict

try:
    from gmail import GmailSession
except ImportError:
    from software.LightGmail.gmail import GmailSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightGmailSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = GmailSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.gmail_session = _WORLD
