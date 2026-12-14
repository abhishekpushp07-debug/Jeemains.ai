"""Phase 34d: clean up old tester accounts (QA only; the app never calls this).

    cd /app/backend && python -m features.accounts.cleanup_tests            # dry run: counts only
    cd /app/backend && python -m features.accounts.cleanup_tests --apply    # delete
    options: --days N (default 1): only accounts created more than N days ago

It touches only accounts marked `is_test: true`, created more than N days ago, and never the fixed TEST accounts
(their phones come from the git-ignored TEST accounts file; without that file it refuses to run). For each, it deletes
the account and the records that belong to it alone: sessions, guest merges, Wit Card marks, Rank details / Dreams,
the College Dream, Stories read state, and its Rapid Fire profile, daily plays, week stats, awards, friends, blocks
and gang reports. Shared records (duels, cups, gangs other students are in) are left as they are.
"""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from pymongo import MongoClient

from features.accounts.test_accounts import accounts as fixed_accounts

# collection → the field holding the account: "id" = the account's ObjectId, "uid" = "a:<id>"
OWN = {
    "sessions": ("account_id", "id"), "guest_merges": ("account_id", "id"), "witcard_marks": ("account_id", "id"),
    "rank_details": ("_id", "uid"), "rank_dreams": ("_id", "uid"), "college_dream": ("_id", "uid"), "story_seen": ("_id", "uid"),
    "rf_profiles": ("uid", "uid"), "rf_daily_plays": ("uid", "uid"), "rf_week_stats": ("uid", "uid"), "rf_awards": ("uid", "uid"),
    "rf_friends": ("uid", "uid"), "rf_friends_ended": ("uid", "uid"), "rf_blocks": ("uid", "uid"), "rf_gang_reports": ("uid", "uid"),
}


def fixed_phones() -> set:
    return {a["phone"] for a in fixed_accounts() if a.get("phone")}


def run(db, days: float, apply: bool, keep: set) -> dict:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    q = {"is_test": True, "created_at": {"$lt": cutoff}, "phone": {"$nin": sorted(keep)}}
    ids = [a["_id"] for a in db.accounts.find(q, {"_id": 1})]
    out = {"accounts": len(ids), "apply": apply, "records": {}}
    for i in range(0, len(ids), 500):
        part = ids[i:i + 500]
        vals = {"id": part, "uid": [f"a:{x}" for x in part]}
        for coll, (field, kind) in OWN.items():
            f = {field: {"$in": vals[kind]}}
            n = db[coll].delete_many(f).deleted_count if apply else db[coll].count_documents(f)
            out["records"][coll] = out["records"].get(coll, 0) + n
        if apply:
            db.accounts.delete_many({"_id": {"$in": part}, "is_test": True})
    out["records"] = {k: v for k, v in out["records"].items() if v}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=1.0)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    load_dotenv("/app/backend/.env")
    try:
        keep = fixed_phones()
    except Exception as e:  # noqa: BLE001
        print(f"refused: the fixed TEST accounts file is needed to protect them ({e})")
        return 2
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    print(run(db, a.days, a.apply, keep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
