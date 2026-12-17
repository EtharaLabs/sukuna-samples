from shortuuid import uuid
from typing import Dict

try:
    from google_calendar import GoogleCalendarSession
except ImportError:
    from software.LightGoogleCalendar.google_calendar import GoogleCalendarSession


# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightGoogleCalendarSession:
    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = GoogleCalendarSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.google_calendar_session = _WORLD["session"]
