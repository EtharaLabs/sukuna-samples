from shortuuid import uuid
from typing import Dict
try:                                             # app-runtime: own dir on sys.path
    from calendar_data import CalendarSession
except ImportError:                              # in-process grader: package import
    from software.LightCalendar.calendar_data import CalendarSession

# One world per server process. The first login builds it and every later login is a client of the same world, so a
# write through one login is read through any other; logout ends the login, never the world.
_WORLD = {}


class LightCalendarSession:
    def __init__(self, os_cfg: Dict[str, str]
    , seed=None):
        self.session_id = f"session_{uuid()}"
        if "session" not in _WORLD:
            _WORLD["session"] = CalendarSession(os_cfg=os_cfg, seed=seed)
        self.calendar_session = _WORLD["session"]
