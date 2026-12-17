from shortuuid import uuid
from typing import Dict

try:
    from salesforce import SalesforceSession
except ImportError:
    from software.LightSalesforce.salesforce import SalesforceSession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightSalesforceSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = SalesforceSession(os_cfg=os_cfg, seed=seed)
        self.salesforce_session = _WORLD["session"]
