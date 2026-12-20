"""Phase 71 Q-7101 / Q-7103 meter: p95 of 100 sequential calls per hot endpoint on the preview URL (first call = cold, excluded),
and the gzip size of the largest chapter's cards payload. $0; writes only to /tmp/witcards."""
import gzip
import json
import os
import statistics
import time
import urllib.request

API = [l.split("=", 1)[1].strip() for l in open("/app/mobile/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0] + "/api"
GUEST = "p71-meter-guest-0001"
H = {"X-Guest-Id": GUEST, "Content-Type": "application/json", "Accept-Encoding": "gzip", "User-Agent": "wc-p71-meter/1.0"}


def call(method, path, body=None):
    if body and body.get("request_id") == "AUTO":
        import uuid
        body = dict(body, request_id=uuid.uuid4().hex)
    req = urllib.request.Request(API + path, method=method, headers=H, data=json.dumps(body).encode() if body is not None else None)
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
    return (time.perf_counter() - t) * 1000, raw, r.headers.get("Content-Encoding")


def p95(path, method="GET", body=None, n=100):
    call(method, path, body)  # cold
    xs = sorted(call(method, path, body)[0] for _ in range(n))
    return {"p50": round(statistics.median(xs)), "p95": round(xs[int(0.95 * n) - 1]), "max": round(xs[-1])}


if __name__ == "__main__":
    from pymongo import MongoClient
    os.makedirs("/tmp/witcards", exist_ok=True)
    import sys; sys.path.insert(0, "/app/backend"); from core.config import DB_NAME, MONGO_URL
    big = MongoClient(MONGO_URL)[DB_NAME]["witcards"].aggregate([
        {"$match": {"hidden": {"$ne": True}}}, {"$group": {"_id": "$chapter_id", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}, {"$limit": 1}]).next()
    out = {"home": p95("/app/home"), "chapter_cards": p95(f"/witcards/chapter/{big['_id']}"),
           "rf_session_start": p95("/rf/sessions", "POST", {"exam": "JEE", "count": 30, "picks": [{"subject": "Physics"}], "request_id": "AUTO"}),
           "rank_compute": p95("/rank/chart?category=GEN")}
    _, raw, enc = call("GET", f"/witcards/chapter/{big['_id']}")
    gz = len(raw) if enc == "gzip" else len(gzip.compress(raw))
    out["payload"] = {"chapter": big["_id"], "cards": big["n"], "gzip_kb": round(gz / 1024, 1), "served_encoding": enc}
    json.dump(out, open("/tmp/witcards/p71_meter.json", "w"), indent=1)
    print(json.dumps(out))
    for c in ("rf_sessions", "rf_awards", "rf_profiles", "rf_week_stats"):  # the meter's own guest leaves nothing behind
        MongoClient(MONGO_URL)[DB_NAME][c].delete_many({"user_id" if c == "rf_sessions" else "uid": "g:" + GUEST})
