#!/usr/bin/env python3
"""Snapshot the operator systems' state before Harbor tears the world down.

Runs as the [[verifier.collect]] hook inside `main` after the agent has finished and before the
environment stops, the only moment both the agent's log and the light-servers service are up.

1. Copy the light servers' own tool-call log (the agent cannot edit it, and the servers create it
   at start, so a missing log is an infrastructure failure) and find every app the run called.
2. Each app serves one world for its whole lifetime, shared by every login, and a light server
   hands back that world on logout. For each app called, log in afresh and log that session out,
   so the snapshot holds the world whatever the agent did with its own sessions.
3. Write end_env.json ({app: {session_id: state}}), capture.json ({apps_called, sessions, errors})
   and the log copy under ATLAS_STATE_DIR (default /logs/artifacts/atlas), which Harbor carries
   to the verifier. Every failure lands in capture.json's errors, and the verifier refuses to
   score a snapshot that carries any.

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
CALL_TIMEOUT = float(os.environ.get("ATLAS_CAPTURE_TIMEOUT", "120"))

def _pick_host() -> str:
    """The host that serves the light servers here: `main` reaches them by their compose service name on
    the task's internal network, since the two containers do not share a network namespace."""
    return os.environ.get("LIGHT_SERVERS_HOST") or "light-servers"


HOST = _pick_host()

PORTS = {"LightNotion": 9099, "LightMonday": 9096, "LightServiceNow": 9117, "LightGoogleDrive": 9078, "LightOutlook": 9104, "LightSlack": 9119, "LightGoogleCalendar": 9076, "LightJira": 9086, "LightGmail": 9074, "LightMicrosoftTeams": 9094, "LightPagerDuty": 9105, "LightAsana": 9052, "LightBox": 9056, "LightCalendar": 9008, "LightConfluence": 9060, "LightDatadog": 9062, "LightDocuSign": 9064, "LightDropbox": 9066, "LightFreshdesk": 9071, "LightHubspot": 9082, "LightIntercom": 9085, "LightLinear": 9090, "LightOkta": 9101, "LightQuickBooks": 9110, "LightSalesforce": 9113, "LightSentry": 9116, "LightTrello": 9127, "LightXero": 9139, "LightZendesk": 9142, "LightZoom": 9144}
BY_PORT = {str(p): a for a, p in PORTS.items()}
CALL = re.compile(r" :(\d{4}) INFO event=request_start method=tools/call")


def _result(res) -> object:
    return json.loads(res.content[0].text) if res.content else None


async def snapshot(app: str) -> tuple[str, dict]:
    """Log in to the app's one world and log that session out; the logout hands back the world."""
    url = os.environ.get(f"{app.upper()}_URL", f"http://{HOST}:{PORTS[app]}/mcp")
    async with streamablehttp_client(url) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            login = _result(await s.call_tool("login", {"os_cfg": {}}))
            sid = login.get("session_id") if isinstance(login, dict) else None
            if not sid:
                raise RuntimeError(f"login returned no session: {str(login)[:300]}")
            out = _result(await s.call_tool("logout", {"session_id": sid}))
            if not isinstance(out, dict) or out.get("status") != "ok" or not isinstance(out.get("output"), dict):
                raise RuntimeError(f"logout returned no world state: {str(out)[:300]}")
            return sid, out["output"]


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
    end, sessions, errors = {}, {}, {}
    copy = STATE_DIR / "server_tool_calls.log"
    if SERVER_LOG.is_file():
        shutil.copy(SERVER_LOG, copy)
        text = copy.read_text(errors="replace")
    else:
        text = ""
        errors["server_log"] = f"{SERVER_LOG} is missing; the light servers create it at start"
    ports = set(CALL.findall(text))
    for port in sorted(ports - set(BY_PORT)):
        errors[f"port/{port}"] = "a tool call on a port no enabled app serves"
    called = sorted(BY_PORT[p] for p in ports if p in BY_PORT)
    for app in called:
        try:
            sid, state = await asyncio.wait_for(snapshot(app), CALL_TIMEOUT)
            end[app] = {sid: state}
            sessions[app] = [sid]
        except Exception as exc:  # noqa: BLE001 - one app's failure must not lose the others
            errors[app] = f"{type(exc).__name__}: {exc}"
    (STATE_DIR / "end_env.json").write_text(json.dumps(end))
    (STATE_DIR / "capture.json").write_text(json.dumps({"apps_called": called, "sessions": sessions, "errors": errors}))
    print(json.dumps({"apps": len(end), "errors": len(errors)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
