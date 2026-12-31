"""Phase 136 (REQ-13611): the main agent's $0 manual review of every new live NEET Match set: round 2's 33 (imported 30 Dec ~08:00)
and every round-3 set (imported from 30 Dec 20:00). No model call. Same rules and decision format as P134b's full review:
    Q <set suffix> | <reason>                  quarantine the set (kept, with the reason)
    D <set suffix> | <tile text> | <reason>    drop that tile; a set left with < 2 tiles is quarantined instead
    K <set suffix>                             reviewed, kept as is
Criteria: tile true for its anchor; false for the chapter's other anchors; self-contained; no giveaway; a specific NCERT anchor;
no non-NCERT trivia. Decisions apply once each (logged in match_neet_p134b_log kind "p136-review"); a chapter is reviewed only after
its writer checkpoint is done.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase136/review.py dump|apply|left
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import SETS, refresh_chapter  # noqa: E402

HERE = Path(__file__).parent
DEC = HERE / "review_decisions.txt"
SINCE = "2026-12-30T04"
PRE = "mf-neetw-wc-"
WORK = Path("/app/memory/product/phase134b/work")


def decisions():
    out = []
    for ln in (DEC.read_text().splitlines() if DEC.exists() else []):
        if not ln.strip() or ln.startswith("#"):
            continue
        kind, rest = ln.split(" ", 1)
        parts = [p.strip() for p in rest.split("|")]
        out.append({"kind": kind, "set_id": PRE + parts[0], "tile": parts[1].replace("\u00ad", "") if kind == "D" else None, "why": parts[-1] if kind != "K" else ""})
    return out


def done(ch: str) -> bool:
    p = WORK / "ch3" / f"{ch}.json"
    return p.exists() and json.loads(p.read_text()).get("stage") == "done"


def scope(d):
    return list(d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "imported_at": {"$gte": SINCE}, "status": "published"}, {"_id": 0}))


def dump(limit: int = 60):
    d, seen = db(), {x["set_id"] for x in decisions()}
    todo = [s for s in scope(d) if s["set_id"] not in seen and (done(s["chapter_id"]) or s["imported_at"] < "2026-12-30T20" or os.environ.get("ALL"))]
    by = {}
    for s in todo:
        by.setdefault(s["chapter_id"], []).append(s)
    n = 0
    for ch, ss in sorted(by.items()):
        if n >= limit:
            break
        others = sorted({x["anchor"]["text"] for x in d[SETS].find({"chapter_id": ch, "status": "published"}, {"anchor": 1})})
        print(f"## {ch}  anchors: {' / '.join(others)}")
        for s in ss:
            n += 1
            print(f"{s['set_id'][len(PRE):]} | {s['anchor']['text']} || " + " ; ".join(f["text"] for f in s["fact_pool"]))
    print(f"-- {n} shown, {len(todo)} waiting")


def apply():
    d, dec = db(), decisions()
    applied = set()  # (set, tile) once each: a later drop on an already-kept set still applies
    for r in d["match_neet_p134b_log"].find({"kind": "p136-review"}, {"decisions": 1}):
        for x in r["decisions"]:
            applied |= {(x["set_id"], t) for t in x["tiles"]} if x["action"] == "drop tiles" else {(x["set_id"], x["action"][:1].upper())}
    dec = [x for x in dec if (x["set_id"], x["tile"] if x["kind"] == "D" else x["kind"]) not in applied]  # a later Q on a kept set applies
    now = datetime.now(timezone.utc).isoformat()
    sets = {s["set_id"]: s for s in d[SETS].find({"set_id": {"$in": [x["set_id"] for x in dec]}}, {"_id": 0})}
    log, quar, drops = [], {}, {}
    for x in dec:
        s = sets.get(x["set_id"])
        if not s or s["status"] != "published":
            log.append({"set_id": x["set_id"], "action": "skip (not live)"})
        elif x["kind"] == "Q":
            quar[x["set_id"]] = x["why"]
        elif x["kind"] == "D":
            drops.setdefault(x["set_id"], []).append(x)
        else:
            log.append({"set_id": x["set_id"], "action": "keep"})
    for sid, ds in drops.items():
        if sid in quar:
            continue
        pool, gone = sets[sid]["fact_pool"], {t["tile"] for t in ds}
        keep = [f for f in pool if f["text"].replace("\u00ad", "") not in gone]
        assert len(pool) - len(keep) == len(gone), (sid, gone)
        if len(keep) < 2:
            quar[sid] = "under 2 good tiles after: " + "; ".join(t["why"] for t in ds)
            continue
        log.append({"set_id": sid, "action": "drop tiles", "tiles": sorted(gone), "why": [t["why"] for t in ds]})
        d[SETS].update_one({"set_id": sid}, {"$set": {"fact_pool": keep, "full_review": {"at": now, "by": "p136", "dropped": sorted(gone)}}})
    for sid, why in quar.items():
        log.append({"set_id": sid, "action": "quarantine", "why": why})
        d[SETS].update_one({"set_id": sid}, {"$set": {"status": "quarantined", "quarantine": {"at": now, "release": "p134b-neet-writer", "why": ["p136 manual review: " + why]}}})
    for ch in {sets[x["set_id"]]["chapter_id"] for x in dec if x["set_id"] in sets}:
        refresh_chapter(d, ch)
    if log:
        d["match_neet_p134b_log"].insert_one({"kind": "p136-review", "at": now, "decisions": log})
        prev = json.loads((HERE / "review_applied.json").read_text()) if (HERE / "review_applied.json").exists() else []
        (HERE / "review_applied.json").write_text(json.dumps(prev + log, indent=1, ensure_ascii=False))
    print(json.dumps({"keep": sum(x["action"] == "keep" for x in log), "quarantine": len(quar), "drop_tiles_sets": sum(x["action"] == "drop tiles" for x in log)}))


def left():
    d, seen = db(), {x["set_id"] for x in decisions()}
    s = scope(d)
    print(json.dumps({"in_scope_live": len(s), "reviewed": sum(x["set_id"] in seen for x in s), "waiting": sum(x["set_id"] not in seen for x in s)}))


if __name__ == "__main__":
    {"dump": lambda: dump(int(sys.argv[2]) if len(sys.argv) > 2 else 60), "apply": apply, "left": left}[sys.argv[1]]()
