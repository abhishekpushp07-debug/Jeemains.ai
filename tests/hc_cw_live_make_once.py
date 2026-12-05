"""ONE real chapter-wise mock on TEST account B (9000004282) only, 5 Dec 2026: review (no paper) -> make with request_key +
expected -> the same key again gives the same paper -> it shows in "Mere High chance mocks" as Start. The paper is NOT started.
Nothing is deleted. Run once: python3 /app/tests/hc_cw_live_make_once.py"""
import json, os, uuid
import httpx

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
H = {"X-JL-Sid": "hc-make-" + uuid.uuid4().hex, "Content-Type": "application/json"}
c = httpx.Client(timeout=60)

def jl(method, path, body=None):
    r = c.request(method, f"{B}/jl/{path}", headers=H, json=body)
    return r.status_code, r.json()

print("sign in:", c.post(f"{B}/jl/auth/phone", headers=H, json={"phone": "9000004282", "pin": "4282"}).status_code)
st, j = jl("GET", "high-chance/chapters?exam=jee-main")
phy = next(s for s in j["data"]["subjects"] if s["name"] == "Physics")
chapters = [{"subject": "Physics", "key": ch["key"]} for ch in phy["chapters"][:2]]
ask = {"exam": "jee-main", "mode": "weightage", "chapters": chapters, "total": 3}
st, j = jl("POST", "high-chance/chapterwise/review", ask)
rows = j["data"]["rows"]
print("review:", st, [(r["name"], r["n"], r["new"], r["again"]) for r in rows], j["data"]["count"], j["data"]["minutes"], j["data"]["maximum"])
key = "app-test-" + uuid.uuid4().hex[:16]
expected = [{"subject": r["subject"], "key": r["key"], "n": r["n"]} for r in rows if r["n"] > 0]
st, j = jl("POST", "high-chance/chapterwise/papers", {**ask, "request_key": key, "expected": expected})
print("make:", st, j.get("data") or j.get("error"))
sid = (j.get("data") or {}).get("set_id")
st, j2 = jl("POST", "high-chance/chapterwise/papers", {**ask, "request_key": key, "expected": expected})
print("same key again:", st, (j2.get("data") or {}).get("set_id") == sid)
st, j = jl("GET", "high-chance/my-mocks?exam=jee-main&page=1&per_page=12")
top = j["data"]["items"][0]
print("my-mocks newest:", {k: top.get(k) for k in ("number", "paper_id", "kind", "mode", "title", "questions", "minutes", "maximum", "chapters", "state")}, "same paper:", top.get("paper_id") == sid)
print("counts:", json.dumps(j["data"]["counts"]))
