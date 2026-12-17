from shortuuid import uuid
from typing import Dict
try:                                             # app-runtime: own dir on sys.path
    from calendar_data import CalendarSession
except ImportError:                              # in-process grader: package import
    from software.LightCalendar.calendar_data import CalendarSession

# One world per server process: every login shares it, so a write made under one session is
# read under every other, and a logout retires only its own session id.
_WORLD = None


class LightCalendarSession:
    def __init__(self, os_cfg: Dict[str, str]
    , seed=None):
        self.session_id = f"session_{uuid()}"
        global _WORLD
        if _WORLD is None:
            _WORLD = CalendarSession(os_cfg=os_cfg, seed=seed)
        self.calendar_session = _WORLD
