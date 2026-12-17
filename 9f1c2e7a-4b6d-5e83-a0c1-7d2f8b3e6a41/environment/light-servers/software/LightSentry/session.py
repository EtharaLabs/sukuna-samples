from shortuuid import uuid
from typing import Dict

try:
    from sentry import SentrySession
except ImportError:
    from software.LightSentry.sentry import SentrySession


class LightSentrySession:
    # One world for the server's lifetime: the first login builds it and every later login gets a new session id
    # bound to it, so all sessions see each other's writes and logout (app.py) drops only the id, never the world.
    _world = None

    def __init__(self, os_cfg: Dict[str, str], seed=None):
        self.session_id = f"session_{uuid()}"
        if LightSentrySession._world is None:
            LightSentrySession._world = SentrySession(os_cfg=os_cfg, seed=seed)
        self.sentry_session = LightSentrySession._world
