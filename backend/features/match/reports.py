"""Phase 98a (REQ-9818/9819): owner review of reported / paused Match sets. No admin UI in W9.

    python -m features.match.reports list                                   # paused sets (and sets with open reports)
    python -m features.match.reports show <set_id>                          # the set's reports, newest first
    python -m features.match.reports resolve <set_id> keep --by "<who: why>"    # un-pause: the set returns to decks
    python -m features.match.reports resolve <set_id> retire --by "<who: why>"  # retire through the importer path (status retired,
                                                                            # chapter row + pack refreshed, match_import_log row)
Every resolve closes the set's open reports and writes match_report_audit. The source Wit Card is never touched (it stays in Wit Cards).
Fixing a tile instead goes through the grounded regate flow (features.match.regate), then `keep`."""
import argparse
import json
import sys
from datetime import datetime, timezone

from features.match.learning import AUDIT, PAUSED, REPORTS
from features.match.store import IMPORTS, SETS, refresh_chapter, sync_db


def listing(db) -> list:
    open_ = {r["_id"]: r for r in db[REPORTS].aggregate([{"$match": {"resolved": None}}, {"$group": {
        "_id": "$set_id", "reports": {"$sum": 1}, "real": {"$addToSet": {"$cond": ["$test_player", None, "$player_id"]}}, "reasons": {"$addToSet": "$reason"}}}])}
    paused = {p["set_id"]: p for p in db[PAUSED].find({"status": "paused"}, {"_id": 0})}
    out = []
    for sid in sorted(set(open_) | set(paused)):
        r = open_.get(sid, {})
        out.append({"set_id": sid, "paused": sid in paused, "open_reports": r.get("reports", 0), "real_reporters": len([x for x in r.get("real", []) if x]),
                    "reasons": sorted(r.get("reasons", [])), "tile_key": (paused.get(sid) or {}).get("tile_key")})
    return out


def show(db, set_id: str) -> dict:
    x = db[SETS].find_one({"set_id": set_id}, {"_id": 0, "set_id": 1, "chapter_id": 1, "status": 1, "anchor.text": 1, "fact_pool.fact_id": 1, "fact_pool.text": 1})
    reps = list(db[REPORTS].find({"set_id": set_id}, {"_id": 0, "player_id": 0}).sort("at", -1))
    return {"set": x, "paused": db[PAUSED].find_one({"set_id": set_id}, {"_id": 0}), "reports": reps}


def resolve(db, set_id: str, action: str, by: str) -> dict:
    if action not in ("keep", "retire"):
        raise ValueError("action is keep or retire")
    if not by or not by.strip():
        raise ValueError('--by "<who: why>" is required')
    x = db[SETS].find_one({"set_id": set_id}, {"_id": 0, "set_id": 1, "chapter_id": 1, "status": 1})
    if not x:
        raise ValueError(f"no such set {set_id}")
    at = datetime.now(timezone.utc)
    row = {"set_id": set_id, "action": action, "by": by.strip(), "at": at, "status_before": x["status"],
           "open_reports": db[REPORTS].count_documents({"set_id": set_id, "resolved": None})}
    if action == "retire" and x["status"] == "published":
        db[SETS].update_one({"set_id": set_id}, {"$set": {"status": "retired", "retired_by": f"reports:{at.isoformat()}", "retire_reason": f"reports 98a: {by.strip()}"}})
        ch = refresh_chapter(db, x["chapter_id"])
        db[IMPORTS].insert_one({"batch_id": f"retire-{set_id}", "at": at, "owner": "reports", "kind": "retire", "reason": f"reports 98a: {by.strip()}",
                                "retired": [set_id], "chapters": [{k: ch[k] for k in ("chapter_id", "set_count", "content_ceiling", "content_hash")}], "status": "ok"})
        row["content_hash"] = ch["content_hash"]
    db[PAUSED].update_one({"set_id": set_id}, {"$set": {"status": "kept" if action == "keep" else "retired", "resolved_by": by.strip(), "resolved_at": at},
                                               "$setOnInsert": {"chapter_id": x["chapter_id"]}}, upsert=True)
    db[REPORTS].update_many({"set_id": set_id, "resolved": None}, {"$set": {"resolved": {"action": action, "by": by.strip(), "at": at}}})
    db[AUDIT].insert_one(dict(row))
    row.pop("_id", None)
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m features.match.reports")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("show")
    s.add_argument("set_id")
    r = sub.add_parser("resolve")
    r.add_argument("set_id")
    r.add_argument("action", choices=["keep", "retire"])
    r.add_argument("--by", required=True, help='"<who: why>"')
    a = ap.parse_args(argv)
    db = sync_db()
    out = listing(db) if a.cmd == "list" else show(db, a.set_id) if a.cmd == "show" else resolve(db, a.set_id, a.action, a.by)
    print(json.dumps(out, default=str, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
