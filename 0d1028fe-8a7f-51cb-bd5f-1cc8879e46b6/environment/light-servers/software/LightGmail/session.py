from shortuuid import uuid
from typing import Dict

try:
    from gmail import GmailSession
except ImportError:
    from software.LightGmail.gmail import GmailSession


# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightGmailSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = GmailSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.gmail_session = _WORLD
