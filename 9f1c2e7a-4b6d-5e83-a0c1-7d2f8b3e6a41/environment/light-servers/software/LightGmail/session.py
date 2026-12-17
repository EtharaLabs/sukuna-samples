from shortuuid import uuid
from typing import Dict

try:
    from gmail import GmailSession
except ImportError:
    from software.LightGmail.gmail import GmailSession


class LightGmailSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        if LightGmailSession._world is None:
            LightGmailSession._world = GmailSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.gmail_session = LightGmailSession._world
