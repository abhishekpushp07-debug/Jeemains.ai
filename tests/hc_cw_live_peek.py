"""Read only (5 Dec 2026): the website's High chance chapter-wise doors on TEST account B (9000004282).
GETs: open, chapters, my-mocks, coverage, and the review door (POST that makes no paper). Nothing is made or changed.
Saves the answers to /app/plan/samples/hc_live_5dec_*.json (chapter ids trimmed). Run: python3 /app/tests/hc_cw_live_peek.py"""
import json, os, uuid
import httpx

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
PHONE, PIN = "9000004282", "4282"
H = {"X-JL-Sid": "hc-peek-" + uuid.uuid4().hex, "Content-Type": "application/json"}
c = httpx.Client(timeout=60)
OUT = "/app/plan/samples"


def jl(method, path, body=None):
    r = c.request(method, f"{B}/jl/{path}", headers=H, json=body)
    try:
        j = r.json()
    except Exception:
        j = {"raw": r.text[:300]}
    return r.status_code, j


def save(name, j):
    with open(f"{OUT}/hc_live_5dec_{name}.json", "w") as f:
        json.dump(j, f, indent=1, ensure_ascii=False)


r = c.post(f"{B}/jl/auth/phone", headers=H, json={"phone": PHONE, "pin": PIN})
print("sign in:", r.status_code)
st, j = jl("GET", "high-chance/chapterwise/open?exam=jee-main"); print("open:", st, json.dumps(j.get("data")))
save("open", j)
st, j = jl("GET", "high-chance/chapters?exam=jee-main"); d = j.get("data") or {}
print("chapters:", st, "revision", d.get("revision"), "max", d.get("max_questions"), "mpq", d.get("minutes_per_question"), "error", j.get("error"))
first = None
for s in d.get("subjects", []):
    ch = s.get("chapters", [])
    print(" ", s.get("name"), s.get("short"), "without", s.get("without_chapter"), "chapters", len(ch), "total", sum(x.get("total", 0) for x in ch))
    for x in ch[:3]:
        print("    ", {k: v for k, v in x.items() if k != "ids"}, "ids", len(x.get("ids", [])))
    if ch and not first:
        first = (s.get("name"), ch[0], ch[1] if len(ch) > 1 else None)
trim = json.loads(json.dumps(j))
for s in (trim.get("data") or {}).get("subjects", []):
    for x in s.get("chapters", []):
        x["ids"] = x.get("ids", [])[:3]
save("chapters_trimmed", trim)
st, j = jl("GET", "high-chance/my-mocks?exam=jee-main&page=1&per_page=12"); d = j.get("data") or {}
print("my-mocks:", st, "total", d.get("total"), "pages", d.get("pages"), "counts", json.dumps(d.get("counts")))
for it in d.get("items", [])[:6]:
    print("  ", {k: it.get(k) for k in ("number", "kind", "mode", "title", "questions", "state", "score", "best", "tries", "chapters")}, "attempt", it.get("attempt"))
save("my_mocks", j)
st, j = jl("GET", "high-chance/coverage?exam=jee-main"); print("coverage:", st, json.dumps(j.get("data")))
save("coverage", j)
if first:
    sub, a, b = first
    chapters = [{"subject": sub, "key": a["key"]}] + ([{"subject": sub, "key": b["key"]}] if b else [])
    for body in ({"exam": "jee-main", "mode": "weightage", "chapters": chapters, "total": 5},
                 {"exam": "jee-main", "mode": "weightage", "chapters": chapters, "total": 5, "more": chapters[:1]},
                 {"exam": "jee-main", "mode": "weightage", "chapters": chapters, "counts": {"Physics": 4, "Chemistry": 0, "Mathematics": 0}},
                 {"exam": "jee-main", "mode": "chapter_pick", "chapters": chapters, "question_ids": a.get("ids", [])[:2]},
                 {"exam": "jee-main", "mode": "weightage", "chapters": chapters, "total": 76}):
        st, j = jl("POST", "high-chance/chapterwise/review", body)
        print("review", json.dumps({k: v for k, v in body.items() if k != "chapters"})[:120], "->", st, json.dumps(j.get("data") or j.get("error"))[:700])
    save("review", j)
