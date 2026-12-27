"""Phase 113b (REQ-11351): 60 public API requests while a headless harness runs (niced). p95 and the >2 s count."""
import json, os, statistics, sys, time, urllib.request
B = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL")][0]
P = ["/api/colleges/index", "/api/match/v1/catalog", "/api/rank/meta", "/api/rank/neet/state/meta", "/api/content/syllabus?exam=JEE", "/api/health"]
out = []
for i in range(60):
    u = B + P[i % len(P)]
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"accept-encoding": "gzip", "user-agent": "Mozilla/5.0 (p113b probe)"}), timeout=30) as r:
            r.read(); code = r.status
    except Exception as e:
        code = getattr(e, "code", 0)
    out.append({"path": P[i % len(P)], "ms": round((time.perf_counter() - t) * 1000), "code": code})
    time.sleep(1)
ms = sorted(x["ms"] for x in out)
res = {"n": len(out), "p50": ms[len(ms) // 2], "p95": ms[int(len(ms) * 0.95) - 1], "max": ms[-1], "over_2s": sum(m > 2000 for m in ms), "codes": sorted({x["code"] for x in out})}
print(json.dumps(res)); json.dump({"summary": res, "rows": out}, open(sys.argv[1], "w"), indent=1)
