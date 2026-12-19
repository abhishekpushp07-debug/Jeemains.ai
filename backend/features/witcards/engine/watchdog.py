"""Root (17 Dec): lane watchdog. Runs a lane command; a crash (non-zero exit) is logged with its last error line and the lane is restarted
within a minute; three crashes in a row with the same error stop it. Lanes are idempotent (checkpoints, cached calls, live chapters
skipped), so a restart never re-pays finished work.
    cd /app/backend && nohup python -m features.witcards.engine.watchdog <name> -- <command ...> &"""
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

LOG = "/app/backend/data/witcards_watchdog.log"
BEAT = "/app/backend/data/lane_heartbeat"  # root (iteration 103): one heartbeat file per lane, read by postgate's idle alert


def _out_at() -> float | None:
    try:
        return os.fstat(sys.stdout.fileno()).st_mtime  # the lane's live log: when it last wrote anything
    except Exception:
        return None


def beat(name: str, state: str, pid: int | None = None, reason: str = "", cmd=None):
    import json
    os.makedirs(BEAT, exist_ok=True)
    o = _out_at()
    rec = {"name": name, "state": state, "pid": pid, "reason": reason[:300], "cmd": " ".join(cmd or [])[:300],
           "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "last_output_at": datetime.fromtimestamp(o, timezone.utc).isoformat(timespec="seconds") if o else None}
    tmp = f"{BEAT}/{name}.json.tmp"
    json.dump(rec, open(tmp, "w"))
    os.replace(tmp, f"{BEAT}/{name}.json")


def main(argv):
    name, cmd = argv[0], argv[argv.index("--") + 1:]
    last, same = None, 0
    hold = f"/app/backend/data/lane_hold/{name}"  # a held lane stays down across container restarts until the file is removed
    if os.path.exists(hold):
        with open(LOG, "a") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} HELD ({open(hold).read().strip()[:200]})\n")
        beat(name, "held", reason=open(hold).read().strip(), cmd=cmd)
        return
    while True:
        t0 = time.time()
        errf = f"/tmp/watchdog-{name}.err"
        with open(errf, "w") as ef:  # stdout streams straight to our log (live); stderr kept for the crash reason
            p = subprocess.Popen(cmd, cwd="/app/backend", stdout=sys.stdout, stderr=ef, text=True)
            while p.poll() is None:  # heartbeat every 30 s while the lane runs
                beat(name, "running", p.pid, cmd=cmd)
                time.sleep(30)
        beat(name, {0: "done", 75: "restarting", 3: "refused", 42: "stopped"}.get(p.returncode, "crashed"), reason=f"exit {p.returncode}", cmd=cmd)
        if p.returncode == 0:
            break
        if p.returncode == 75:  # iteration 98: the lane asked for a fresh process at a batch boundary (kit code changed) - not a crash
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} restart requested (code changed)\n")
            continue
        if p.returncode == 3:  # iteration 96: the lane refused to start (supervision check) - nothing to retry
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} REFUSED by the lane's supervision check (exit 3)\n")
            break
        if p.returncode == 42:  # owner (19 Dec): Universal Key error - state is saved (checkpoints); stop, never loop
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} STOPPED: Universal Key error (exit 42)\n")
            beat(name, "stopped", reason="exit 42 (Universal Key error or canary)", cmd=cmd)
            break
        tail = open(errf).read().strip().splitlines()
        err = next((ln for ln in reversed(tail) if ln.strip() and not ln.startswith(" ") and "Warning" not in ln), f"exit {p.returncode}")[:300]
        same = same + 1 if err == last else 1
        last = err
        with open(LOG, "a") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} crash #{same} after {time.time() - t0:.0f}s: {err}\n")
        if same >= 3:
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} GAVE UP (3 crashes in a row: {err})\n")
            beat(name, "gave-up", reason=err, cmd=cmd)
            break
        time.sleep(30)


if __name__ == "__main__":
    main(sys.argv[1:])
