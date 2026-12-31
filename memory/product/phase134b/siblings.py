"""root 30 Dec: $0 lexical/stem overlap of the anchors (+ tiles) of one NEET chapter -> sibling candidates for review.
Prints candidates; the reviewed list is siblings_reviewed.txt (one 'a-suffix b-suffix | reason' per line), loaded into
match_conflicts (sources ["p134b:sibling"]) by `--load`, so no deck builder deals both on one board.
"""
import itertools
import json
import re
import sys

sys.path.insert(0, "/app/backend")
from content_build.quality import db  # noqa: E402
from features.match.store import SETS  # noqa: E402

STOP = set("the and for with from into only that this have has are its than more less gives give used uses use value values type form forms "
           "needs need does not one two three all each per same at by of in on to a an is be as or no new law rule series".split())


def stems(t: str) -> set:
    out = set()
    for w in re.findall(r"[A-Za-z][A-Za-z\-]+", t.replace("\u00ad", "").lower()):
        if len(w) < 4 or w in STOP:
            continue
        for suf in ("ations", "ation", "ions", "ion", "ing", "ies", "es", "ic", "al", "ed", "s"):
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                w = w[: -len(suf)]
                break
        out.add(w)
    return out


def candidates(d):
    by = {}
    for s in d[SETS].find({"set_id": {"$regex": "^mf-neetw-"}, "status": "published"}, {"_id": 0, "set_id": 1, "chapter_id": 1, "anchor.text": 1, "fact_pool.text": 1}):
        by.setdefault(s["chapter_id"], []).append(s)
    out = []
    for ch, sets in sorted(by.items()):
        for a, b in itertools.combinations(sorted(sets, key=lambda s: s["set_id"]), 2):
            aa, ab = stems(a["anchor"]["text"]), stems(b["anchor"]["text"])
            ta = set().union(*[stems(f["text"]) for f in a["fact_pool"]])
            tb = set().union(*[stems(f["text"]) for f in b["fact_pool"]])
            why = []
            if aa & ab:
                why.append("anchors share " + ",".join(sorted(aa & ab)))
            if ta & ab:
                why.append("A tiles name B anchor term " + ",".join(sorted(ta & ab)))
            if tb & aa:
                why.append("B tiles name A anchor term " + ",".join(sorted(tb & aa)))
            if len(ta & tb) >= 2:
                why.append("tiles share " + ",".join(sorted(ta & tb)))
            if why:
                out.append((ch, a, b, why))
    return out


def load(d):
    """siblings_reviewed.txt -> active match_conflicts pairs (sources ["p134b:sibling"]); w10's rebuild keeps them."""
    from datetime import datetime, timezone
    from pathlib import Path
    from pymongo import UpdateOne
    from features.match.conflicts import CONFLICTS, pair_id
    rows = []
    for ln in (Path(__file__).parent / "siblings_reviewed.txt").read_text().splitlines():
        if ln.strip() and not ln.startswith("#"):
            ids, why = ln.split("|", 1)
            a, b = sorted("mf-neetw-wc-" + x for x in ids.split())
            rows.append((a, b, why.strip()))
    live = {s["set_id"]: s["chapter_id"] for s in d[SETS].find({"set_id": {"$in": [x for r in rows for x in r[:2]]}, "status": "published"}, {"set_id": 1, "chapter_id": 1})}
    bad = [r for r in rows if r[0] not in live or r[1] not in live or live[r[0]] != live[r[1]]]
    assert not [r for r in bad if r[0] in live and r[1] in live], bad  # cross-chapter pairs are a mistake
    rows = [r for r in rows if r not in bad]  # Phase 136: a pair whose set was quarantined since stays as it is
    now = datetime.now(timezone.utc)
    ops = [UpdateOne({"pair_id": pair_id(a, b)}, {"$set": {"pair_id": pair_id(a, b), "chapter_id": live[a], "a": a, "b": b, "reasons": [f"sibling anchors: {why}"],
                                                         "sources": ["p134b:sibling"], "active": True}, "$setOnInsert": {"at": now}}, upsert=True) for a, b, why in rows]
    d[CONFLICTS].bulk_write(ops, ordered=False)
    return len(rows)


if __name__ == "__main__" and "--load" in sys.argv:
    print("loaded", load(db()))
elif __name__ == "__main__":
    for ch, a, b, why in candidates(db()):
        f = lambda s: s["set_id"].replace("mf-neetw-wc-", "") + " " + s["anchor"]["text"]  # noqa: E731
        print(f"{f(a)}  <>  {f(b)}  :: {'; '.join(why)}")

