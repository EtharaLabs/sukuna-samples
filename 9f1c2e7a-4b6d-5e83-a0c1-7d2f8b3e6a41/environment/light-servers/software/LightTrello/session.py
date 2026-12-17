from shortuuid import uuid
from typing import Dict

try:
    from trello import TrelloSession
except ImportError:
    from software.LightTrello.trello import TrelloSession


class LightTrelloSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightTrelloSession._world is None:
            LightTrelloSession._world = TrelloSession(os_cfg=os_cfg, seed=seed)
        self.trello_session = LightTrelloSession._world
