from shortuuid import uuid
from typing import Dict

try:
    from microsoft_teams import MicrosoftTeamsSession
except ImportError:
    from software.LightMicrosoftTeams.microsoft_teams import MicrosoftTeamsSession


class LightMicrosoftTeamsSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightMicrosoftTeamsSession._world is None:
            LightMicrosoftTeamsSession._world = MicrosoftTeamsSession(os_cfg=os_cfg, seed=seed)
        self.microsoft_teams_session = LightMicrosoftTeamsSession._world
