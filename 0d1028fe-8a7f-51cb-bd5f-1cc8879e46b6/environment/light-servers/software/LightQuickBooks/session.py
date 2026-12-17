from shortuuid import uuid
from typing import Dict

try:
    from quickbooks import QuickbooksSession
except ImportError:
    from software.LightQuickBooks.quickbooks import QuickbooksSession


# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightQuickBooksSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = QuickbooksSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.quickbooks_session = _WORLD
