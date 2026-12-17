from shortuuid import uuid
from typing import Dict

try:
    from google_calendar import GoogleCalendarSession
except ImportError:
    from software.LightGoogleCalendar.google_calendar import GoogleCalendarSession


class LightGoogleCalendarSession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None, fixture=None):
        self.session_id = f"session_{uuid()}"
        if LightGoogleCalendarSession._world is None:
            LightGoogleCalendarSession._world = GoogleCalendarSession(os_cfg=os_cfg, seed=seed, fixture=fixture)
        self.google_calendar_session = LightGoogleCalendarSession._world
