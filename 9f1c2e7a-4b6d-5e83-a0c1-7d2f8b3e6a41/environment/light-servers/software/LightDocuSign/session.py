from shortuuid import uuid
from typing import Dict

try:
    from docusign import DocusignSession
except ImportError:
    from software.LightDocuSign.docusign import DocusignSession


class LightDocuSignSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightDocuSignSession._world is None:
            LightDocuSignSession._world = DocusignSession(os_cfg=os_cfg, seed=seed)
        self.docusign_session = LightDocuSignSession._world
