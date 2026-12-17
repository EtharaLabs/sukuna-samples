from shortuuid import uuid
from typing import Dict
try:                                             # app-runtime: own dir on sys.path
    from calendar_data import CalendarSession
except ImportError:                              # in-process grader: package import
    from software.LightCalendar.calendar_data import CalendarSession

# Every login shares the server's one world for its lifetime: a session id is only a token bound to it, and
# logout ends the token, never the world.
_WORLD = None


class LightCalendarSession:
    def __init__(self, os_cfg: Dict[str, str]
    , seed=None):
        global _WORLD
        self.session_id = f"session_{uuid()}"
        if _WORLD is None:
            _WORLD = CalendarSession(os_cfg=os_cfg, seed=seed)
        self.calendar_session = _WORLD
