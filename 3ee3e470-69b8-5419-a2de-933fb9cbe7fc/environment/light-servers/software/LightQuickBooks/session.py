from shortuuid import uuid
from typing import Dict

try:
    from quickbooks import QuickbooksSession
except ImportError:
    from software.LightQuickBooks.quickbooks import QuickbooksSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightQuickBooksSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = QuickbooksSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.quickbooks_session = _WORLD
