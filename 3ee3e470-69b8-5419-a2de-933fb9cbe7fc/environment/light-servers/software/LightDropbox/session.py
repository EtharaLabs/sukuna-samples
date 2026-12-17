from shortuuid import uuid
from typing import Dict

try:
    from dropbox import DropboxSession
except ImportError:
    from software.LightDropbox.dropbox import DropboxSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightDropboxSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = DropboxSession(os_cfg=os_cfg, seed=seed)
        self.dropbox_session = _WORLD
