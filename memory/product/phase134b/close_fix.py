"""P134b close fix (testing iteration_134): board hard limits + chapter-wide duplicates, on every live NEET set. No model call.

root's approved game-board limits for the P134b writer: anchor <= 24 visible chars, tile <= 28 visible chars (U+00AD soft
hyphens do not count). Only P134b's own sets (mf-neetw-) are changed; P134's sets come first, so a duplicate keeps them.
Chapter-wide: the same tile on two sets of one chapter, or a tile that contains another set's anchor (a giveaway), is
dropped from the later set. A set left with under 2 facts, or with a too-long anchor, is quarantined. The sampled weak
items (iteration_134 #4) are dropped by id. Nothing is deleted: every dropped fact is logged in match_neet_p134b_log
(kind "close-fix") and in close_fix.json, and sets keep their record.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase134b/close_fix.py [--apply]
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import SETS, refresh_chapter  # noqa: E402

SHY = "\u00ad"
OUT = Path(__file__).with_name("close_fix.json")
APPLY = "--apply" in sys.argv
# iteration_134 #4: tiles that say nothing about the concept or misread their quote (exact visible text)
WEAK = {"Mass balance is violated", "Intelligence: senses danger", "Problem gives its value"}
WEAK_SETS = {"mf-neetw-wc-phy12-es-v3-226", "mf-neetw-wc-bio12-hhad-v3-057"}  # vague anchor / vague tiles (iteration_134 #4)


def vis(t: str) -> str:
    return t.replace(SHY, "")


def key(t: str) -> str:
    return re.sub(r"\W+", "", vis(t).casefold())


def main() -> dict:
    d = db()
    if APPLY and d["match_neet_p134b_log"].find_one({"kind": "close-fix"}) and "--again" not in sys.argv:
        raise SystemExit("close fix already applied (match_neet_p134b_log kind close-fix); pass --again to run it once more")
    now = datetime.now(timezone.utc).isoformat()
    live = list(d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))
    by_ch: dict = {}
    for s in sorted(live, key=lambda s: s["set_id"]):
        by_ch.setdefault(s["chapter_id"], []).append(s)
    drops, quarantine = [], []
    for ch, sets in by_ch.items():
        anchors = {s["set_id"]: key(s["anchor"]["text"]) for s in sets}
        seen: dict = {}
        for s in sets:
            mine = s["set_id"].startswith("mf-neetw-")  # P134b's own sets; P134's passed its own (pixel-width) board check
            why_set = "anchor over 24 chars" if mine and len(vis(s["anchor"]["text"])) > 24 else ""
            keep = []
            for f in s["fact_pool"]:
                k, why = key(f["text"]), ""
                if not mine:
                    pass
                elif len(vis(f["text"])) > 28:
                    why = "tile over 28 chars"
                elif vis(f["text"]) in WEAK:
                    why = "weak tile (iteration_134 review)"
                elif k in seen and seen[k] != s["set_id"]:
                    why = f"same tile as {seen[k]}"
                else:
                    other = next((sid for sid, a in anchors.items() if sid != s["set_id"] and len(a) >= 6 and a in k), None)
                    if other:
                        why = f"gives away the anchor of {other}"
                if why:
                    drops.append({"set_id": s["set_id"], "chapter_id": ch, "fact_id": f["fact_id"], "text": f["text"], "why": why})
                else:
                    keep.append(f)
                    seen.setdefault(k, s["set_id"])
            if not mine:
                keep = s["fact_pool"]
            if not why_set and s["set_id"] in WEAK_SETS:
                why_set = "weak set (iteration_134 review)"
            if not why_set and len(keep) < 2:
                why_set = "under 2 facts after the close fix"
            if why_set:
                quarantine.append({"set_id": s["set_id"], "chapter_id": ch, "why": why_set})
            elif len(keep) != len(s["fact_pool"]) and APPLY:
                d[SETS].update_one({"set_id": s["set_id"]}, {"$set": {"fact_pool": keep, "close_fix": {"at": now, "dropped": len(s["fact_pool"]) - len(keep)}}})
    if APPLY:
        for q in quarantine:
            d[SETS].update_one({"set_id": q["set_id"]}, {"$set": {"status": "quarantined", "quarantine": {"at": now, "release": "p134b-neet-writer", "why": [f"close fix: {q['why']}"]}}})
        d["match_neet_p134b_log"].insert_one({"kind": "close-fix", "at": now, "dropped": drops, "quarantined": quarantine})
        for ch in {x["chapter_id"] for x in drops + quarantine}:
            refresh_chapter(d, ch)
    out = {"applied": APPLY, "at": now, "live_before": len(live), "facts_dropped": len(drops), "sets_quarantined": len(quarantine),
           "dropped": drops, "quarantined": quarantine}
    if APPLY:
        OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("applied", "live_before", "facts_dropped", "sets_quarantined")}))
    for x in r["dropped"][:40]:
        print("DROP", x["set_id"], "|", x["text"], "|", x["why"])
    for x in r["quarantined"]:
        print("QUAR", x["set_id"], "|", x["why"])
