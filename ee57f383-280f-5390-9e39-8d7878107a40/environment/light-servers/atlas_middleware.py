"""Attach tool-call logging to every light-server process.

WHY THIS FILE EXISTS AT ALL. entrypoint.sh starts 161 INDEPENDENT
`fastmcp run <app>.py` processes. None of them imports server_main.py, so
middleware registered there is dead code during an actual task run -- it only
takes effect if someone runs the aggregated single-process server by hand.
Covering the real path means reaching inside 161 processes that share no
Python entry point.

Python imports `sitecustomize` automatically at interpreter startup for any
module found on sys.path, and the image already sets PYTHONPATH=/app. So this
one file runs in every server process without entrypoint.sh, the Dockerfile
CMD, or any app.py mentioning it.

WHAT IT DOES. Wraps FastMCP.__init__ so that every instance gets a
LoggingMiddleware the moment it is constructed -- which is before any app.py
has finished defining its tools, and long before the server starts serving.
Next to it sits a result logger: one self-contained `event=tool_result` line
per finished tool call, carrying the call's start instant, the app's own
verdict (the `status` its result reports, `error` when the call raised) and
the tool name with its complete arguments as one JSON object. The collect hook
(state_capture.py) counts those lines against the request lines, so a call
still in flight is waited for and a call that never logged its result is an
error. Once both are attached the process writes one `event=logging_ready` line.

A server that cannot be instrumented still starts and serves: a broken logger
must not take the fleet down. It is not silent, though. Without its
`logging_ready` line the collect hook (state_capture.py) records an error and
the grader refuses to score the trial, so a run whose calls went unrecorded is
an infrastructure failure, never a low score. The one-line notice on stderr
says why.

Env:
    LIGHT_SERVERS_TOOL_LOG    file to write tool-call lines to
                              (default /var/log/light-servers/tool_calls.log)
    LIGHT_SERVERS_LOG_PAYLOADS  "0" to log request metadata without arguments
                              (the tool_result lines always carry them)
    LIGHT_SERVERS_LOG_DISABLE   "1" to turn this off entirely
"""
import asyncio
import json
import os
import re
import sys
from datetime import datetime, timezone

_LOG_PATH = os.environ.get("LIGHT_SERVERS_TOOL_LOG",
                           "/var/log/light-servers/tool_calls.log")
_PAYLOADS = os.environ.get("LIGHT_SERVERS_LOG_PAYLOADS", "1") != "0"


def _status_of(result) -> str:
    """The verdict a light app's result reports in its own `status` field, else "unknown"."""
    found = getattr(result, "structured_content", None)
    if not isinstance(found, dict):
        found = None
        for block in getattr(result, "content", None) or []:
            text = getattr(block, "text", None)
            if text:
                try:
                    found = json.loads(text)
                except ValueError:
                    pass
                break
    if isinstance(found, dict) and "status" not in found and isinstance(found.get("result"), dict):
        found = found["result"]
    status = found.get("status") if isinstance(found, dict) else None
    return re.sub(r"\W", "_", str(status).lower()) if status is not None else "unknown"


def _install() -> None:
    if os.environ.get("LIGHT_SERVERS_LOG_DISABLE") == "1":
        return

    import logging

    import fastmcp
    from fastmcp.server.middleware import Middleware
    from fastmcp.server.middleware.logging import LoggingMiddleware

    # Every server process appends to ONE file on a shared volume. Each line is
    # stamped with the port so the interleaving is untangleable afterwards --
    # without it, 161 writers produce a log in which no line says who wrote it.
    port = "?"
    for i, arg in enumerate(sys.argv):
        if arg == "--port" and i + 1 < len(sys.argv):
            port = sys.argv[i + 1]
            break

    # The result lines go out as one O_APPEND write each, so a line from one
    # process never lands inside a line from another, however long it is.
    fd = os.open(_LOG_PATH, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)

    def emit(text: str) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
        os.write(fd, ("%s :%s INFO %s\n" % (stamp, port, text)).encode("utf-8"))

    class ToolResultLog(Middleware):
        async def on_call_tool(self, context, call_next):
            started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
            message = context.message
            payload = json.dumps({"name": getattr(message, "name", None),
                                  "arguments": getattr(message, "arguments", None) or {}},
                                 sort_keys=True, ensure_ascii=True, default=str)
            status = "error"
            try:
                result = await call_next(context)
                status = _status_of(result)
                return result
            except asyncio.CancelledError:
                status = "cancelled"
                raise
            finally:
                try:
                    emit("event=tool_result status=%s started=%s payload=%s"
                         % (status, started, payload))
                except OSError as exc:
                    # The grader finds the call's request line without its result line and
                    # refuses to score; this notice says why.
                    print(f"[atlas_middleware] tool_result line not written: {exc}",
                          file=sys.stderr, flush=True)

    handler = logging.FileHandler(_LOG_PATH, mode="a")
    handler.setFormatter(logging.Formatter(
        f"%(asctime)s :{port} %(levelname)s %(message)s"))

    logger = logging.getLogger(f"light-servers.tools.{port}")
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    # Do not also hand these to the root logger: fastmcp installs a rich
    # handler on it, which would duplicate every line into stdout with ANSI
    # box-drawing wrapped at terminal width.
    logger.propagate = False

    _orig_init = fastmcp.FastMCP.__init__

    def _init(self, *args, **kwargs):
        _orig_init(self, *args, **kwargs)
        try:
            self.add_middleware(LoggingMiddleware(
                logger=logger,
                include_payloads=_PAYLOADS,
                max_payload_length=65536,
            ))
            self.add_middleware(ToolResultLog())
            emit("event=logging_ready server=%s" % getattr(self, "name", "?"))
        except Exception as exc:
            # A server that cannot be instrumented must still serve; its missing
            # logging_ready line is what keeps the trial from being scored.
            print(f"[atlas_middleware] {getattr(self, 'name', '?')} not instrumented: "
                  f"{type(exc).__name__}: {exc}", file=sys.stderr, flush=True)

    fastmcp.FastMCP.__init__ = _init


try:
    _install()
except Exception as exc:      # noqa: BLE001 - see module docstring
    print(f"[atlas_middleware] tool-call logging not installed: "
          f"{type(exc).__name__}: {exc}", file=sys.stderr, flush=True)


# Task-local faults ride the same hook: inert unless the task's world data carries _faults.json,
# and like the logger they must never take a server down with them.
try:
    import fault_middleware as _faults

    _faults.install()
except Exception as exc:      # noqa: BLE001 - see module docstring
    print(f"[atlas_middleware] task faults not installed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
