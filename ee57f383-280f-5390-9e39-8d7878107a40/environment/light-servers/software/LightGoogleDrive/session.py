from shortuuid import uuid
from typing import Dict

try:
    from google_drive import GoogleDriveSession
except ImportError:
    from software.LightGoogleDrive.google_drive import GoogleDriveSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightGoogleDriveSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = GoogleDriveSession(os_cfg=os_cfg, seed=seed)
        self.google_drive_session = _WORLD
