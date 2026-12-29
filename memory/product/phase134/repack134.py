"""P134 follow-up (root): integrity118's JEE line "74/75 chapter hash vs live sets".

Root cause: P110's health fix renamed one malformed fact id in set mf-wc-chem11-coeapip-v3-156 (".f3-w10" -> ".f3w10", the
schema id pattern), on the set doc only, without rebuilding the chapter's pack. So the chapter kept a stale content_hash: its live
pack still carried the old malformed id, and the set doc and the pack disagreed on that one id. Text, pairs, levels and set ids are
identical, so students see the same thing. Fix: rebuild the chapter row + pack from its live sets (refresh_chapter; packs are
insert-only, so old sessions still replay against the old pack). Recorded in repack134.json for integrity118.
Run: cd /app/backend && python /app/memory/product/phase134/repack134.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import CHAPTERS, PACKS, SETS, content_hash, refresh_chapter  # noqa: E402

CH = "jee-chem-11-classification-of-elements-and-periodicity-in-properties"
OUT = Path(__file__).with_name("repack134.json")


def strip_ids(sets: list) -> str:
    return json.dumps([{**x, "fact_pool": [{k: v for k, v in f.items() if k != "fact_id"} for f in x["fact_pool"]]}
                       for x in sorted(sets, key=lambda s: s["set_id"])], sort_keys=True, default=str)


if __name__ == "__main__":
    d = db()
    before = d[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    old_pack = d[PACKS].find_one({"content_hash": before["content_hash"]}, {"_id": 0})["sets"]
    live = list(d[SETS].find({"chapter_id": CH, "status": "published"}, {"_id": 0}))
    assert content_hash(live) != before["content_hash"], "already consistent"
    assert strip_ids(old_pack) == strip_ids(live), "the drift is more than fact ids - stop and inspect"
    row = refresh_chapter(d, CH)
    assert content_hash(list(d[SETS].find({"chapter_id": CH, "status": "published"}, {"_id": 0}))) == row["content_hash"]
    assert (row["set_count"], row["content_ceiling"], row["question_sets"]) == (before["set_count"], before["content_ceiling"], before["question_sets"])
    rec = {"chapter_id": CH, "old_hash": before["content_hash"], "new_hash": row["content_hash"], "at": str(row["updated_at"]),
           "why": "P110 renamed fact id .f3-w10 -> .f3w10 in mf-wc-chem11-coeapip-v3-156 without a re-pack; same text/pairs/levels"}
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec))
