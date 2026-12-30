"""Phase 135 (REQ-13505/13506): explain("executionStats") on the filters behind the measured journeys, as perf135 student A.
    cd /app/backend && python3 /app/memory/product/phase135/explain135.py   -> runs/explain.json + a table on stdout"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from pymongo import MongoClient  # noqa: E402

from features.rapid.router import chapters_for  # noqa: E402

D = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
A = D.accounts.find_one({"phone": "6000000391", "perf135": True})
UID = f"a:{A['_id']}"
DAY = datetime.now(timezone.utc).date().isoformat()
some_ids = [c["id"] for c in D.content_cards.find({"wc.served": True}, {"id": 1}).limit(30)]
Q = [  # (journey, endpoint, collection, filter, sort, limit, projection)
    ("J3", "POST /rf/sessions: pool()", "content_cards", {"wc.served": True, "wc.links": {"$in": list(chapters_for("JEE"))}}, None, 0, {"_id": 0, "id": 1, "prompt": 1, "wc.links": 1, "wc.exam": 1, "verified": 1}),
    ("J3", "POST /rf/sessions: seen_cards()", "rf_sessions", {"user_id": UID, "exam": "JEE"}, [("created_at", -1)], 40, {"_id": 0, "card_ids": 1}),
    ("J3", "POST /rf/sessions: request_id", "rf_sessions", {"user_id": UID, "request_id": "perf135-probe"}, None, 1, None),
    ("J3", "POST /rf/sessions: cards_of()", "content_cards", {"id": {"$in": some_ids}}, None, 0, {"_id": 0}),
    ("Battles", "GET /rf/history", "rf_sessions", {"user_id": UID, "exam": "JEE", "status": "completed"}, [("completed_at", -1)], 50, None),
    ("Battles", "GET /rf/duels (players.uid)", "rf_duels", {"players.uid": UID, "status": "finished"}, [("finished_ts", -1)], 50, None),
    ("Quiz", "GET /rf/daily: board count", "rf_daily_plays", {"exam": "JEE", "day": DAY, "test": False, "status": "done"}, None, 0, None),
    ("Quiz", "GET /rf/daily: board top 100", "rf_daily_plays", {"exam": "JEE", "day": DAY, "test": False, "status": "done"}, [("correct", -1), ("ms", 1), ("finished_ts", 1)], 100, None),
    ("Quiz", "GET /rf/daily: earlier days' cards", "rf_daily", {"exam": "JEE", "day": {"$lt": DAY}, "qa": {"$ne": True}}, None, 0, {"card_ids": 1}),
    ("J1", "GET /me: session token", "sessions", {"token_hash": "x"}, None, 1, None),
    ("J7", "POST /match/v1/sessions: chapter sets", "match_v1_sets", {"chapter_id": "jee-phy-11-units-and-measurement", "status": "published"}, None, 0, None),
    ("J6", "GET /colleges/{id}", "colleges", {"id": "iit-bombay"}, None, 1, None),
    ("J8", "GET /stories/ring", "story_rings", {"exam": "JEE"}, None, 0, None),
]
rows = []
for j, ep, col, flt, sort, lim, proj in Q:
    cur = D[col].find(flt, proj)
    if sort:
        cur = cur.sort(sort)
    if lim:
        cur = cur.limit(lim)
    ex = cur.explain()
    st = ex["executionStats"]
    plan = json.dumps(ex["queryPlanner"]["winningPlan"])
    stage = "COLLSCAN" if "COLLSCAN" in plan else ("IXSCAN" if "IXSCAN" in plan else "other")
    idx = sorted(set(__import__("re").findall(r'"indexName": "([^"]+)"', plan)))
    rows.append({"journey": j, "endpoint": ep, "collection": col, "docs_in_collection": D[col].estimated_document_count(), "stage": stage, "index": idx,
                 "nReturned": st["nReturned"], "docsExamined": st["totalDocsExamined"], "keysExamined": st["totalKeysExamined"], "ms": st["executionTimeMillis"],
                 "sort_in_memory": "SORT" in plan and '"stage": "SORT"' in plan})
json.dump(rows, open("/app/memory/product/phase135/runs/explain.json", "w"), indent=1)
for r in rows:
    print(f"{r['journey']:8} {r['endpoint'][:44]:44} {r['stage']:8} {','.join(r['index'])[:46]:46} ret {r['nReturned']:6} docs {r['docsExamined']:6} keys {r['keysExamined']:6} {r['ms']:4}ms sort_mem={r['sort_in_memory']}")
