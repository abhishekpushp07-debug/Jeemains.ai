"""Read-only audit of live NEET Match pool (phase 136). Prints JSON summary."""
import json, random, re, collections, unicodedata
from pymongo import MongoClient

db = MongoClient()["test_database"]
Q = {"set_id": {"$regex": "^mf-neet"}, "status": "published"}
sets = list(db.match_v1_sets.find(Q, {"_id": 0}))
INVIS = re.compile("[\u200b-\u200f\u2060-\u2064\ufeff\u202a-\u202e]")
VIS = lambda t: t.replace("\u00ad", "")


def cards_for(ch):
    out = {}
    for col in ("witcards", "content_cards"):
        for c in db[col].find({"$or": [{"chapter_id": ch}, {"links": ch}]}, {"_id": 0}):
            out.setdefault(c.get("id"), c)
    return out


def card_text(c):
    parts = []
    def walk(v):
        if isinstance(v, str): parts.append(v)
        elif isinstance(v, dict): [walk(x) for x in v.values()]
        elif isinstance(v, list): [walk(x) for x in v]
    walk({k: v for k, v in c.items() if k not in ("diagram",)})
    return " \n ".join(parts)


def run():
    cache, misses, over, invis = {}, [], [], []
    by_ch = collections.Counter(s["chapter_id"] for s in sets)
    for s in sets:
        ch = s["chapter_id"]
        if ch not in cache: cache[ch] = cards_for(ch)
        a = s["anchor"]["text"]
        if len(VIS(a)) > 24: over.append(("anchor", s["set_id"], a))
        if INVIS.search(a): invis.append((s["set_id"], a))
        for f in s["fact_pool"]:
            t = f["text"]
            if len(VIS(t)) > 28: over.append(("tile", s["set_id"], t))
            if INVIS.search(t) or INVIS.search(f.get("source_quote", "")): invis.append((s["set_id"], t))
            c = cache[ch].get(f.get("source_card_id"))
            ok = bool(c) and not c.get("hidden") and (c.get("verified", True) is not False) \
                and f["source_quote"] in card_text(c)
            if not ok:
                misses.append((s["set_id"], f["fact_id"], bool(c), c.get("hidden") if c else None))
    subj = collections.defaultdict(lambda: [0, 0])
    for ch, n in by_ch.items():
        sb = next(s["subject"] for s in sets if s["chapter_id"] == ch)
        subj[sb][1] += n
        if n >= 9: subj[sb][0] += 1
    tiles = sum(len(s["fact_pool"]) for s in sets)
    return dict(live=len(sets), tiles=tiles, misses=len(misses), miss_sample=misses[:10],
                over=over[:10], n_over=len(over), invis=invis[:5], subj=dict(subj),
                playable=sum(1 for n in by_ch.values() if n >= 9), chapters=len(by_ch))


def sample(n=40, seed=136):
    rnd = random.Random(seed)
    new = [s for s in sets if s["imported_at"] >= "2026-12-30T04:00"]
    old = [s for s in sets if s["imported_at"] < "2026-12-30T04:00"]
    pick = []
    for sb in ("Botany", "Zoology", "Chemistry", "Physics"):
        pool = [s for s in new if s["subject"] == sb]
        pick += rnd.sample(pool, min(8, len(pool)))
    rest = [s for s in new if s not in pick]
    pick += rnd.sample(rest, 34 - len(pick))
    pick += rnd.sample(old, n - len(pick))
    return pick


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["sample"]:
        for s in sample():
            sib = [x["anchor"]["text"] for x in sets if x["chapter_id"] == s["chapter_id"] and x["set_id"] != s["set_id"]]
            print(f"## {s['set_id']} [{s['subject']}] {s['imported_at'][:13]} | {s['chapter_id']}")
            print(f"  ANCHOR: {s['anchor']['text']}")
            for f in s["fact_pool"]: print(f"   - {f['text']}")
            print(f"  siblings: {'; '.join(sib)}")
    else:
        print(json.dumps(run(), indent=1, default=str))
