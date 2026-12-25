"""Phase 105 copy of phase102/p102_load.py: WAIT=<s> after the first healthy reply (0 = load right after a restart), LABEL names /tmp/p105/load_<LABEL>.json."""
"""Phase 102 (JRN-10205, Q-10202/10203/10204): backend load test on a CAPPED server.
    cd /app/backend && python3 /app/memory/product/phase102/p102_load.py [students=100] [seconds=90]

- The server is a second uvicorn on port 8302 against the preview database, in its normal preview mode. It is pinned to
  one core (taskset) with a SIGSTOP/SIGCONT duty cycle of 25%, so it gets ~0.25 CPU, as in phase98/slowcpu_r1. Memory is
  watched against 1 GiB.
- Read-only traffic only, so it never writes student data. N virtual students are guests with test ids (pytest-load-*),
  each with think time 1–3 s, weighted over the top student read routes: Colleges, Home, Wit Cards, Rank, Match, Rapid
  Fire, Stories, health.
- A probe coroutine inside the server is not possible from outside, so loop lag is read as /api/health latency (an
  async no-op route): its max is the loop lag bound.
- Output: p50 / p95 / max per route, unexpected errors (5xx, timeouts), /api/health max, peak RSS. Written to
  /tmp/p105/load_" + os.environ.get("LABEL", "x") + ".json.
"""
import asyncio
import json
import os
import random
import signal
import subprocess
import sys
import threading
import time

import httpx
import psutil

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 90
WARM = int(sys.argv[3]) if len(sys.argv) > 3 else 0  # seconds of light traffic first (steady state: past the server's gc.freeze at 20/60 s)
PORT, DUTY = 8302, 0.25
B = f"http://127.0.0.1:{PORT}/api"


def routes(cids):
    c = random.choice(cids)
    return random.choices([
        ("colleges/index", "/colleges/index"), ("colleges/index?exam", "/colleges/index?exam=JEE"), ("colleges/{cid}", f"/colleges/{c}"),
        ("colleges/updates", "/colleges/updates"), ("content/syllabus", random.choice(["/content/syllabus?exam=JEE", "/content/syllabus?exam=NEET"])),
        ("app/home", "/app/home"), ("match/v1/catalog", "/match/v1/catalog"), ("rank/meta", "/rank/meta"),
        ("stories/rings", "/stories/rings?exam=JEE"), ("rf/catalog", "/rf/catalog?exam=JEE"), ("health", "/health"),
        ("rf/league/gangwar", "/rf/league/gangwar"), ("art", "/art/v1/ca/384/b2594f05809bf812_IMG-20261223-WA0215.webp"),
    ], weights=[14, 6, 14, 4, 10, 8, 6, 6, 8, 6, 6, 3, 3])[0]


class Server:
    def __init__(self):
        env = dict(os.environ)
        env["WITCARDS_STALL_SAMPLER"] = "1"  # rehearsal only: the stall sampler (telemetry)
        self.p = subprocess.Popen(["taskset", "-c", "5", sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
                                  cwd="/app/backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.stop, self.rss = False, 0
        threading.Thread(target=self._duty, daemon=True).start()

    def _duty(self):
        on, off = 0.025, 0.025 * (1 - DUTY) / DUTY
        while not self.stop:
            time.sleep(on)
            try:
                os.killpg(self.p.pid, signal.SIGSTOP)
                time.sleep(off)
                os.killpg(self.p.pid, signal.SIGCONT)
                self.rss = max(self.rss, sum(c.memory_info().rss for c in [psutil.Process(self.p.pid)] + psutil.Process(self.p.pid).children(recursive=True)))
            except Exception:
                return

    def end(self):
        self.stop = True
        try:
            os.killpg(self.p.pid, signal.SIGCONT)
            os.killpg(self.p.pid, signal.SIGTERM)
        except Exception:
            pass


async def main():
    srv = Server()
    async with httpx.AsyncClient(timeout=30) as cx:
        for _ in range(240):
            try:
                if (await cx.get(B + "/health")).status_code == 200:
                    break
            except Exception:
                pass
            await asyncio.sleep(0.5)
        await asyncio.sleep(float(os.environ.get("WAIT", "20")))  # let the background start-up jobs settle (they still run under the cap)
        for _ in range(WARM):
            await cx.get(B + "/health"); await asyncio.sleep(1)
        if not os.environ.get("NOSTALL"):
            await cx.get(B + "/telemetry/stalls?reset=1")  # starts the sampler (it walks the GC lists once)
            await asyncio.sleep(2)
        await cx.get(B + "/telemetry/loop?reset=1")
        if os.environ.get("DIAG") == "2":
            marks = []
            for path in ["/health", "/colleges/index", "/content/syllabus?exam=JEE", "/app/home", "/stories/rings?exam=JEE", "/rank/meta", "/rf/catalog?exam=JEE", "/match/v1/catalog"]:
                await asyncio.sleep(2)
                t0 = time.perf_counter(); r = await cx.get(B + path); marks.append((path, r.status_code, round((time.perf_counter() - t0) * 1000)))
            await asyncio.sleep(2)
            print("DIAG2", marks, (await cx.get(B + "/telemetry/loop")).json())
            srv.end()
            return
        cids = [r["id"] for r in (await cx.get(B + "/colleges/index")).json().get("colleges", [])[:200]] or ["iit-bhu-varanasi"]
        if os.environ.get("DIAG"):  # Phase 105 diagnosis: the harness's own set-up calls, nothing else
            cids = [r["id"] for r in (await cx.get(B + "/colleges/index")).json().get("colleges", [])[:200]]
            await asyncio.sleep(5)
            print("DIAG", (await cx.get(B + "/telemetry/loop")).json())
            srv.end()
            return
    lat: dict = {}
    errors: list = []
    end = time.time() + SECS

    async def student(i):
        async with httpx.AsyncClient(timeout=15, headers={"X-Guest-Id": f"pytest-load-{i}", "Accept-Encoding": "gzip"}) as cx:
            await asyncio.sleep(random.random() * 3)
            while time.time() < end:
                name, path = routes(cids)
                t0 = time.perf_counter()
                try:
                    r = await cx.get(B + path)
                    ms = (time.perf_counter() - t0) * 1000
                    lat.setdefault(name, []).append(ms)
                    if r.status_code >= 500:
                        errors.append((name, r.status_code))
                except Exception as e:
                    errors.append((name, type(e).__name__))
                await asyncio.sleep(1 + 2 * random.random())

    await asyncio.gather(*(student(i) for i in range(N)))
    async with httpx.AsyncClient(timeout=30) as cx:
        loop = (await cx.get(B + "/telemetry/loop")).json(); stl = (await cx.get(B + "/telemetry/stalls")).json()
        print("STALLS", json.dumps(stl)[:1500]); print("GC", json.dumps(stl.get("gc")))
    srv.end()
    q = lambda v, p: round(sorted(v)[min(len(v) - 1, int(len(v) * p))]) if v else None  # noqa: E731
    allv = [x for v in lat.values() for x in v]
    out = {"students": N, "seconds": SECS, "duty": DUTY, "requests": len(allv), "rps": round(len(allv) / SECS, 1),
           "p50": q(allv, .5), "p95": q(allv, .95), "max": q(allv, 1), "unexpected_errors": len(errors), "errors_sample": errors[:5],
           "health_max_ms": q(lat.get("health", []), 1), "loop_lag": loop, "peak_rss_mb": round(srv.rss / 2**20),
           "routes": {k: {"n": len(v), "p50": q(v, .5), "p95": q(v, .95), "max": q(v, 1)} for k, v in sorted(lat.items())}}
    json.dump(out, open("/tmp/p105/load_" + os.environ.get("LABEL", "x") + ".json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "routes"}))
    for k, v in out["routes"].items():
        print(f"  {k:<22} n {v['n']:>5}  p50 {v['p50']:>6}  p95 {v['p95']:>6}  max {v['max']:>6}")


asyncio.run(main())
