"""Phase 107 (REQ-10709): API smoke against any base URL.  python3 scripts/p107_smoke_api.py https://<host>
Read-only GETs plus one anonymous beacon; exits 1 on any failure."""
import json, sys, time, urllib.request
UA = {"User-Agent": "witcards-smoke/1.0 (p107)"}
B = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8001"
def get(p, want=200, hdr=None):
    t = time.monotonic(); r = urllib.request.Request(B + p, headers={**UA, **(hdr or {})})
    try:
        with urllib.request.urlopen(r, timeout=20) as x: code, body = x.status, x.read()
    except urllib.error.HTTPError as e: code, body = e.code, b""
    return code == want, code, round((time.monotonic() - t) * 1000), body
checks = [("/api/openapi.json", 200), ("/api/health/deep", 200), ("/api/health/content", 200), ("/api/colleges/index?stream=engineering&v=2", 200),
          ("/api/colleges/index?stream=medical&v=2", 200), ("/api/perf/v1/owner/sessions", 404), ("/api/perf/v1/owner/errors", 404)]
fails = 0
for p, w in checks:
    ok, code, ms, body = get(p, w)
    extra = ""
    if ok and p.startswith("/api/health/deep"): d = json.loads(body); ok = d.get("ok") is True; extra = d.get("mode", "")
    if ok and "colleges/index" in p: d = json.loads(body); ok = len(d.get("colleges") or d.get("rows") or d.get("items") or []) > 0 or len(body) > 1000
    fails += not ok
    print(("PASS" if ok else "FAIL"), code, f"{ms}ms", p, extra)
r = urllib.request.Request(B + "/api/perf/v1/beacon", data=b'{"v":1,"session":"smoke-p107-0001","surface":"web"}', headers={**UA, "Content-Type": "text/plain"}, method="POST")
try: code = urllib.request.urlopen(r, timeout=20).status
except urllib.error.HTTPError as e: code = e.code
fails += code != 204; print("PASS" if code == 204 else "FAIL", code, "beacon")
print("SMOKE", "OK" if not fails else f"{fails} FAILED"); sys.exit(1 if fails else 0)
