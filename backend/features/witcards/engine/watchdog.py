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
SCRATCH = "/tmp/witcards"  # rebuildable lane scratch (root overlay), never /app
DOTSLASH = "/tmp/dotslash-cache"  # root 21 Dec: /root/.cache/dotslash -> here (Expo export cache off /app); recreated after a /tmp wipe
DISK_LOW_MB, DISK_OK_MB = 400, 800  # root (iteration 106): pause paid lanes below 400 MB free on /app, resume above 800 MB


DOTSLASH_LINK = "/root/.cache/dotslash"
_ds_at = [0.0]


def dotslash_guard(every_s: int = 300):
    """root 21 Dec: `expo start` (frontend + mobile programs, @react-native/debugger-shell -> fb-dotslash fetch of React Native DevTools)
    re-creates /root/.cache/dotslash as a REAL directory (~680 MB on /app) after a container restart. Every 5 min: if it is a real
    directory, move its contents to /tmp/dotslash-cache and replace it with the symlink. Touches nothing else; one watchdog at a time."""
    import fcntl
    import shutil
    if time.time() - _ds_at[0] < every_s:
        return
    _ds_at[0] = time.time()
    os.makedirs(DOTSLASH, exist_ok=True)
    if os.path.islink(DOTSLASH_LINK) or not os.path.isdir(DOTSLASH_LINK):
        return
    with open("/tmp/dotslash-guard.lock", "w") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return  # another watchdog is on it
        if os.path.islink(DOTSLASH_LINK) or not os.path.isdir(DOTSLASH_LINK):
            return
        mb = sum(os.path.getsize(os.path.join(r, f)) for r, _d, fs in os.walk(DOTSLASH_LINK) for f in fs if not os.path.islink(os.path.join(r, f))) // 2**20
        moved, failed = 0, 0
        for e in os.listdir(DOTSLASH_LINK):
            src, dst = os.path.join(DOTSLASH_LINK, e), os.path.join(DOTSLASH, e)
            try:
                if os.path.lexists(dst):  # already cached off /app: drop the /app copy
                    shutil.rmtree(src) if os.path.isdir(src) and not os.path.islink(src) else os.remove(src)
                else:
                    shutil.move(src, dst)
                moved += 1
            except Exception:
                failed += 1
        try:
            if not failed:
                os.rmdir(DOTSLASH_LINK)
                os.symlink(DOTSLASH, DOTSLASH_LINK)
            state = "relinked" if not failed else f"{failed} entries left in place, will retry"
        except Exception as e:
            state = f"relink failed: {e}"
        with open(LOG, "a") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} DOTSLASH-GUARD {DOTSLASH_LINK} was a real dir ({mb} MB): moved {moved} entries to {DOTSLASH}, {state}\n")

SUP_CONF = "/etc/supervisor/conf.d/supervisord.conf"


def preview_dev_routes_guard(every_s: int = 300):
    """root 22 Dec (phase 96a ops): PREVIEW ONLY; remove before any production check. The platform rewrites supervisord.conf on a
    container restart, so every 5 min: if [program:backend] (preview APP_URL only) lacks DEV_ROUTES="1" in its environment line, add it
    and `supervisorctl update backend` (restarts the backend only). Opens the Match duel routes; nothing else in the backend reads it."""
    stamp = "/tmp/devroutes-guard.last"
    try:
        if os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < every_s:
            return
        open(stamp, "w").close()
        with open("/tmp/devroutes-guard.lock", "w") as lk:
            import fcntl
            try:
                fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return
            lines = open(SUP_CONF).read().split("\n")
            sec, hit = None, None
            for i, ln in enumerate(lines):
                if ln.startswith("["):
                    sec = ln.strip()
                elif sec == "[program:backend]" and ln.startswith("environment="):
                    hit = i
            if hit is None or "preview.emergentagent.com" not in lines[hit] or 'DEV_ROUTES="1"' in lines[hit]:
                return
            lines[hit] += ',DEV_ROUTES="1"'
            open(SUP_CONF, "w").write("\n".join(lines))
            subprocess.run(["supervisorctl", "reread"], capture_output=True, timeout=60)
            r = subprocess.run(["supervisorctl", "update", "backend"], capture_output=True, text=True, timeout=120)
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} DEVROUTES-GUARD re-added DEV_ROUTES=1 to [program:backend] (preview only): {r.stdout.strip()[:120]}\n")
    except Exception as e:
        with open(LOG, "a") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} DEVROUTES-GUARD failed: {e}\n")



# root 30 Dec (disk 89 %): size caps so lane / watchdog / browser-timing logs cannot refill /app. (path, cap MB, keep MB)
LOG_CAPS = [(LOG, 5, 0), ("/app/.emergent/scripts/browser_check_timings.jsonl", 5, 1), ("/app/backend/.runlogs/*.log", 20, 5)]
_cap_at = [0.0]


def log_cap_guard(every_s: int = 300, caps=None) -> list:
    """Every 5 min: a log over its cap is cut. keep 0 = rotate to `<file>.1` (one old copy); keep N = keep the last N MB in place
    (whole lines), so an open append handle (supervisor, a lane) keeps working. Returns what it cut."""
    import glob
    if caps is None and time.time() - _cap_at[0] < every_s:
        return []
    _cap_at[0] = time.time()
    cut = []
    for pat, cap_mb, keep_mb in caps or LOG_CAPS:
        for f in glob.glob(pat):
            try:
                n = os.path.getsize(f)
                if n <= cap_mb << 20:
                    continue
                if keep_mb == 0:
                    os.replace(f, f + ".1")
                else:
                    with open(f, "rb") as fh:
                        fh.seek(n - (keep_mb << 20))
                        tail = fh.read()
                    tail = tail[tail.find(b"\n") + 1:]
                    with open(f, "r+b") as fh:
                        fh.write(tail)
                        fh.truncate()
                cut.append((f, n))
            except OSError:
                continue
    return cut


def disk_free_mb(path: str = "/app") -> int:
    import shutil
    return shutil.disk_usage(path).free // (1024 * 1024)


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
    with open(tmp, "w") as f:  # closed (flushed) before the swap - a reader never sees an empty heartbeat
        json.dump(rec, f)
    os.replace(tmp, f"{BEAT}/{name}.json")


HOLD_DIR = "/app/backend/data/lane_hold"


def held_exit():
    """Called by a lane at a checkpoint (state saved): if this lane's hold file exists, exit 76 so the watchdog stays down."""
    name = os.environ.get("WC_LANE")
    if name and os.path.exists(f"{HOLD_DIR}/{name}"):
        print("LANE-HELD", name, open(f"{HOLD_DIR}/{name}").read().strip()[:160], flush=True)
        sys.exit(76)


def main(argv):
    name, cmd = argv[0], argv[argv.index("--") + 1:]
    last, same = None, 0
    hold = f"{HOLD_DIR}/{name}"  # a held lane stays down across container restarts until the file is removed
    if os.path.exists(hold):
        with open(LOG, "a") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} HELD ({open(hold).read().strip()[:200]})\n")
        beat(name, "held", reason=open(hold).read().strip(), cmd=cmd)
        return
    while True:
        t0 = time.time()
        errf = f"/tmp/watchdog-{name}.err"
        with open(errf, "w") as ef:  # stdout streams straight to our log (live); stderr kept for the crash reason
            os.makedirs(DOTSLASH, exist_ok=True)
            os.makedirs(SCRATCH, exist_ok=True)  # root (iteration 106): /app is nearly full - every lane's scratch goes to /tmp/witcards
            env = dict(os.environ, TMPDIR=SCRATCH, TEMP=SCRATCH, TMP=SCRATCH, WC_SCRATCH=SCRATCH, WC_LANE=name)  # WC_LANE: the lane checks its own hold file at checkpoints
            p = subprocess.Popen(cmd, cwd="/app/backend", stdout=sys.stdout, stderr=ef, text=True, env=env)
            low = False
            while p.poll() is None:  # heartbeat every 30 s while the lane runs
                free = disk_free_mb()
                if free < DISK_LOW_MB and not low:
                    low = True
                    with open(LOG, "a") as f:
                        f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} DISK-LOW /app {free} MB free - paid calls pause\n")
                elif low and free > DISK_OK_MB:
                    low = False
                    with open(LOG, "a") as f:
                        f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} DISK-OK /app {free} MB free - resumed\n")
                beat(name, "paused-disk" if low else "running", p.pid, reason=f"DISK-LOW /app {free} MB free" if low else "", cmd=cmd)
                dotslash_guard()
                preview_dev_routes_guard()
                log_cap_guard()
                time.sleep(30)
        beat(name, {0: "done", 75: "restarting", 76: "held", 3: "refused", 42: "stopped"}.get(p.returncode, "crashed"), reason=f"exit {p.returncode}", cmd=cmd)
        if p.returncode == 0:
            break
        if p.returncode == 75:  # iteration 98: the lane asked for a fresh process at a batch boundary (kit code changed) - not a crash
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} restart requested (code changed)\n")
            continue
        if p.returncode == 76:  # root (20 Dec): a hold file was set; the lane stopped at a checkpoint and stays down (also after a restart)
            with open(LOG, "a") as f:
                f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {name} HELD at checkpoint (exit 76)\n")
            break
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
