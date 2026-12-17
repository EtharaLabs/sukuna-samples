from shortuuid import uuid
from typing import Dict

try:
    from hubspot import HubspotSession
except ImportError:
    from software.LightHubspot.hubspot import HubspotSession


# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightHubspotSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = HubspotSession(os_cfg=os_cfg, seed=seed)
        self.hubspot_session = _WORLD
