from shortuuid import uuid
from typing import Dict

try:
    from microsoft_teams import MicrosoftTeamsSession
except ImportError:
    from software.LightMicrosoftTeams.microsoft_teams import MicrosoftTeamsSession

# One world per server process: every login binds to it, and logout drops
# only the token, so the agent's writes survive a new login.
_WORLD = None


class LightMicrosoftTeamsSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = MicrosoftTeamsSession(os_cfg=os_cfg, seed=seed)
        self.microsoft_teams_session = _WORLD
