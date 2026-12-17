from shortuuid import uuid
from typing import Dict

try:
    from google_drive import GoogleDriveSession
except ImportError:
    from software.LightGoogleDrive.google_drive import GoogleDriveSession


class LightGoogleDriveSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightGoogleDriveSession._world is None:
            LightGoogleDriveSession._world = GoogleDriveSession(os_cfg=os_cfg, seed=seed)
        self.google_drive_session = LightGoogleDriveSession._world
