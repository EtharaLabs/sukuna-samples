"""Explicit launcher for light-server processes that installs logging and fault middleware."""
import runpy
import sys

import atlas_middleware  # noqa: F401  -- installs logging & fault middleware

if len(sys.argv) < 2:
    raise SystemExit("usage: run_server.py [-m module | fastmcp-args...]")

if sys.argv[1] == "-m":
    mod = sys.argv[2]
    sys.argv = [mod, *sys.argv[3:]]
    runpy.run_module(mod, run_name="__main__")
else:
    sys.argv = ["fastmcp", *sys.argv[1:]]
    runpy.run_path("/opt/pydeps/bin/fastmcp", run_name="__main__")
