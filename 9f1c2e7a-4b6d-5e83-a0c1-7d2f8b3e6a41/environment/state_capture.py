#!/usr/bin/env python3
"""Snapshot the crew systems' state before Harbor tears the world down.

Runs as the [[verifier.collect]] hook inside `main` after the agent has finished and before the
environment stops, the only moment both the agent's log and the light-servers service are up.

1. Copy the light servers' own tool-call log (the agent cannot edit it) and find every app the run
   called. The servers create the log when they start, so a missing log is recorded as an error.
2. Every login of a light server shares the server's one world, so log in to each of those apps once
   more and log out again: a light server hands back its world state on logout.
3. Write end_env.json ({app: {session_id: state}}), capture.json (the sessions captured and every
   error) and the copy of the tool-call log under ATLAS_STATE_DIR (default /logs/artifacts/atlas),
   which Harbor carries to the verifier. The verifier fails loud on any error recorded here.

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

def _pick_host() -> str:
    """The host that serves the light servers here: `main` reaches them by their compose service name on
    the task's internal network, since the two containers do not share a network namespace."""
    return os.environ.get("LIGHT_SERVERS_HOST") or "light-servers"


HOST = _pick_host()

PORTS = {"LightNotion": 9099, "LightJira": 9086, "LightGmail": 9074, "LightGoogleDrive": 9078, "LightMicrosoftTeams": 9094, "LightGoogleCalendar": 9076, "LightPagerDuty": 9105, "LightAsana": 9052, "LightBox": 9056, "LightCalendar": 9008, "LightConfluence": 9060, "LightDatadog": 9062, "LightDocuSign": 9064, "LightDropbox": 9066, "LightFreshdesk": 9071, "LightHubspot": 9082, "LightIntercom": 9085, "LightLinear": 9090, "LightMonday": 9096, "LightOkta": 9101, "LightOutlook": 9104, "LightQuickBooks": 9110, "LightSalesforce": 9113, "LightSentry": 9116, "LightServiceNow": 9117, "LightSlack": 9119, "LightTrello": 9127, "LightXero": 9139, "LightZendesk": 9142, "LightZoom": 9144}
BY_PORT = {str(p): a for a, p in PORTS.items()}


def _result(res) -> dict:
    if res.isError or not res.content:
        raise RuntimeError(f"tool error: {res.content[0].text[:300] if res.content else 'no content'}")
    return json.loads(res.content[0].text)


async def snapshot(app: str) -> tuple[str, dict]:
    """Log in to the app's one world and out again: logout hands back the world's state."""
    url = os.environ.get(f"{app.upper()}_URL", f"http://{HOST}:{PORTS[app]}/mcp")
    async with streamablehttp_client(url) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            sid = _result(await s.call_tool("login", {"os_cfg": {}}))["session_id"]
            out = _result(await s.call_tool("logout", {"session_id": sid}))
    if out.get("status") != "ok" or not isinstance(out.get("output"), dict):
        raise RuntimeError(f"logout returned {json.dumps(out)[:300]}")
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
    end, errors = {}, {}
    # The copy is taken before this hook's own calls, which the servers log too.
    log_copy = STATE_DIR / "server_tool_calls.log"
    if SERVER_LOG.is_file():
        shutil.copy(SERVER_LOG, log_copy)
        text = log_copy.read_text(errors="replace")
    else:
        text = ""
        errors["server_log"] = f"the servers' tool-call log is missing at {SERVER_LOG}"
    called = {BY_PORT[m] for m in re.findall(r" :(\d{4}) INFO event=request_start method=tools/call", text) if m in BY_PORT}
    for app in sorted(called):
        try:
            sid, state = await snapshot(app)
            end[app] = {sid: state}
        except Exception as exc:  # noqa: BLE001 - one app's failure must not lose the others
            errors[app] = f"{type(exc).__name__}: {exc}"
    (STATE_DIR / "end_env.json").write_text(json.dumps(end))
    (STATE_DIR / "capture.json").write_text(json.dumps({"sessions": {a: list(s) for a, s in end.items()}, "called": sorted(called),
                                                        "errors": errors}))
    print(json.dumps({"apps": len(end), "called": len(called), "errors": len(errors)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
