from shortuuid import uuid
from typing import Dict

try:
    from hubspot import HubspotSession
except ImportError:
    from software.LightHubspot.hubspot import HubspotSession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightHubspotSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = HubspotSession(os_cfg=os_cfg, seed=seed)
        self.hubspot_session = _WORLD["session"]
