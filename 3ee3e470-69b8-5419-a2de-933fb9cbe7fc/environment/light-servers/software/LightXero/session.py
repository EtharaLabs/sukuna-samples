from shortuuid import uuid
from typing import Dict

try:
    from xero import XeroSession
except ImportError:
    from software.LightXero.xero import XeroSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightXeroSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = XeroSession(os_cfg=os_cfg, seed=seed)
        self.xero_session = _WORLD
