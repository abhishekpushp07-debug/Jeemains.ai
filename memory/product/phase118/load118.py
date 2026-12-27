"""P118 load tool (REQ-11801, REQ-11807): N virtual students against a local production-like stack.

Each virtual student loops a launch-day session with think time (mean THINK s between actions):
  Home bits -> Wit Cards chapter -> Rapid Fire sprint (start, then complete after the round time) -> Match round start ->
  Colleges -> Rank -> beacon; 1 in 100 also opens a duel WebSocket and holds it. One shared keep-alive pool (the box has only
  1,024 local ports), so a virtual student is a coroutine, not a socket - like phones behind the platform's ingress.
Usage: python load118.py --base http://127.0.0.1:8030 --users 1000 --ramp 60 --hold 120 --out /tmp/p118/s1k.json
Reports per action and overall: count, errors (non-2xx/3xx or exception), p50/p95/p99 ms, rps."""
import argparse
import asyncio
import json
import random
import time
import uuid

import aiohttp

CHS = ["jee-phy-11-laws-of-motion", "jee-phy-11-units-and-measurement", "jee-chem-11-equilibrium", "jee-math-11-statistics",
       "neet-bio-12-ecosystem", "neet-bio-12-evolution", "jee-math-11-probability", "neet-bio-11-plant-kingdom"]
STATS: dict = {}
STOP = False
OFFSET = 0


CODES: dict = {}


def rec(name, ms, ok, code=0):
    s = STATS.setdefault(name, {"ms": [], "err": 0})
    s["ms"].append(ms)
    if not ok:
        s["err"] += 1
        CODES[f"{name}:{code}"] = CODES.get(f"{name}:{code}", 0) + 1


async def call(sess, name, method, url, **kw):
    t = time.perf_counter()
    try:
        async with sess.request(method, url, **kw) as r:
            body = await r.read()
            ok = r.status < 400
            rec(name, (time.perf_counter() - t) * 1000, ok, r.status)
            return r.status, body
    except Exception as e:
        rec(name, (time.perf_counter() - t) * 1000, False, type(e).__name__)
        return 0, b""


async def student(sess, base, think, ws_share, n):
    g = {"X-Guest-Id": f"load118-{uuid.uuid4().hex[:14]}", "X-Real-IP": f"100.{64 + (n + OFFSET) % 60}.{((n + OFFSET) // 250) % 250}.{(n + OFFSET) % 250}"}
    exam = "NEET" if n % 3 == 0 else "JEE"
    ws = None
    if random.random() < ws_share:
        st, b = await call(sess, "duel_create", "POST", f"{base}/api/rf/duels", headers=g,
                           json={"exam": exam, "picks": [{"subject": "Physics"}], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex})
        try:
            did = json.loads(b)["id"]
            t = time.perf_counter()
            ws = await sess.ws_connect(f"{base.replace('http', 'ws')}/api/rf/duels/{did}/ws", heartbeat=25)
            await ws.send_str(json.dumps({"guest": g["X-Guest-Id"]}))
            await asyncio.wait_for(ws.receive(), 10)
            rec("duel_ws", (time.perf_counter() - t) * 1000, True)
        except Exception:
            rec("duel_ws", 0, False)
    sleep = lambda: asyncio.sleep(random.expovariate(1 / think))  # noqa: E731
    while not STOP:
        ch = random.choice(CHS)
        await call(sess, "home_counts", "GET", f"{base}/api/witcards/counts?exam={exam}", headers=g)
        await call(sess, "stories", "GET", f"{base}/api/stories/rings", headers=g)
        await sleep()
        await call(sess, "witcards_chapter", "GET", f"{base}/api/witcards/chapter/{ch}", headers=g)
        await sleep()
        st, b = await call(sess, "rf_start", "POST", f"{base}/api/rf/sessions", headers=g,
                           json={"exam": exam, "picks": [{"subject": "Physics"}], "count": 30, "request_id": uuid.uuid4().hex})
        try:
            s = json.loads(b)
            await asyncio.sleep(random.uniform(8, 20))  # the round itself
            res = [{"card_id": c["id"], "outcome": random.choice(["correct", "incorrect"]), "choice": c["answer"], "ms": 3000} for c in s["cards"][:10]]
            await call(sess, "rf_complete", "POST", f"{base}/api/rf/sessions/{s['id']}/complete", headers=g, json={"results": res})
        except Exception:
            pass
        await sleep()
        await call(sess, "match_start", "POST", f"{base}/api/match/v1/sessions", headers=g,
                   json={"chapter_id": "jee-phy-11-laws-of-motion", "level": 1, "rules_version": "2.0.0"})
        await sleep()
        await call(sess, "colleges", "GET", f"{base}/api/colleges/index", headers=g)
        await call(sess, "rank_meta", "GET", f"{base}/api/rank/meta", headers=g)
        await call(sess, "beacon", "POST", f"{base}/api/perf/v1/beacon", headers=g, json={})
        await sleep()
    if ws is not None:
        await ws.close()


def pct(a, p):
    return round(sorted(a)[min(len(a) - 1, int(len(a) * p))], 1) if a else None


async def main(a):
    global STOP
    # --uds: talk to the stack over a Unix socket. This box has only 1,024 outbound TCP ports (32768-33791, read-only sysctl),
    # shared by the generator AND every worker's Mongo pool; over TCP the 10k stage measured the port table, not the app.
    conn = (aiohttp.UnixConnector(path=a.uds, limit=a.conns, keepalive_timeout=250) if a.uds
            else aiohttp.TCPConnector(limit=a.conns, keepalive_timeout=250))
    async with aiohttp.ClientSession(connector=conn, timeout=aiohttp.ClientTimeout(total=30)) as sess:
        tasks, t0 = [], time.time()
        for n in range(a.users):
            tasks.append(asyncio.create_task(student(sess, a.base, a.think, a.ws_share, n)))
            await asyncio.sleep(a.ramp / a.users)
        ws = STATS.get("duel_ws"); STATS.clear()  # measure the hold only, at full load (the WS joins happened during the ramp)
        if ws: STATS["duel_ws"] = ws
        th = time.time()
        await asyncio.sleep(a.hold)
        STOP = True
        dur = time.time() - th
        snap = {k: {"ms": list(v["ms"]), "err": v["err"]} for k, v in STATS.items()}
        await asyncio.wait(tasks, timeout=40)
    allms = [x for v in snap.values() for x in v["ms"]]
    errs = sum(v["err"] for v in snap.values())
    out = {"users": a.users, "hold_s": round(dur), "requests": len(allms), "rps": round(len(allms) / dur, 1), "errors": errs,
           "error_pct": round(100 * errs / max(1, len(allms)), 3), "p50": pct(allms, .5), "p95": pct(allms, .95), "p99": pct(allms, .99),
           "by_action": {k: {"n": len(v["ms"]), "err": v["err"], "p95": pct(v["ms"], .95)} for k, v in sorted(snap.items())}, "ramp_s": a.ramp, "error_codes": dict(sorted(CODES.items(), key=lambda x: -x[1])[:12]),
           "total_s": round(time.time() - t0)}
    out["raw"] = {k: v["ms"] for k, v in snap.items()}  # lets several generator shards merge into one exact p95
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "by_action"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="http://127.0.0.1:8030")
    p.add_argument("--users", type=int, default=1000)
    p.add_argument("--ramp", type=float, default=60)
    p.add_argument("--hold", type=float, default=120)
    p.add_argument("--think", type=float, default=20.0)
    p.add_argument("--ws-share", type=float, default=0.01)
    p.add_argument("--conns", type=int, default=300)
    p.add_argument("--out", default="/tmp/p118/out.json")
    p.add_argument("--uds", default="", help="Unix socket of the stack (base URL host is then only the Host header)")
    p.add_argument("--offset", type=int, default=0, help="user-number offset when several generator shards run side by side")
    _a = p.parse_args()
    OFFSET = _a.offset
    asyncio.run(main(_a))
