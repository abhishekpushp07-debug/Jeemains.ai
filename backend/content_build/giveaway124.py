"""P124 root fix 2 ($0 code check): live RF questions whose STEM already contains the key's text verbatim (and no other option's),
so the question answers itself. They cannot be fixed without a quoted source, so they are quarantined (wc.served False, reason,
never deleted), keeping every chapter at >= RF_MIN live. Formula give-aways are fixed in code (rapid.router.gives_away: the formula
waits until the answer), not here.

    python -m content_build.giveaway124 scan
    python -m content_build.giveaway124 apply p124-giveaway      revert: python -m content_build.quality revert p124-giveaway"""
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone

from content_build.quality import LOGS, RF_MIN, db, export, release_notes


def _words(s) -> str:
    return " " + " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", str(s or "")).casefold())) + " "


def stem_gives_key(c: dict) -> bool:
    """the key's whole words, in order, inside the stem (word boundaries: 'Vitamin D' is not in 'vitamin deficiency'), and no other option's"""
    o, a = c.get("options") or [], c.get("answer")
    if not isinstance(a, int) or not 0 <= a < len(o):
        return False
    if re.search(r"[<>=≥≤→⇌]", str(o[a])):  # an order or a relation built from the stem's own items is the question, not a give-away
        return False
    key, p = _words(o[a]), _words(c.get("prompt"))
    if not re.search(r"[^\W\d_]{4,}", key):  # needs a real word (formula keys like CO₂(g) are the stem's own species)
        return False
    return len(key.strip()) >= 5 and key in p and not any(len(_words(x).strip()) >= 2 and _words(x) in p for i, x in enumerate(o) if i != a)


def scan(d) -> list:
    return [c for c in d["content_cards"].find({"wc.served": True}, {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "wc": 1}) if stem_gives_key(c)]

def cascade_copies(d, master: str, event: str, why: list, at: str) -> list:
    """iteration_151: a stored copy of the same question (wc.duplicate_of = master) was unserved only because the master
    is served. Once the master is quarantined, the copy has the same fault: it gets the same removal reason, and it no
    longer points at an unserved master (no orphan duplicates)."""
    out = []
    for x in d["content_cards"].find({"wc.duplicate_of": master, "wc.served": False}, {"_id": 0, "id": 1, "wc.removed": 1}):
        d["content_cards"].update_one({"id": x["id"]}, {"$set": {"wc.duplicate_of": None, "wc.removed": {"at": at, "reason": f"{event}: " + "; ".join(why) + f" (same question as {master}; copy, iteration_151)"},
                                                                 "wc.synced.at": at},
                                                        "$push": {"wc.history": {"at": at, "event": f"{event} (copy of {master})", "why": why}}})
        out.append({"col": "content_cards", "id": x["id"], "why": why, "before": {"wc": {"served": False, "duplicate_of": master, "removed": x["wc"].get("removed")}},
                    "copy_of": master, "chapters": []})  # never served: no chapter loses a live card
    return out



def apply(release: str) -> dict:
    d = db()
    rv = json.load(open("/app/memory/product/phase124/work/giveaway_review.json"))  # the code flags; a reviewer confirms each one
    ok = {x["id"] for x in rv["quarantine"]}
    hits = [c for c in scan(d) if c["id"] in ok]
    live = Counter(l for x in d["content_cards"].find({"wc.served": True}, {"_id": 0, "wc.links": 1}) for l in x["wc"]["links"])
    at = datetime.now(timezone.utc).isoformat()
    log = {"release": release, "at": at, "fixes": [], "quarantine": [], "held": []}
    for c in hits:
        chs = c["wc"]["links"]
        why = [f"stem gives the key: the stem already contains '{c['options'][c['answer']]}'"]
        if any(live[ch] - 1 < RF_MIN for ch in chs):
            log["held"].append({"col": "content_cards", "id": c["id"], "why": why, "chapters": chs})
            continue
        d["content_cards"].update_one({"id": c["id"]}, {"$set": {"wc.served": False, "wc.removed": {"at": at, "reason": f"{release} quarantine: " + why[0]}, "wc.synced.at": at},
                                                         "$push": {"wc.history": {"at": at, "event": f"{release} quarantine", "why": why}}})
        for ch in chs:
            live[ch] -= 1
        log["quarantine"].append({"col": "content_cards", "id": c["id"], "why": why, "before": {"wc": {"served": True, "removed": c["wc"].get("removed")}}, "chapters": chs})
        log["quarantine"] += cascade_copies(d, c["id"], f"{release} quarantine", why, at)

    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{release}.json").write_text(json.dumps(log, ensure_ascii=False, default=str))
    diff = export(release)
    notes = release_notes(release, log, diff)
    return {"quarantined": len(log["quarantine"]), "held": len(log["held"]), "notes": str(notes), "diff": {n: {k: len(v) for k, v in x.items()} for n, x in diff.items()}}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "scan":
        h = scan(db())
        print(len(h), Counter(c["wc"]["exam"] for c in h))
        for c in h[:15]:
            print(c["id"][:8], "|", c["prompt"][:80], "|", c["options"][c["answer"]][:40])
    elif a[0] == "apply":
        print(json.dumps(apply(a[1])))
