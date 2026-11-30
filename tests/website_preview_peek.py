# Read-only: what the website PREVIEW answers on every door of the Work List, straight from the website (the app's own
# server is not joined to it). One sign-in with an account the owner gave for the website preview (phone and PIN from
# the environment, never written here), then GETs only, then sign-out. Nothing is started, answered, saved or made.
#   WEB=https://<website preview> JL_TEST_PHONE=... JL_TEST_PIN=... python3 /app/tests/website_preview_peek.py
import json
import os

import httpx  # the same client (and so the same signature at the website's edge) as the app's server

WEB = os.environ["WEB"].rstrip("/") + "/api"
client = httpx.Client(timeout=60, headers={"Accept": "application/json"})


def call(path, body=None, method=None):
    r = client.request(method or ("GET" if body is None else "POST"), WEB + path, json=body)
    raw, status = r.content, r.status_code
    try:
        doc = json.loads(raw)
    except ValueError:
        doc = None
    data = doc.get("data", doc) if isinstance(doc, dict) and "data" in doc else doc
    return status, data, doc


def keys(d, n=30):
    return sorted(d.keys())[:n] if isinstance(d, dict) else type(d).__name__


def line(name, status, extra=""):
    print(f"- {name}: {status}{(' · ' + extra) if extra else ''}")


s, d, _ = call("/auth/phone", {"phone": os.environ["JL_TEST_PHONE"], "pin": os.environ["JL_TEST_PIN"]})
line("sign-in", s)
s, d, _ = call("/auth/me")
me = (d or {}).get("user", d) if isinstance(d, dict) else {}
line("1.5 auth/me", s, f"display_name key {'display_name' in (me or {})}")

s, d, _ = call("/profile/rank-details")
line("1.3 GET profile/rank-details", s, json.dumps({k: (type(v).__name__ if k == 'rank_details' else v) for k, v in (d or {}).items()} if isinstance(d, dict) else str(d)[:80]))

s, d, _ = call("/choice/bank?exam=jee-main")
line("3.x choice/bank", s, json.dumps({k: d.get(k) for k in ("pick", "random", "misfire", "shuffle", "shuffle_more", "shuffle_exact", "max_questions")} if isinstance(d, dict) else str(d)[:80]))

rows = []
for subject in ("Physics", "Chemistry", "Mathematics"):
    s, d, _ = call(f"/exam-navigation/jee-main/catalogue?kind=chapters&subject={subject}&q=&page=1&per_page=100")
    items = (d or {}).get("items") or []
    rows += [dict(r, _subject=subject) for r in items]
    line(f"2.x catalogue {subject}", s, f"rows {len(items)}, pages {(d or {}).get('pages')}")
with_class = [r for r in rows if r.get("class_level") is not None]
print(f"  class_level on {len(with_class)}/{len(rows)} rows; values {sorted({str(r.get('class_level')) for r in rows})}")
mins = {}
for r in rows:
    mins.setdefault(r["_subject"], set()).add((r.get("rules") or {}).get("minutes"))
print(f"  rules.minutes by subject: { {k: sorted(v, key=str)[:6] for k, v in mins.items()} }")
print(f"  a row's keys: {keys(rows[0]) if rows else '-'}")
odd = [(r["_subject"], (r.get("title") or r.get("name") or "")[:40], r.get("class_level")) for r in rows]
print("  class list:", json.dumps(odd, ensure_ascii=False)[:2600])

s, d, _ = call("/high-chance/bank?exam=jee-main")
line("5.1 high-chance/bank", s, json.dumps(d)[:300] if isinstance(d, dict) else str(d)[:80])
s, d, _ = call("/high-chance/subjects/Physics/questions?page=1")
line("5.2 high-chance Physics questions", s, f"keys {keys(d)} items {len((d or {}).get('items') or []) if isinstance(d, dict) else '-'}")

s, d, _ = call("/matched")
line("7.1 matched", s, f"keys {keys(d)} shifts {len((d or {}).get('shifts') or [])} mocks {len((d or {}).get('mocks') or [])} card {(d or {}).get('card') if isinstance(d, dict) else '-'}")

s, d, _ = call("/shift-papers")
line("8.1 shift-papers", s, f"keys {keys(d)} papers {len((d or {}).get('papers') or []) if isinstance(d, dict) else '-'} tile {json.dumps((d or {}).get('tile'))[:120] if isinstance(d, dict) else '-'}")

s, d, _ = call("/series/all-india-jee/leaderboard")
line("9.1 series leaderboard", s, f"keys {keys(d)}")
if isinstance(d, dict):
    rws = d.get("rows") or d.get("items") or d.get("leaderboard") or []
    print(f"  rows {len(rws)}; a row's keys {keys(rws[0]) if rws else '-'}; days_counted {d.get('days_counted')} maximum {d.get('maximum')}; me {keys(d.get('me')) if d.get('me') else d.get('me')}")
s, d, _ = call("/series/all-india-jee/my-days")
line("9.3 my-days", s, f"keys {keys(d)}")

s, d, _ = call("/my/tests?per_page=100")
items = (d or {}).get("items") or [] if isinstance(d, dict) else []
line("10.2 my/tests per_page=100", s, f"rows {len(items)} per_page {(d or {}).get('per_page') if isinstance(d, dict) else '-'}; a row's keys {keys(items[0]) if items else '-'}")
kinds = sorted({r.get("test_kind") for r in items}, key=str)
print(f"  test_kind values {kinds}; version/score_version on rows {[(r.get('version'), r.get('score_version')) for r in items[:3]]}")
s, d, _ = call("/my/tests?kind=chapter&per_page=100")
line("10.1 my/tests kind=chapter", s, f"rows {len((d or {}).get('items') or []) if isinstance(d, dict) else '-'}")

s, d, _ = call("/my/misfire?kind=")
line("Part5 my/misfire", s, f"keys {keys(d)} kinds {json.dumps((d or {}).get('kinds'))[:200] if isinstance(d, dict) else '-'}")

done = [r for r in items if r.get("status") in ("submitted", "completed", "finished") or r.get("result_id") or r.get("latest_result_id")]
print(f"  finished rows: {len(done)}")
for r in done[:2]:
    aid = r.get("attempt_id") or r.get("latest_attempt_id") or r.get("id")
    s, a, _ = call(f"/attempts/{aid}/analysis")
    qs = (a or {}).get("questions") or [] if isinstance(a, dict) else []
    line(f"6.1/6.2 analysis of a {r.get('test_kind')} attempt", s, f"questions {len(qs)}, with level {sum(1 for q in qs if q.get('level'))}, with topic {sum(1 for q in qs if q.get('topic'))}, difficulty_source {(a or {}).get('difficulty_source') if isinstance(a, dict) else '-'}, copy.levels {json.dumps(((a or {}).get('copy') or {}).get('levels'))[:160] if isinstance(a, dict) else '-'}")
    sid = r.get("set_id") or r.get("paper_id")
    if sid:
        s, t, _ = call(f"/question-tags/{sid}")
        line("6.3 question-tags of that paper", s, f"keys {keys(t)}")

s, _, _ = call("/auth/logout", {})
line("sign-out", s)
