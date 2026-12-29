"""P124 root follow-ups (a) + (d), one revertible release `p124-followups` (revert: python -m content_build.quality revert p124-followups):
 (a) c3bf200d (an AP question filed under BITSAT LR · Verbal Reasoning): no BITSAT Maths chapter is served -> quarantined (kept).
 (d) NEET chapter pages: cards linked from the JEE chapter whose JEE subtopic is missing from the NEET list get a per-chapter
     subtopic (`subtopic_for: {neet chapter: key}`) when one clearly fits; the API uses it for that chapter only (JEE unchanged).
     Thermodynamics JEE s10 "Zeroth Law" -> NEET s01 "Thermal equilibrium" (9); System of particles JEE s11 "Linear Momentum of a
     System of Particles" -> NEET s02 "Motion of centre of mass" (10). Motion in a straight line JEE s05 "Position, Displacement and
     Average Velocity" (9) has no clear NEET subtopic (NEET: instantaneous velocity / acceleration / kinematic equations): left as is."""
import json
import sys
from datetime import datetime, timezone

from content_build.quality import LOGS, db, export, release_notes

MAP = [("neet-phy-11-thermodynamics", "jee-phy-11-thermodynamics-s10", "s01"),
       ("neet-phy-11-system-of-particles-and-rotational-motion", "jee-phy-11-system-of-particles-and-rotational-motion-s11", "s02")]
LEFT = ("neet-phy-11-motion-in-a-straight-line", "jee-phy-11-motion-in-a-straight-line-s05")
QUARANTINE = {"c3bf200d-c1ca-4f4b-a2cd-d20819fa7378": "wrong chapter: an arithmetic-progression (Maths) question under BITSAT LR Verbal Reasoning; no BITSAT Maths chapter is served"}


def apply(release: str) -> dict:
    d = db()
    at = datetime.now(timezone.utc).isoformat()
    log = {"release": release, "at": at, "fixes": [], "quarantine": [], "held": [], "left": []}
    for ch, sub, key in MAP:
        for c in d["witcards"].find({"links": ch, "hidden": {"$ne": True}, "subtopic_id": sub}, {"_id": 0, "id": 1, "subtopic_for": 1}):
            before = c.get("subtopic_for")
            after = {**(before or {}), ch: key}
            d["witcards"].update_one({"id": c["id"]}, {"$set": {"subtopic_for": after}})
            log["fixes"].append({"col": "witcards", "id": c["id"], "field": "subtopic_for", "before": before, "after": after, "rule": f"{sub} -> {ch} {key}"})
    log["left"] = [c["id"] for c in d["witcards"].find({"links": LEFT[0], "hidden": {"$ne": True}, "subtopic_id": LEFT[1]}, {"_id": 0, "id": 1})]
    for i, why in QUARANTINE.items():
        c = d["content_cards"].find_one({"id": i, "wc.served": True}, {"_id": 0, "wc": 1})
        if not c:
            continue
        d["content_cards"].update_one({"id": i}, {"$set": {"wc.served": False, "wc.removed": {"at": at, "reason": f"{release} quarantine: {why}"}, "wc.synced.at": at},
                                                  "$push": {"wc.history": {"at": at, "event": f"{release} quarantine", "why": [why]}}})
        log["quarantine"].append({"col": "content_cards", "id": i, "why": [why], "before": {"wc": {"served": True, "removed": c["wc"].get("removed")}}, "chapters": c["wc"]["links"]})
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{release}.json").write_text(json.dumps(log, ensure_ascii=False, default=str))
    diff = export(release)
    release_notes(release, log, diff)
    return {"subtopic_fixes": len(log["fixes"]), "left": len(log["left"]), "quarantined": len(log["quarantine"]),
            "diff": {n: {k: len(v) for k, v in x.items()} for n, x in diff.items()}}


if __name__ == "__main__":
    print(json.dumps(apply(sys.argv[2] if len(sys.argv) > 2 else "p124-followups")))
