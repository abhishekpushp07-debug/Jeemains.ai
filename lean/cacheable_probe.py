# Which website reads are the same for everyone (could be shared), and what the website says about caching them.
# TEST A and TEST B, read-only GETs through our server. Prints only headers, sizes, timings and whether bodies match.
import hashlib, json, sys, time, uuid
import httpx
sys.path.insert(0, "/app/lean")
from ctx import stats  # noqa: E402
B = "http://localhost:8001/api/jl"
PATHS = sys.argv[1:] or ["catalog/exams", "exam-navigation/jee-main/catalogue?kind=chapters", "pyq/jee-main", "exam-navigation/jee-main",
                         "score200/tracks", "matched", "sections?exam=jee-main"]
def session(phone, pin):
    c = httpx.Client(timeout=60); h = {"X-JL-Sid": "probe-" + uuid.uuid4().hex}
    c.post(f"{B}/auth/phone", headers=h, json={"phone": phone, "pin": pin}); return c, h
A, Bb = session("9000004281", "4281"), session("9000004282", "4282")
anon = (httpx.Client(timeout=60), {"X-JL-Sid": "probe-anon-" + uuid.uuid4().hex})
for p in PATHS:
    out, ms = [], []
    for name, (c, h) in (("A", A), ("B", Bb), ("anon", anon)):
        t = time.time(); r = c.get(f"{B}/{p}", headers=h); ms.append((time.time() - t) * 1000)
        body = r.content
        out.append((name, r.status_code, len(body), hashlib.sha1(body).hexdigest()[:8], r.headers.get("cache-control"), r.headers.get("etag"), r.headers.get("vary"), r.headers.get("server-timing")))
    same = len({o[3] for o in out if o[1] == 200}) == 1
    print(f"== {p}  same-for-all={same}  {stats(ms)}")
    for o in out: print("  ", o)
