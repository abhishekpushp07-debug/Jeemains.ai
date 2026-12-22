"""Phase 98 R1-fix: measure a production-mode start on a SLOW CPU (taskset to one core + a SIGSTOP/SIGCONT duty cycle of ~25%,
like a 250m-CPU pod) against scratch DBs: startup-to-healthy, load time, peak RSS, max /api/health latency, max loop lag.
Scenarios: a = empty DB; kill = (a) killed mid-load then restarted (resume); b = old-bundle DB; c = restart of b.
Each scratch DB is dropped right after use; it pauses if /app falls under 300 MB free.
    python3 /app/memory/product/phase98/slowcpu_r1.py [duty=0.25]"""
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time

import httpx
import psutil

sys.path.insert(0, "/app/memory/product/phase98")
sys.path.insert(0, "/app/backend")
import dryrun_r1 as D  # noqa: E402

DUTY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.25
OUT: dict = {"duty": DUTY}


def free_mb():
    return shutil.disk_usage("/app").free // 2**20


def wait_disk():
    while free_mb() < 300:
        print("pausing: /app free", free_mb(), "MB", flush=True)
        time.sleep(30)


class Run:
    def __init__(self, dbname):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SUPABASE", "DEV_ROUTES", "MATCH_"))}
        env.update(DB_NAME=dbname, COLLEGES_MODE="production", CONTENT_GRACE_S="20")
        self.t0 = time.monotonic()
        self.p = subprocess.Popen(["taskset", "-c", "0", sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(D.PORT)],
                                  cwd="/app/backend", env=env, stdout=open(f"/tmp/slow_{dbname}.log", "a"), stderr=subprocess.STDOUT, preexec_fn=os.setsid)
        self.stop_flag, self.peak = False, 0
        threading.Thread(target=self._throttle, daemon=True).start()

    def _throttle(self):
        on, off = 0.025, 0.025 * (1 - DUTY) / DUTY
        while not self.stop_flag and self.p.poll() is None:
            try:
                ps = psutil.Process(self.p.pid)
                self.peak = max(self.peak, ps.memory_info().rss)
                time.sleep(on)
                os.killpg(self.p.pid, signal.SIGSTOP)
                time.sleep(off)
                os.killpg(self.p.pid, signal.SIGCONT)
            except (psutil.Error, ProcessLookupError):
                break

    def wait(self, until_loaded=True, kill_when=None):
        healthy, lat = None, []
        while time.monotonic() - self.t0 < 1500:
            try:
                t = time.monotonic()
                r = httpx.get(D.B + "/health", timeout=10)
                if healthy is not None or r.status_code == 200:
                    lat.append(time.monotonic() - t)
                if r.status_code == 200 and healthy is None:
                    healthy = time.monotonic() - self.t0
                if healthy is not None:
                    c = httpx.get(D.B + "/health/content", timeout=10).json()
                    if kill_when and kill_when(c):
                        return {"killed_at_s": round(time.monotonic() - self.t0, 1), "progress": c.get("progress"), "status": c["status"]}
                    if c["status"] not in ("pending", "loading") and c["match_release"]["status"] not in ("idle", "loading"):
                        return {"healthy_s": round(healthy, 1), "loaded_s": round(time.monotonic() - self.t0, 1), "peak_rss_mb": round(self.peak / 1e6),
                                "health_max_ms": round(max(lat) * 1000), "health_p95_ms": round(sorted(lat)[int(len(lat) * .95) - 1] * 1000),
                                "loop_lag_max_ms": c.get("loop_lag_max_ms"), "content": {k: c.get(k) for k in ("status", "inserted", "resynced_hash", "resynced", "seconds", "files_ok")},
                                "match_release": {k: c["match_release"].get(k) for k in ("status", "packs_inserted", "sets_replaced", "chapters_replaced", "portal", "seconds")}}
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        raise RuntimeError("timeout")

    def end(self):
        self.stop_flag = True
        time.sleep(0.2)
        try:
            os.killpg(self.p.pid, signal.SIGCONT)
            os.killpg(self.p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.p.wait(20)


def scenario(label, dbname, check=True, kill_when=None):
    wait_disk()
    r = Run(dbname)
    try:
        OUT[label] = r.wait(kill_when=kill_when)
        if check and not kill_when:
            OUT[label]["checks"] = D.checks(D.client[dbname], label)
    finally:
        r.end()
    print(label, json.dumps(OUT[label], default=str)[:900], flush=True)


def main():
    a, b = D.DB_NAME + "_scratch_r1fa", D.DB_NAME + "_scratch_r1fb"
    for n in (a, b):
        D.client.drop_database(n)
    OUT["free_before_mb"] = free_mb()
    only_b = len(sys.argv) > 2 and sys.argv[2] == "b"
    try:
        if only_b:
            OUT["b_prefill"] = D.prefill_old(D.client[b])
            scenario("b", b)
            return
        scenario("kill_mid_load", a, kill_when=lambda c: (c.get("progress") or {}).get("collection") == "witcards" and (c["progress"].get("applied") or 0) >= 4000)
        scenario("resume_after_kill", a)
        D.client.drop_database(a)
        scenario("a", a)
        D.client.drop_database(a)
        OUT["b_prefill"] = D.prefill_old(D.client[b])
        scenario("b", b)
        scenario("c", b)
    finally:
        for n in (a, b):
            D.client.drop_database(n)
        OUT["free_after_mb"] = free_mb()
        json.dump(OUT, open("/app/memory/product/phase98/slowcpu_r1" + ("_b_hardened" if len(sys.argv) > 2 else "") + ".json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
