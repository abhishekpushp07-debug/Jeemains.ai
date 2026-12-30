"""Phase 135 (Q-13502): k6-equivalent load on localhost only (k6 is not installed on this arm64 box; same model: N virtual users,
each looping its scenario with no think time, for D seconds). Scenario = the fixed path: POST /api/rf/sessions (one chapter,
30 cards, a fresh request_id each time; each VU is its own guest), plus GET /api/rf/history (a read on the same worker).
    python3 load135.py <port> <label> [vus=20] [seconds=60]   -> runs/load_<label>.json
The pool expires on its own clock (POOL_TTL 120 s), so each run starts 125 s after the previous one touched the pool: a run
sees the expiry the way a real minute of traffic does (A: one request pays the rebuild and those behind it wait on the lock)."""
import asyncio
import json
import statistics
import sys
import time
import uuid

import httpx

PORT, LABEL = sys.argv[1], sys.argv[2]
VUS, SECS = int(sys.argv[3]) if len(sys.argv) > 3 else 20, int(sys.argv[4]) if len(sys.argv) > 4 else 60
BODY = {"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "count": 30}


async def vu(i, c, end, lat, errs):
    gid = f"perf135load{uuid.uuid4().hex[:16]}"
    h = {"X-Guest-Id": gid, "content-type": "application/json"}
    while time.monotonic() < end:
        for kind in ("start", "history"):
            t0 = time.perf_counter()
            try:
                r = await (c.post("/api/rf/sessions", json={**BODY, "request_id": "perf135-" + uuid.uuid4().hex[:20]}, headers=h) if kind == "start"
                           else c.get("/api/rf/history?exam=JEE", headers=h))
                ok = r.status_code < 400
            except Exception:  # noqa: BLE001
                ok = False
            ms = (time.perf_counter() - t0) * 1000
            (lat[kind] if ok else errs).append(ms)


def pct(a, p):
    s = sorted(a)
    return round(s[min(len(s) - 1, int(p / 100 * len(s)))], 1) if s else None


async def main():
    lat, errs = {"start": [], "history": []}, []
    async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{PORT}", timeout=30, limits=httpx.Limits(max_connections=VUS + 5)) as c:
        end = time.monotonic() + SECS
        t0 = time.monotonic()
        await asyncio.gather(*(vu(i, c, end, lat, errs) for i in range(VUS)))
        took = time.monotonic() - t0
    out = {"label": LABEL, "port": PORT, "vus": VUS, "seconds": SECS, "errors": len(errs), "load": open("/proc/loadavg").read().split()[:3],
           **{k: {"n": len(v), "rps": round(len(v) / took, 1), "p50": pct(v, 50), "p95": pct(v, 95), "p99": pct(v, 99), "max": round(max(v), 1) if v else None,
                  "mean": round(statistics.mean(v), 1) if v else None} for k, v in lat.items()}}
    json.dump(out, open(f"/app/memory/product/phase135/runs/load_{LABEL}.json", "w"), indent=1)
    print(json.dumps(out))


asyncio.run(main())
