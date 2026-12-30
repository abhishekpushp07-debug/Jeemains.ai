"""root 30 Dec (iteration_140 failed 3/40): the main agent's full manual review of all 275 live P134b sets (no model call).
Decisions are in review_decisions.txt, one per line:
    Q <set suffix> | <reason>            quarantine the set (kept, with the reason)
    D <set suffix> | <tile text> | <reason>   drop that tile; a set left with < 2 tiles is quarantined instead
Criteria: tile true for its anchor; false for the chapter's other anchors; self-contained; no giveaway; a specific NCERT anchor;
no non-NCERT trivia. Run once; every decision is logged (match_neet_p134b_log kind "full-review" + full_review.json).
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase134b/full_review.py [--apply]
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import SETS, refresh_chapter  # noqa: E402

HERE = Path(__file__).parent
WHY = "full review (iteration_140): "


def parse():
    out = []
    for ln in (HERE / "review_decisions.txt").read_text().splitlines():
        if not ln.strip():
            continue
        kind, rest = ln.split(" ", 1)
        parts = [p.strip() for p in rest.split("|")]
        sid = "mf-neetw-wc-" + parts[0]
        out.append({"kind": kind, "set_id": sid, "tile": parts[1] if kind == "D" else None, "why": parts[-1]})
    return out


def main():
    d = db()
    apply = "--apply" in sys.argv
    if apply and d["match_neet_p134b_log"].find_one({"kind": "full-review"}):
        raise SystemExit("already applied (match_neet_p134b_log kind full-review)")
    dec = parse()
    now = datetime.now(timezone.utc).isoformat()
    sets = {s["set_id"]: s for s in d[SETS].find({"set_id": {"$in": [x["set_id"] for x in dec]}}, {"_id": 0})}
    missing = [x["set_id"] for x in dec if x["set_id"] not in sets or sets[x["set_id"]]["status"] != "published"]
    assert not missing, missing
    drops: dict = {}
    for x in dec:
        if x["kind"] == "D":
            drops.setdefault(x["set_id"], []).append(x)
    quar = {x["set_id"]: x["why"] for x in dec if x["kind"] == "Q"}
    log = []
    for sid, ds in drops.items():
        pool = sets[sid]["fact_pool"]
        gone = {t["tile"] for t in ds}
        keep = [f for f in pool if f["text"].replace("\u00ad", "") not in gone]
        assert len(pool) - len(keep) == len(gone), (sid, gone)
        if len(keep) < 2:
            quar[sid] = "under 2 good tiles after: " + "; ".join(t["why"] for t in ds)
            continue
        log.append({"set_id": sid, "action": "drop tiles", "tiles": sorted(gone), "why": [t["why"] for t in ds]})
        if apply:
            d[SETS].update_one({"set_id": sid}, {"$set": {"fact_pool": keep, "full_review": {"at": now, "dropped": sorted(gone)}}})
    for sid, why in quar.items():
        log.append({"set_id": sid, "action": "quarantine", "why": why})
        if apply:
            d[SETS].update_one({"set_id": sid}, {"$set": {"status": "quarantined", "quarantine": {"at": now, "release": "p134b-neet-writer", "why": [WHY + why]}}})
    if apply:
        for ch in {sets[x["set_id"]]["chapter_id"] for x in dec}:
            refresh_chapter(d, ch)
        d["match_neet_p134b_log"].insert_one({"kind": "full-review", "at": now, "decisions": log, "reviewed": 275})
        (HERE / "full_review.json").write_text(json.dumps({"at": now, "reviewed": 275, "decisions": log}, indent=1, ensure_ascii=False))
    print(json.dumps({"applied": apply, "quarantine": len(quar), "drop_tiles_sets": len([x for x in log if x["action"] == "drop tiles"])}))


if __name__ == "__main__":
    main()
