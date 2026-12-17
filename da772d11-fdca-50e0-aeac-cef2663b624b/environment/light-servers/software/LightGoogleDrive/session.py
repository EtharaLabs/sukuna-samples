from shortuuid import uuid
from typing import Dict

try:
    from google_drive import GoogleDriveSession
except ImportError:
    from software.LightGoogleDrive.google_drive import GoogleDriveSession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightGoogleDriveSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = GoogleDriveSession(os_cfg=os_cfg, seed=seed)
        self.google_drive_session = _WORLD["session"]
