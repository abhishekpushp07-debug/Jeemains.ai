"""Owner CLI (REQ-10207): python -m features.telemetry summary [hours=24]
Lists the top client errors (by screen and message) and the slow routes (count, p50 / max ms, 5xx count)."""
import os
import sys
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from pymongo import MongoClient


def main(argv):
    if len(argv) < 2:
        argv = [argv[0], "summary"]  # the report is the default
    if argv[1] != "summary":
        print(__doc__)
        return 2
    hours = float(argv[2]) if len(argv) > 2 else 24.0
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    print(f"Client errors, last {hours:g} h")
    rows = list(db["client_errors"].aggregate([
        {"$match": {"at": {"$gte": since}}},
        {"$group": {"_id": {"screen": "$screen", "message": {"$substrCP": ["$message", 0, 90]}}, "n": {"$sum": 1},
                    "last": {"$max": "$at"}, "devices": {"$addToSet": "$device"}}},
        {"$sort": {"n": -1}}, {"$limit": 15}]))
    for r in rows or []:
        print(f"  {r['n']:>4}  {r['_id']['screen'] or '?':<28} {r['_id']['message']}  [{', '.join(d for d in r['devices'] if d)[:40]}]")
    if not rows:
        print("  none")
    print(f"Slow routes (> 1 s) and 5xx, last {hours:g} h")
    rows = list(db["app_slow_log"].aggregate([
        {"$match": {"at": {"$gte": since}}},
        {"$group": {"_id": {"m": "$method", "r": "$route"}, "n": {"$sum": 1}, "max": {"$max": "$ms"}, "ms": {"$push": "$ms"},
                    "e5": {"$sum": {"$cond": [{"$gte": ["$status", 500]}, 1, 0]}}}},
        {"$sort": {"n": -1}}, {"$limit": 15}]))
    for r in rows or []:
        ms = sorted(r["ms"])
        print(f"  {r['n']:>4}  {r['_id']['m']:<5} {r['_id']['r']:<48} p50 {ms[len(ms) // 2]:>6} ms  max {r['max']:>6} ms  5xx {r['e5']}")
    if not rows:
        print("  none")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
