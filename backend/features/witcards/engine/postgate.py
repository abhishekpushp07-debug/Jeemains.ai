"""Iteration 97: the supervised post-gate lane. Whenever the live card count or a chapter's cards change (a lane imported a chapter),
it runs the $0 live-content gates (content_audit --fix: key-fact faces, title flows, callout leaders, value match, fragments) and
the NCERT-number labelling (numgate --fix). Runs forever under the watchdog; never spends.
Launch: python3 -m features.witcards.engine.watchdog postgate -- python3 -m features.witcards.engine.postgate"""
import glob
import os
import subprocess
import sys
import time

from .core import db


def sig() -> tuple:
    W = db()["witcards"]
    return W.count_documents({"hidden": {"$ne": True}}), W.count_documents({})


IDLE_MIN = 10  # root (iteration 103): alert when a lane is idle > 10 min while it still has queued work
_alerted: dict = {}


def queued(name: str) -> str:
    """What the lane still has to do ('' = nothing)."""
    if name == "depthbio":
        import json
        from . import bio_targets as T, depth_lane as L
        seen = {d["chapter"] for d in json.load(open(L.OUT))}
        left = [c for c in T.targets() if c not in seen and L.live_n(c) >= 30]
        return f"{len(left)} depth chapters left" if left else ""
    if name in ("jeefill", "jeefillm"):  # owner-topup-100 lanes: chapters of the plan not yet done and not in an exhausted bucket
        import json
        import os
        from . import jeefill104 as J
        p = f"/app/memory/product/phase62/depth_progress_jeefill104{'_maths' if name == 'jeefillm' else ''}.json"
        out = json.load(open(p)) if os.path.exists(p) else {}
        left = [c for c, b in J.plan("maths" if name == "jeefillm" else "chem-phy") if c not in out and b not in out.get("_exhausted", [])]
        return f"{len(left)} JEE fill chapters left" if left else ""
    return "its run did not finish"


def idle_check(now: float | None = None) -> list[str]:
    import glob
    import json
    from datetime import datetime
    now = now or time.time()
    out = []
    for f in glob.glob("/app/backend/data/lane_heartbeat/*.json"):
        try:
            with open(f) as fh:
                b = json.load(fh)
        except (OSError, ValueError):  # a heartbeat mid-write: read it next minute
            continue
        name, st = b["name"], b["state"]
        at = datetime.fromisoformat(b["at"]).timestamp()
        lo = datetime.fromisoformat(b["last_output_at"]).timestamp() if b.get("last_output_at") else at
        if st == "paused-disk":
            out.append(f"DISK-LOW {name}: paused - {b.get('reason', '')}")
            continue
        if st == "running" and now - at > 180:
            why = f"heartbeat stale {int((now - at) / 60)} min (watchdog not running)"
        elif st == "running" and now - lo > IDLE_MIN * 60 and name != "postgate":  # postgate is quiet between gate runs by design
            why = f"running but no output for {int((now - lo) / 60)} min"
        elif st in ("stopped", "crashed", "gave-up") and now - at > IDLE_MIN * 60:
            why = f"{st} for {int((now - at) / 60)} min ({b.get('reason', '')[:120]})"
        else:
            continue
        q = queued(name) if st != "done" else ""
        if not q:
            continue
        if now - _alerted.get(name, 0) >= IDLE_MIN * 60:
            _alerted[name] = now
            out.append(f"LANE-IDLE-ALERT {name}: {why} - queued work: {q}")
    return out


def main():
    last, t_gate, t_story = None, 0.0, 0.0
    while True:
        for a in idle_check():
            print(a, flush=True)
            with open("/app/backend/data/witcards_watchdog.log", "a") as f:
                f.write(time.strftime("%Y-%m-%dT%H:%M:%S+00:00 ", time.gmtime()) + a + "\n")
        if time.time() - t_gate < 300:
            time.sleep(60)
            continue
        t_gate = time.time()
        for old_log in glob.glob("/var/log/mongodb.out.log.[3-9]") + glob.glob("/var/log/mongodb.out.log.1[0-9]"):
            try:  # Phase 74 (REQ-7431): Mongo's rotated logs capped at 2 x 50 MB until supervisor reloads its new backups=2
                os.remove(old_log)
                print("POSTGATE mongo log trimmed", old_log, flush=True)
            except OSError:
                pass
        try:  # Phase 71: a chapter's live count may not fall > 20% without a logged reason
            from . import countgate
            for a in countgate.check():
                print(a, flush=True)
                with open("/app/backend/data/witcards_watchdog.log", "a") as f:
                    f.write(time.strftime("%Y-%m-%dT%H:%M:%S+00:00 ", time.gmtime()) + a + "\n")
        except Exception as e:  # noqa: BLE001 - the gate must never stop the other gates
            print("POSTGATE countgate error", repr(e)[:200], flush=True)
        s = sig()
        if s != last:
            for mod, flag in (("features.witcards.engine.content_audit", "--fix"), ("features.witcards.engine.numgate", "--fix"),
                              ("features.witcards.engine.fix99", "--apply"), ("features.witcards.engine.figlock", "--enforce")):  # iteration 99: the $0 text / figure gates on every new card
                r = subprocess.run([sys.executable, "-m", mod, flag], capture_output=True, text=True, cwd="/app/backend")
                print("POSTGATE", s, mod.rsplit(".", 1)[-1], (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:300], flush=True)
            if time.time() - t_story >= 1800:  # Phase 66 (REQ-6610): rebuild the Stories rings after content changes, at most twice an hour
                t_story = time.time()
                r = subprocess.run([sys.executable, "-m", "features.stories.build66"], capture_output=True, text=True, cwd="/app/backend")
                print("POSTGATE", s, "stories", (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:200], flush=True)
            last = sig()


if __name__ == "__main__":
    from .supervised import require
    require("postgate")
    main()
