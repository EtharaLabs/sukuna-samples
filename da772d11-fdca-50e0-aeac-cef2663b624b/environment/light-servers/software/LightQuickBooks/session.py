from shortuuid import uuid
from typing import Dict

try:
    from quickbooks import QuickbooksSession
except ImportError:
    from software.LightQuickBooks.quickbooks import QuickbooksSession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightQuickBooksSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = QuickbooksSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.quickbooks_session = _WORLD["session"]
