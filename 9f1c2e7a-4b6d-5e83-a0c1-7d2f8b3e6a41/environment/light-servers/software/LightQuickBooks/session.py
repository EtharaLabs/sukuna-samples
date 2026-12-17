from shortuuid import uuid
from typing import Dict

try:
    from quickbooks import QuickbooksSession
except ImportError:
    from software.LightQuickBooks.quickbooks import QuickbooksSession


class LightQuickBooksSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        if LightQuickBooksSession._world is None:
            LightQuickBooksSession._world = QuickbooksSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.quickbooks_session = LightQuickBooksSession._world
