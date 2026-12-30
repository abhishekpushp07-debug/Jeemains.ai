"""root 30 Dec: quarantine all of P134's live NEET sets (kept, reason "p134 shorthand, superseded by p134b") so NEET Match is only
P134b-quality content. Run once; prints before/after playable chapters (>= 9 live sets) per subject. No model call, nothing deleted.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase134b/supersede_p134.py [--apply]
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import CHAPTERS, SETS, refresh_chapter  # noqa: E402

WHY = "p134 shorthand, superseded by p134b"
REL134 = Path("/app/memory/product/phase134/work/release.json")
OUT = Path(__file__).with_name("supersede_p134.json")


def playable(d) -> dict:
    live = Counter(x["chapter_id"] for x in d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"chapter_id": 1}))
    subj = {c["chapter_id"]: c.get("subject") for c in d[CHAPTERS].find({"chapter_id": {"$regex": "^neet-"}}, {"chapter_id": 1, "subject": 1})}
    by = Counter(subj.get(c) or "?" for c, n in live.items() if n >= 9)
    return {"live_sets": sum(live.values()), "playable": sum(by.values()), "by_subject": dict(sorted(by.items())),
            "chapters_with_sets": len(live)}


def main():
    d = db()
    apply = "--apply" in sys.argv
    q = {"chapter_id": {"$regex": "^neet-"}, "set_id": {"$regex": "^mf-neet-"}, "status": "published"}
    ids = sorted(x["set_id"] for x in d[SETS].find(q, {"set_id": 1}))
    before = playable(d)
    if apply:
        if d["match_neet_p134b_log"].find_one({"kind": "supersede-p134"}):
            raise SystemExit("already applied (match_neet_p134b_log kind supersede-p134)")
        now = datetime.now(timezone.utc).isoformat()
        d[SETS].update_many({"set_id": {"$in": ids}}, {"$set": {"status": "quarantined", "quarantine": {"at": now, "release": "p134-neet-match", "why": [WHY]}}})
        for ch in {x["chapter_id"] for x in d[SETS].find({"set_id": {"$in": ids}}, {"chapter_id": 1})}:
            refresh_chapter(d, ch)
        rel = json.loads(REL134.read_text())  # P134's release record follows its sets (revert/reapply stay truthful)
        rel["quarantined"] = sorted(set(rel["quarantined"]) | set(ids))
        rel["published"] = sorted(set(rel["published"]) - set(ids))
        rel["superseded"] = {"at": now, "by": "p134b-neet-writer", "why": WHY, "set_ids": ids}
        REL134.write_text(json.dumps(rel, indent=1))
        d["match_neet_p134b_log"].insert_one({"kind": "supersede-p134", "at": now, "set_ids": ids, "why": WHY})
    after = playable(d)
    out = {"applied": apply, "sets": len(ids), "before": before, "after": after}
    if apply:
        OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
