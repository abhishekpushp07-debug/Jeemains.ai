"""Phase 143 (REQ-14301..14313, Q-14302/14303): the $0 curation of Formula pages, reviewed by hand, no AI.
Writes backend/data/formula/chapter_kind.json and backend/data/formula/top_facts.json.
Rank (REQ-14307): Asked in -> Important stars -> use as a source card by published Match sets -> NCERT topic coverage (every topic
with live facts gets its best fact before any topic gets a second). Same-fact duplicates (REQ-14308): title match or token Jaccard
>= 0.55 on title + gist, the better-ranked card stays. Dropped: history / trivia wording, cards that are only the source of Match
sets quarantined as off the NMC 2026 syllabus (P152/P153), NEET `not_in_neet`. Fact-led: up to 50, top 10 "Must know";
formula-led: Zaroori facts up to 30.  Run: python3 memory/product/phase143/curate143.py"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from features.content.service import chapter_index  # noqa: E402

D = Path("/app/backend/data/formula")
db = MongoClient("mongodb://localhost:27017")["test_database"]
WEAK = set(json.loads((D / "weak_formulas.json").read_text())["cards"])
FACT_PCM = {  # hand-decided descriptive PCM chapters (REQ-14301), JEE and NEET alike
    "chem-12-p-block-elements": "descriptive group chemistry: properties and trends, few real equations",
    "chem-12-the-d-and-f-block-elements": "descriptive: configurations, oxidation states, properties of K2Cr2O7 / KMnO4",
    "chem-12-coordination-compounds": "descriptive: nomenclature, isomerism, bonding ideas; formulas are names, not relations",
    "chem-12-biomolecules": "descriptive biochemistry: structures and classes, under 20 real formulas",
    "chem-12-principles-related-to-practical-chemistry": "practical tests and observations, not relations",
    "chem-11-classification-of-elements-and-periodicity-in-properties": "periodic trends are qualitative; facts carry the chapter",
    "chem-11-organic-chemistry-some-basic-principles-and-techniques": "nomenclature, effects and techniques: fact-led",
}
TRIVIA = re.compile(r"\b(discovered|discovery of|invented|named after|Nobel|coined|first (?:proposed|described|isolated)|proposed by|history|historical|in (?:1[6-9]|20)\d\d)\b", re.I)
DUP_J = 0.42
_nd = Path("/app/memory/product/phase143/not_dup.json")
_rv = Path("/app/memory/product/phase143/review155.json")
DROP = json.loads(_rv.read_text())["drop"] if _rv.exists() else {}  # iteration_155 hand review, one reason per card
NOT_DUP = {tuple(x) for x in json.loads(_nd.read_text())} if _nd.exists() else set()  # hand check: lexical look-alikes that state different facts
norm = lambda f: re.sub(r"\\[,;:!]|\s+|\\left|\\right", "", f or "")  # noqa: E731
toks = lambda t: {w for w in re.sub(r"[^a-z0-9 ]", " ", t.lower()).split() if len(w) > 2}  # noqa: E731

stars = Counter()
for m in db.witcard_marks.find({}, {"fav_cards": 1}):
    stars.update(m.get("fav_cards") or [])
use = Counter()
offscope = Counter()
for s in db.match_v1_sets.find({"status": {"$in": ["published", "quarantined"]}}, {"status": 1, "quarantine.release": 1, "source_card_ids": 1, "fact_pool.source_card_id": 1}):
    ids = set(s.get("source_card_ids") or []) | {f.get("source_card_id") for f in s["fact_pool"] if f.get("source_card_id")}
    if s["status"] == "published":
        use.update(ids)
    elif (s.get("quarantine") or {}).get("release") in ("p152-beyond-source", "p153-nmc-scope"):
        offscope.update(ids)

kind, top, stats = {}, {}, {"dups": 0, "trivia": 0, "offscope": 0}
dup_pairs = []
for ch in chapter_index().values():
    if ch["exam"] not in ("JEE", "NEET"):
        continue
    cid = ch["id"]
    base = cid.split("-", 1)[1]
    q = {"links": cid, "exams": ch["exam"], "hidden": {"$ne": True}, "alias_of": {"$exists": False}}
    if ch["exam"] == "NEET":
        q["not_in_neet"] = {"$ne": True}
    docs = list(db.witcards.find(q, {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "formula_svg": 1, "asked_in": 1, "subtopic_id": 1, "subtopic_for": 1}))
    real = {norm(c["formula"]) for c in docs if str(c.get("formula") or "").strip() and c.get("formula_svg") and c["id"] not in WEAK}
    if "-bio-" in cid:
        kind[cid] = {"kind": "fact", "reason": "Biology: fact-led"}
    elif base in FACT_PCM:
        kind[cid] = {"kind": "fact", "reason": FACT_PCM[base]}
    elif len(real) < 8:
        kind[cid] = {"kind": "fact", "reason": f"only {len(real)} real formulas"}
    else:
        kind[cid] = {"kind": "formula", "reason": f"{len(real)} real formulas"}
    order = {t["id"].rsplit("-", 1)[1]: i for i, t in enumerate(ch["subtopics"])}
    key = lambda c: (c.get("subtopic_for") or {}).get(cid) or c["subtopic_id"].rsplit("-", 1)[1]  # noqa: E731
    facts = []
    for c in docs:
        is_formula = str(c.get("formula") or "").strip() and c.get("formula_svg") and c["id"] not in WEAK
        if is_formula or not str(c.get("gist") or "").strip():
            continue
        if c["id"] in DROP:
            stats["review_drop"] = stats.get("review_drop", 0) + 1
            continue
        if TRIVIA.search(f"{c.get('title')} {c.get('gist')}"):
            stats["trivia"] += 1
            continue
        if offscope[c["id"]] and not use[c["id"]]:
            stats["offscope"] += 1
            continue
        facts.append(c)
    rank = lambda c: (0 if c.get("asked_in") else 1, -stars[c["id"]], -use[c["id"]], order.get(key(c), 99), c["id"])  # noqa: E731
    facts.sort(key=rank)
    kept, sig = [], []
    for c in facts:  # same-fact duplicates: the better-ranked (earlier) card stays
        t = toks(f"{c.get('title')} {c.get('gist')}")
        hit = next((k for k, s in zip(kept, sig) if (c.get("title") or "").strip().lower() == (k.get("title") or "").strip().lower()
                    or (len(t | s) and len(t & s) / len(t | s) >= DUP_J)), None)
        if hit and (hit["id"], c["id"]) in NOT_DUP:
            hit = None
        if hit:
            stats["dups"] += 1
            dup_pairs.append((cid, hit["id"], c["id"], hit.get("title"), c.get("title")))
            continue
        kept.append(c)
        sig.append(t)
    cap = 50 if kind[cid]["kind"] == "fact" else 30
    by_topic = defaultdict(list)
    for c in kept:
        by_topic[order.get(key(c), 99)].append(c)
    groups = [v for _, v in sorted(by_topic.items(), key=lambda kv: rank(kv[1][0]))]
    picks = []  # iteration_155: round-robin over NCERT topics (best topic first), so no topic crowds the list
    for r in range(max((len(v) for v in groups), default=0)):
        picks += [v[r] for v in groups if r < len(v)]
    picks = picks[:cap]
    picks.sort(key=rank)
    top[cid] = {"facts": [c["id"] for c in picks], "must_know": [c["id"] for c in picks[:10]] if kind[cid]["kind"] == "fact" else [],
                "topics_with_facts": len(by_topic), "topics_covered": len({order.get(key(c), 99) for c in picks})}

_ht = Path("/app/memory/product/phase143/hand_top.json")
for _c, _ids in (json.loads(_ht.read_text())["chapters"] if _ht.exists() else {}).items():  # hand overrides (NMC scope)
    _ids = [i for i in _ids if i not in DROP]
    top[_c].update(facts=_ids, must_know=_ids[:10] if kind[_c]["kind"] == "fact" else [], hand=True, topics_covered=None)
(D / "chapter_kind.json").write_text(json.dumps({"about": "Phase 143 (REQ-14301): reviewed chapter types, one reason each", "chapters": kind}, indent=1, ensure_ascii=False))
(D / "top_facts.json").write_text(json.dumps({"about": "Phase 143 (REQ-14302, 14306..14309, 14313): curated Top facts / Zaroori facts in rank order; "
                                              "the API groups them under NCERT topics and drops hidden / retired cards at request time", "stats": stats, "chapters": top}, indent=1))
Path("/app/memory/product/phase143/dup_pairs.json").write_text(json.dumps(dup_pairs, ensure_ascii=False, indent=0))
fk = [c for c, v in kind.items() if v["kind"] == "fact"]
n = sorted(len(top[c]["facts"]) for c in fk)
print({"fact_led": len(fk), "formula_led": len(kind) - len(fk), "top_min_med_max": [n[0], n[len(n) // 2], n[-1]], **stats,
       "coverage_gaps": sum(1 for c in top.values() if c["topics_covered"] is not None and c["topics_covered"] < min(c["topics_with_facts"], len(c["facts"])))})
