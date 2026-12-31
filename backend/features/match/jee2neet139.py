"""Phase 139 (owner idea, REQ-13915 reuse): published JEE Match sets -> NEET copies for the same NCERT chapter.

$0 filters first: the chapter maps (jee-<s>-<cls>-<slug> -> neet-<s>-<cls>-<slug>) and is in the NMC NEET 2026 map; the
P134 guards (24/28 limits, generic anchors) and the tile guard; a verbatim source_quote from a verified Wit Card of that
same NCERT chapter (the JEE card is recorded as the source); no JEE-only depth; the chapter-wide two-fit check against the
NEET chapter's live/pending sets and the other candidates. Survivors then get the v2 tile check (tilecheck139.gate, booked
to the caller's bucket) and go in as PENDING NEET copies (mf-neet-...) for the hand review. JEE sets are never written.

    NEET_ROUND=r5 python3 -m features.match.jee2neet139 scan <phy|chem>      # $0 counts by chapter and reason
    NEET_ROUND=r5 python3 -m features.match.jee2neet139 run phy [max_per_ch]  # gate + import as pending (spends)
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from features.match import neet134b as W
from features.match.neet134 import anchor_fault

NMC = json.load(open("/app/backend/data/match/nmc2026_neet_map.json"))["chapters"]
STOP = set("the a an of to in on and or is are be by for with as at from its it this that than into per under over when which".split())
DEPTH = re.compile(r"∫|∂|∮|\bJEE\b|Advanced|d²|lim\b|\bln\b|√\(.{12,}\)")  # JEE-only depth: calculus/olympiad-style tiles


def _words(t: str) -> set:
    return {w for w in re.findall(r"[a-zα-ω0-9₀-₉²³⁻]+", (t or "").lower()) if len(w) > 3 and w not in STOP}


def fits(tile: str, anchor: str) -> bool:
    """lexical two-fit: the tile names the other anchor (whole text, or >= 2 of its key words)"""
    a, t = _words(anchor), _words(tile)
    return bool(a) and (anchor.lower() in tile.lower() or len(a & t) >= min(2, len(a)))


NUM = re.compile(r"\d+(\.\d+)?\s*(kJ|J|K|mol|atm|bar|pm|nm|Å|g|kg|L|mL|M|V|eV|s)\b")  # numeric-heavy (chemistry rule)


def _norm(t: str) -> str:
    return re.sub(r"\W+", " ", (t or "").lower()).strip()


def neet_of(jee_ch: str) -> str:
    return "neet-" + jee_ch[4:]


def scan(sub: str) -> dict:
    d = W.db()
    W.PHYS_RELAX = True
    cards_ok = {c["id"]: c for c in d["witcards"].find({"hidden": {"$ne": True}}, {"id": 1, "chapter_id": 1})}
    res, plan = {}, {}
    other_anchors = {}
    if sub == "chem":  # anchors of every OTHER NEET chemistry chapter, for the one-chapter-only rule
        allc = {}
        for x in d[W.SETS].find({"chapter_id": {"$regex": "^neet-chem-"}, "status": {"$in": ["published", "pending"]}}, {"chapter_id": 1, "anchor.text": 1}):
            allc.setdefault(x["chapter_id"], []).append(x["anchor"]["text"])
        other_anchors = {c: [a for k, v in allc.items() if k != c for a in v] for c in allc}
    for ch in sorted(d[W.CHAPTERS].distinct("chapter_id", {"chapter_id": {"$regex": f"^jee-{sub}-"}})):
        nch = neet_of(ch)
        if not d[W.CHAPTERS].find_one({"chapter_id": nch}) or nch not in NMC:
            continue
        why = Counter()
        have = list(d[W.SETS].find({"chapter_id": nch, "status": {"$in": ["published", "pending"]}}, {"anchor.text": 1, "fact_pool.text": 1}))
        anchors = {x["anchor"]["text"].lower() for x in have}
        keep = []
        for s in d[W.SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}):
            a = s["anchor"]["text"]
            if a.lower() in anchors:
                why["duplicate anchor"] += 1; continue
            if anchor_fault(a, ""):
                why["guard: anchor"] += 1; continue
            src = [i for i in s.get("source_card_ids") or [] if i in cards_ok and cards_ok[i]["chapter_id"] == ch]
            if not src:
                why["no verified same-chapter source card"] += 1; continue
            tiles = [f for f in s["fact_pool"] if f.get("source_quote") and not W._tf(f["text"], s["subject"]) and not DEPTH.search(f["text"])]
            if DEPTH.search(a) or len(tiles) < 2:
                why["guard/depth: < 2 good tiles"] += 1; continue
            tiles = [f for f in tiles if not any(fits(f["text"], x["anchor"]["text"]) for x in have)]
            if len(tiles) < 2:
                why["two-fit with a NEET live set"] += 1; continue
            if sub == "chem":  # root (chemistry reuse): no repeats, one chapter only, no numeric-heavy sets
                seen = {_norm(f["text"]) for x in have for f in x.get("fact_pool", [])}
                tiles = [f for f in tiles if _norm(f["text"]) not in seen]
                if len(tiles) < 2:
                    why["repeat: tile already in a NEET set"] += 1; continue
                if any(fits(a, x["anchor"]["text"]) or fits(x["anchor"]["text"], a) for x in have):
                    why["repeat: same fact as a NEET anchor"] += 1; continue
                if sum(bool(NUM.search(f["text"])) for f in tiles) >= 2 or NUM.search(a):
                    why["numeric-heavy"] += 1; continue
                if any(fits(a, o) for o in other_anchors.get(nch, ())):
                    why["fits two chapters"] += 1; continue
            keep.append({**s, "fact_pool": tiles, "_src": src})
        # two-fit among the candidates themselves: the later (higher level) set loses the shared tiles
        keep.sort(key=lambda s: (s["level"], s["set_id"]))
        out = []
        for s in keep:
            used = {_norm(f["text"]) for o in out for f in o["fact_pool"]}
            t = [f for f in s["fact_pool"] if not any(fits(f["text"], o["anchor"]["text"]) for o in out) and _norm(f["text"]) not in used]
            if len(t) < 2 or any(fits(f["text"], s["anchor"]["text"]) for o in out for f in o["fact_pool"]):
                why["two-fit with another candidate"] += 1; continue
            out.append({**s, "fact_pool": t})
        res[nch] = {"jee_published": d[W.SETS].count_documents({"chapter_id": ch, "status": "published"}), "neet_live": len(have),
                    "survive_0usd": len(out), "dropped": dict(why)}
        plan[nch] = out
    return {"chapters": res, "_plan": plan}


def run(sub: str, max_per_ch: int = 14, only_under: int = 12) -> dict:
    from features.match import neet139r4 as R
    from features.match import tilecheck139 as T
    R.setup()
    sc = scan(sub)
    d, now, rel = W.db(), datetime.now(timezone.utc).isoformat(), json.loads((R.HERE / "release.json").read_text()) if (R.HERE / "release.json").exists() else {}
    rel.setdefault("release", W.REL); rel.setdefault("pending", []); rel.setdefault("published", []); rel.setdefault("quarantined", [])
    out = {}
    for nch, cands in sc["_plan"].items():
        live = sc["chapters"][nch]["neet_live"]
        if live >= only_under or not cands:
            continue
        cands = [c for c in cands if c["set_id"] not in rel.setdefault("gated", [])][:max_per_ch]  # never pay twice for one set
        u0 = W.spent()
        copies = []
        for s in cands:
            nid = "mf-neet-" + s["set_id"][3:] if s["set_id"].startswith("mf-") else "mf-neet-" + s["set_id"]
            if d[W.SETS].find_one({"set_id": nid}):
                continue
            c = {k: v for k, v in s.items() if k not in ("_src", "imported_at", "batch_id", "status", "exams", "reviewed", "pending")}
            c.update({"set_id": nid, "chapter_id": nch, "exams": ["NEET"], "owner": "mf",
                      "fact_pool": [{**f, "fact_id": f"{nid}.f{i + 1}"} for i, f in enumerate(s["fact_pool"])],
                      "provenance": {"from_jee_set": s["set_id"], "from_jee_chapter": s["chapter_id"], "source_cards": s["_src"]}})
            copies.append(c)
        good, bad = T.gate(copies, nch) if copies else ([], [])
        rel["gated"] += [c["provenance"]["from_jee_set"] for c in copies]
        rel.setdefault("gate_dropped", {}).update({c["set_id"]: c.get("_check_why", "tile check") for c in bad})
        for c in good:
            d[W.SETS].insert_one({**c, "status": "pending", "pending": {"at": now, "release": W.REL, "via": "jee2neet139"}, "imported_at": now})
            rel["pending"].append(c["set_id"])
        out[nch] = {"candidates": len(copies), "gate_ok": len(good), "gate_drop": len(bad), "usd": round(W.spent() - u0, 4)}
    (R.HERE / "release.json").write_text(json.dumps(rel, indent=1))
    return {"chapters": out, "spent_bucket": W.spent()}



def rescue_unsure(sub: str) -> dict:
    """sets whose anchor came back U (unsure) from the Haiku tile check get one Sonnet second opinion; the good ones go
    in as pending flagged `unsure_rescued` (hand review covers every one of them)"""
    from features.match import neet139r4 as R
    from features.match import tilecheck139 as T
    R.setup()
    d, now = W.db(), datetime.now(timezone.utc).isoformat()
    rel = json.loads((R.HERE / "release.json").read_text())
    unsure = {k for k, v in rel.get("gate_dropped", {}).items() if "anchor U" in str(v)}
    sc, out = scan(sub), {}
    for nch, cands in sc["_plan"].items():
        copies = []
        for s in cands:
            nid = "mf-neet-" + s["set_id"][3:]
            if nid in unsure and not d[W.SETS].find_one({"set_id": nid}):
                c = {k: v for k, v in s.items() if k not in ("_src", "imported_at", "batch_id", "status", "exams", "reviewed", "pending")}
                c.update({"set_id": nid, "chapter_id": nch, "exams": ["NEET"], "owner": "mf",
                          "fact_pool": [{**f, "fact_id": f"{nid}.f{i + 1}"} for i, f in enumerate(s["fact_pool"])],
                          "provenance": {"from_jee_set": s["set_id"], "from_jee_chapter": s["chapter_id"], "source_cards": s["_src"]}})
                copies.append(c)
        if not copies:
            continue
        good, bad = T.gate(copies, nch, model=W.SONNET)
        for c in good:
            d[W.SETS].insert_one({**c, "status": "pending", "unsure_rescued": True, "pending": {"at": now, "release": W.REL, "via": "jee2neet139 sonnet second opinion"}, "imported_at": now})
            rel["pending"].append(c["set_id"])
        out[nch] = {"unsure": len(copies), "rescued": len(good)}
    (R.HERE / "release.json").write_text(json.dumps(rel, indent=1))
    return {"chapters": out, "spent_bucket": W.spent()}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "scan":
        r = scan(a[1]); print(json.dumps(r["chapters"], indent=1))
    elif a[0] == "rescue":
        print(json.dumps(rescue_unsure(a[1]), indent=1))
    elif a[0] == "run":
        print(json.dumps(run(a[1], int(a[2]) if len(a) > 2 else 14, int(a[3]) if len(a) > 3 else 12), indent=1))


def conflicts151(db, rounds=("r5", "chemreuse"), dry: bool = False) -> dict:
    """$0, upsert-only: conflict pairs for the P139 r5 / Chemistry-reuse NEET sets so close neighbours are never dealt into one round.
    jee_carry: the JEE pair, when both JEE sets were copied into the same NEET chapter; synonym: w10.synonyms anchors;
    named: a tile of one carries the other's whole anchor; same_tile: the same tile (lint.fkey) in two sets of a chapter.
    Only pairs that touch a new set are written; existing pairs are never deactivated."""
    from collections import defaultdict
    from pathlib import Path
    from datetime import datetime, timezone
    from pymongo import UpdateOne
    from features.match import w10, lint
    from features.match.conflicts import CONFLICTS, pair_id
    new = set()
    for r in rounds:
        rel = json.loads((Path("/app/memory/product/phase139/work") / r / "release.json").read_text())
        new |= set(rel.get("pending", [])) | set(rel.get("published", []))
    live = {x["set_id"]: x for x in db[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": {"$in": ["published", "pending"]}},
                                                   {"_id": 0, "set_id": 1, "chapter_id": 1, "anchor": 1, "fact_pool": 1, "provenance": 1})}
    by_ch = defaultdict(list)
    for x in live.values():
        by_ch[x["chapter_id"]].append(x)
    pairs: dict = {}

    def add(a, b, why, src):
        if a == b or a not in live or b not in live or live[a]["chapter_id"] != live[b]["chapter_id"] or not ({a, b} & new):
            return
        p = pairs.setdefault(tuple(sorted((a, b))), {"reasons": set(), "sources": set()})
        p["reasons"].add(why)
        p["sources"].add(src)
    copy_of = defaultdict(list)  # (neet chapter, jee set) -> neet copies
    for x in live.values():
        j = (x.get("provenance") or {}).get("from_jee_set")
        if j:
            copy_of[j].append(x["set_id"])
    for p in db[CONFLICTS].find({"active": True, "a": {"$in": list(copy_of)}, "b": {"$in": list(copy_of)}}, {"_id": 0, "a": 1, "b": 1}):
        for a in copy_of[p["a"]]:
            for b in copy_of[p["b"]]:
                add(a, b, "JEE conflict pair carried over", "p151:jee_carry")
    for ch, xs in by_ch.items():
        dups, subs = w10.synonyms(xs)
        for a, b in dups + subs:
            add(a, b, "synonym anchors", "p151:synonym")
        keys = {x["set_id"]: w10.compact(x["anchor"]["text"]) for x in xs}
        tiles = defaultdict(set)
        for x in xs:
            for f in x["fact_pool"]:
                tiles[lint.fkey(f["text"])].add(x["set_id"])
                t = w10.compact(f["text"])
                for y in xs:
                    if y["set_id"] != x["set_id"] and len(keys[y["set_id"]]) >= 4 and keys[y["set_id"]] in t:
                        add(x["set_id"], y["set_id"], f"a tile names the other anchor: {f['text'][:50]}", "p151:named")
        for k, ids in tiles.items():
            ids = sorted(ids)
            for i, a in enumerate(ids):
                for b in ids[i + 1:]:
                    add(a, b, "the same tile in two sets", "p151:same_tile")
    from collections import Counter
    out = {"pairs": len(pairs), "by_source": dict(Counter(s for p in pairs.values() for s in p["sources"])),
           "sets_in_a_pair": len({z for k in pairs for z in k})}
    if not dry and pairs:
        now = datetime.now(timezone.utc)
        db[CONFLICTS].bulk_write([UpdateOne({"pair_id": pair_id(a, b)}, {"$set": {"pair_id": pair_id(a, b), "chapter_id": live[a]["chapter_id"], "a": a, "b": b,
                                                                                   "active": True}, "$addToSet": {"reasons": {"$each": sorted(p["reasons"])},
                                                                                   "sources": {"$each": sorted(p["sources"])}}, "$setOnInsert": {"at": now}},
                                            upsert=True) for (a, b), p in sorted(pairs.items())], ordered=False)
    return out
