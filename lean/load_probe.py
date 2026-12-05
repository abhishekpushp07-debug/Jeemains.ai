# Small, read-only load probe against our OWN server's public reads (no sign-in, no website calls, nothing written,
# so nothing to delete afterwards). Stops by itself if more than 5% of answers are errors.
# Usage: python3 lean/load_probe.py <base_url> <concurrency> <seconds> [label]
import asyncio, json, random, sys, time
from collections import Counter, defaultdict
import aiohttp

PATHS = [("/api/app/switches", 3), ("/api/app/classes", 1), ("/api/rf/catalog?exam=JEE", 2), ("/api/matched", 2),
         ("/api/shift/home", 2), ("/api/rank/meta", 1), ("/health", 1)]
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36 jeelive-loadprobe"


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * p))] if xs else 0


async def main(base, conc, secs, label):
    pool = [p for p, w in PATHS for _ in range(w)]
    lat, status, stop = defaultdict(list), Counter(), {"why": ""}
    end = time.monotonic() + secs
    conn = aiohttp.TCPConnector(limit=conc, ttl_dns_cache=300)
    async with aiohttp.ClientSession(connector=conn, headers={"User-Agent": UA}, timeout=aiohttp.ClientTimeout(total=15)) as s:
        async def worker():
            while time.monotonic() < end and not stop["why"]:
                p = random.choice(pool)
                t = time.monotonic()
                try:
                    async with s.get(base + p) as r:
                        await r.read()
                        code = r.status
                except Exception as e:
                    code = type(e).__name__
                lat[p].append((time.monotonic() - t) * 1000)
                status[code] += 1
                n = sum(status.values())
                bad = n - status[200]
                if n >= 200 and bad / n > 0.05:
                    stop["why"] = f"stopped: {bad}/{n} errors"
        t0 = time.monotonic()
        await asyncio.gather(*(worker() for _ in range(conc)))
        took = time.monotonic() - t0
    alls = [x for v in lat.values() for x in v]
    out = {"label": label, "base": base, "concurrency": conc, "seconds": round(took, 1), "requests": len(alls),
           "rps": round(len(alls) / took, 1), "p50": round(pct(alls, .5)), "p95": round(pct(alls, .95)), "p99": round(pct(alls, .99)),
           "status": dict(status), "stop": stop["why"],
           "per_path": {p: {"n": len(v), "p50": round(pct(v, .5)), "p95": round(pct(v, .95))} for p, v in lat.items()}}
    with open(f"/app/lean/load_{label}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("label", "concurrency", "seconds", "requests", "rps", "p50", "p95", "p99", "status", "stop")}))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1].rstrip("/"), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "run"))
