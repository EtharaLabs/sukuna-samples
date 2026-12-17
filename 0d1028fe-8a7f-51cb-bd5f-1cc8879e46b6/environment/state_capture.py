#!/usr/bin/env python3
"""Snapshot the plant systems' state before Harbor tears the world down.

Runs as the [[verifier.collect]] hook inside `main` after the agent has finished and before the
environment stops, the only moment both the agent's log and the light-servers service are up.

1. Copy the light servers' own tool-call log (the agent cannot edit it); a missing log is an error.
2. Each light server keeps one world for its lifetime, shared by every login, and logout ends only
   the session it names while handing back that world. For every app the verifier reads and every
   app the log shows a tool call on, log in once and log out again to take its world.
3. Write end_env.json ({app: {session_id: state}}), capture.json (the apps captured and every error)
   and the log copy under ATLAS_STATE_DIR (default /logs/artifacts/atlas), which Harbor carries to
   the verifier. The verifier scores nothing when capture.json lists an error.

Holds no answers: the app URLs and the login and logout calls are the whole of it.
"""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import re
import shutil
import signal
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

STATE_DIR = pathlib.Path(os.environ.get("ATLAS_STATE_DIR", "/logs/artifacts/atlas"))
SERVER_LOG = pathlib.Path(os.environ.get("ATLAS_SERVER_LOG", "/harness/light-logs/tool_calls.log"))
# The apps the verifier reads, captured even when the run never called them (their seeded world is then the end state).
CAPTURE_APPS = [a for a in os.environ.get("ATLAS_CAPTURE_APPS", "LightNotion,LightGmail,LightGoogleDrive,LightMicrosoftTeams").split(",") if a]

def _pick_host() -> str:
    """The host that serves the light servers here: `main` reaches them by their compose service name on
    the task's internal network, since the two containers do not share a network namespace."""
    return os.environ.get("LIGHT_SERVERS_HOST") or "light-servers"


HOST = _pick_host()

PORTS = {"LightNotion": 9099, "LightJira": 9086, "LightGmail": 9074, "LightGoogleDrive": 9078, "LightMicrosoftTeams": 9094, "LightGoogleCalendar": 9076, "LightPagerDuty": 9105, "LightAsana": 9052, "LightBox": 9056, "LightCalendar": 9008, "LightConfluence": 9060, "LightDatadog": 9062, "LightDocuSign": 9064, "LightDropbox": 9066, "LightFreshdesk": 9071, "LightHubspot": 9082, "LightIntercom": 9085, "LightLinear": 9090, "LightMonday": 9096, "LightOkta": 9101, "LightOutlook": 9104, "LightQuickBooks": 9110, "LightSalesforce": 9113, "LightSentry": 9116, "LightServiceNow": 9117, "LightSlack": 9119, "LightTrello": 9127, "LightXero": 9139, "LightZendesk": 9142, "LightZoom": 9144}
BY_PORT = {str(p): a for a, p in PORTS.items()}


async def snapshot(app: str) -> tuple[str, object]:
    """Log in to the app's one world and log out again; logout hands back the world's state."""
    url = os.environ.get(f"{app.upper()}_URL", f"http://{HOST}:{PORTS[app]}/mcp")
    async with streamablehttp_client(url) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool("login", {"os_cfg": {}})
            sid = json.loads(res.content[0].text)["session_id"]
            res = await s.call_tool("logout", {"session_id": sid})
            out = json.loads(res.content[0].text) if res.content else None
    if not isinstance(out, dict) or out.get("status") != "ok":
        raise RuntimeError(f"logout did not hand back the world: {str(out)[:300]}")
    return sid, out.get("output")


def _own_chain() -> set[int]:
    """This hook's process and every process above it, up to the container's PID 1."""
    chain, pid = set(), os.getpid()
    while pid > 1 and pid not in chain:
        chain.add(pid)
        try:
            status = (pathlib.Path("/proc") / str(pid) / "status").read_text()
        except OSError:
            break
        pid = int(next((line.split(":", 1)[1] for line in status.splitlines() if line.startswith("PPid:")), "0"))
    return chain


def _seal_state_dir() -> None:
    """Close every path by which the solver could touch the snapshot once it is written.

    The agent runs as uid 1000 and a process it starts can outlive it. Stop every such process
    except the container's own PID 1 and this hook's own process chain, then rebuild STATE_DIR from
    nothing before a byte of the snapshot is read or written. Run as root, as task.toml asks, the
    directory is owned by root and writable by root alone. A runner that drops the hook's user runs
    it as the agent's uid: the sweep has then stopped everything the agent left running, so the
    directory, rebuilt as that uid's, has no other writer.
    """
    agent_uid = os.environ.get("ATLAS_AGENT_UID", "1000")
    keep = {1, *_own_chain()}
    for _ in range(50):
        killed = 0
        for entry in pathlib.Path("/proc").iterdir():
            if not entry.name.isdigit() or int(entry.name) in keep:
                continue
            try:
                fields = dict(line.split(":", 1) for line in (entry / "status").read_text().splitlines() if ":" in line)
            except OSError:
                continue
            if fields.get("State", "").strip().startswith("Z") or agent_uid not in fields.get("Uid", "").split():
                continue
            try:
                os.kill(int(entry.name), signal.SIGKILL)
                killed += 1
            except (ProcessLookupError, PermissionError):
                pass
        if not killed:
            break
        time.sleep(0.1)
    if STATE_DIR.is_symlink() or STATE_DIR.is_file():
        STATE_DIR.unlink()
    elif STATE_DIR.exists():
        shutil.rmtree(STATE_DIR)
    STATE_DIR.mkdir(parents=True)
    if os.geteuid() == 0:
        os.chown(STATE_DIR, 0, 0)
    os.chmod(STATE_DIR, 0o755)


async def main() -> int:
    _seal_state_dir()
    errors: dict[str, str] = {}
    text = ""
    if SERVER_LOG.is_file():
        shutil.copy(SERVER_LOG, STATE_DIR / "server_tool_calls.log")
        text = SERVER_LOG.read_text(errors="replace")
    else:
        errors["tool_call_log"] = f"the servers' tool-call log {SERVER_LOG} is missing"
    active = {BY_PORT[m] for m in re.findall(r" :(\d{4}) INFO event=request_start method=tools/call", text) if m in BY_PORT}
    end = {}
    for app in sorted(set(CAPTURE_APPS) | active):
        try:
            sid, state = await snapshot(app)
            end[app] = {sid: state}
        except Exception as exc:  # noqa: BLE001 - one app's failure must not lose the others; the verifier refuses to score it
            errors[app] = f"{type(exc).__name__}: {exc}"
    (STATE_DIR / "end_env.json").write_text(json.dumps(end))
    (STATE_DIR / "capture.json").write_text(json.dumps({"apps": sorted(end), "called": sorted(active), "errors": errors}))
    print(json.dumps({"apps": len(end), "called": len(active), "errors": len(errors)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
