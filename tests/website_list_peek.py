# Read-only: the status of every website door of the work list, on LIVE jeelive.ai, through the app's server.
# A TEST account only (phone and PIN from the environment, never written here): one sign-in, then GETs only.
# Nothing is started, answered, saved, made or submitted. Usage:
#   JL_TEST_PHONE=... JL_TEST_PIN=... python3 /app/tests/website_list_peek.py
import json
import os
import urllib.error
import urllib.request
import uuid

BACKEND, SID = os.environ.get("BACKEND", "http://localhost:8001"), str(uuid.uuid4())


def call(path, body=None):
    req = urllib.request.Request(BACKEND + "/api/jl" + path, data=None if body is None else json.dumps(body).encode(),
                                 method="GET" if body is None else "POST",
                                 headers={"Accept": "application/json", "Content-Type": "application/json", "X-JL-Sid": SID})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    try:
        doc = json.loads(raw)
    except ValueError:
        doc = None
    data = doc.get("data", doc) if isinstance(doc, dict) and "data" in doc else doc
    return status, data, raw.decode(errors="replace")


def line(name, status, extra=""):
    print(f"{name}: {status}{(' · ' + extra) if extra else ''}")


s, d, _ = call("/auth/phone", {"phone": os.environ["JL_TEST_PHONE"], "pin": os.environ["JL_TEST_PIN"]})
user = (d or {}).get("user", d) if isinstance(d, dict) else {}
line("sign-in POST /auth/phone", s, f"display_name in its user: {'display_name' in (user or {})}")
s, d, _ = call("/auth/me")
me = (d or {}).get("user", d) if isinstance(d, dict) else {}
line("GET /auth/me", s, f"display_name key: {'display_name' in (me or {})}, value set: {bool((me or {}).get('display_name'))}")

s, d, raw = call("/choice/bank?exam=jee-main")
keys = {k: d.get(k) for k in ("pick", "random", "misfire", "shuffle", "shuffle_more", "shuffle_exact", "max_questions")} if isinstance(d, dict) else raw[:120]
line("GET /choice/bank?exam=jee-main (door A)", s, json.dumps(keys))

rows, first_page = [], {}
for subject in ("Physics", "Chemistry", "Mathematics"):
    page = 1
    while True:
        s, d, _ = call(f"/exam-navigation/jee-main/catalogue?kind=chapters&subject={subject}&q=&page={page}&per_page=100")
        d = d or {}
        items = d.get("items") or []
        if page == 1:
            first_page[subject] = (len(items), d.get("pages"))
        rows += items
        if page >= (d.get("pages") or 1) or page >= 12:
            break
        page += 1
mins = sorted({(r.get("rules") or {}).get("minutes") for r in rows}, key=str)
line("chapter-wise catalogue (per_page=100)", "read",
     f"tests {len(rows)}; first page rows/pages {first_page}; minutes seen {mins}; rows with class_level "
     f"{sum('class_level' in r for r in rows)}")

first = rows[0]["id"] if rows else "x"
s, d, raw = call(f"/choice/chapters/{first}/questions?page=1")
line("GET /choice/chapters/<id>/questions?page=1 (door B)", s,
     f"items {len((d or {}).get('items') or [])}" if s == 200 and isinstance(d, dict) else raw[:100])

for path in ("/high-chance/bank?exam=jee-main", "/high-chance/subjects/Physics/questions?page=1", "/matched",
             "/shift-papers", "/series/all-india-jee/leaderboard", "/series/all-india-jee/my-days",
             "/profile/rank-details", "/my/misfire/mocks?page=1", f"/question-tags/{first}"):
    s, d, raw = call(path)
    extra = ""
    if path == "/matched" and s == 200 and isinstance(d, dict):
        extra = f"keys {sorted(d)}; shifts {len(d.get('shifts') or [])}; mocks {len(d.get('mocks') or []) if 'mocks' in d else 'absent'}"
    elif s >= 400:
        extra = raw[:100].replace("\n", " ")
    line(f"GET {path}", s, extra)

s, d, _ = call("/series/all-india-jee")
if isinstance(d, dict):
    line("GET /series/all-india-jee", s, f"dates {d.get('start_date') or d.get('first_date')} to {d.get('last_date') or d.get('end_date')}")

s, d, _ = call("/my/tests?tab=completed&page=1&per_page=100")
items = (d or {}).get("items") or []
kinds = sorted({str(r.get("test_kind")) for r in items})
line("GET /my/tests?tab=completed&per_page=100", s,
     f"rows {len(items)}, pages {(d or {}).get('pages')}, rows with test_kind {sum('test_kind' in r for r in items)}, kinds {kinds}")
s, d2, _ = call("/my/tests?tab=completed&page=1&kind=misfire")
items2 = (d2 or {}).get("items") or []
line("GET /my/tests?tab=completed&kind=misfire", s, f"rows {len(items2)} (same as without kind: {len(items2) == len(items)})")

# One finished paper's analysis and result (reads only): the level and the chapter.
for r in items[:40]:
    aid = r.get("attempt_id") or (r.get("attempt") or {}).get("id") or r.get("latest_result_id") or r.get("id")
    s, a, _ = call(f"/attempts/{aid}/analysis?mode=personal&compare=topper&score_version=original")
    if s != 200 or not isinstance(a, dict):
        continue
    qs = a.get("questions") or []
    diff = a.get("difficulty") or {}
    line(f"analysis of '{r.get('title')}' ({r.get('test_kind')})", s,
         f"questions {len(qs)}, with level {sum(bool(q.get('level')) for q in qs)}, with topic "
         f"{sum(bool(q.get('topic')) for q in qs)}, old keys {sorted({q.get('difficulty') for q in qs}, key=str)}, "
         f"copy.levels {(a.get('copy') or {}).get('levels')}, unlock {'set' if diff.get('unlock') else diff.get('unlock')}")
    break
