#!/bin/bash
# Phase 135: a measurement backend (no --reload, 1 worker) with the preview backend's exact environment, on localhost only.
# Usage: ab135.sh <backend dir> <port>     e.g. ab135.sh /tmp/p135/wtA/backend 8011 ; stop: pkill -f "port <port> --workers"
DIR=$1; PORT=$2
PID=$(pgrep -f "uvicorn server:app --host 0.0.0.0 --port 8001" | head -1)
cd "$DIR" || exit 1
exec /root/.venv/bin/python3 -c '
import os, sys
env = dict(x.split(b"=", 1) for x in open(f"/proc/{sys.argv[1]}/environ", "rb").read().split(b"\0") if b"=" in x)
env = {k.decode(): v.decode() for k, v in env.items() if k != b"PWD"}
env["PERF135_METER"] = "1"  # the DEV meter, only in this measurement process
os.execve("/root/.venv/bin/uvicorn", ["uvicorn", "server:app", "--host", "127.0.0.1", "--port", sys.argv[2], "--workers", "1"], env)
' "$PID" "$PORT" > /tmp/p135/backend_$PORT.log 2>&1
