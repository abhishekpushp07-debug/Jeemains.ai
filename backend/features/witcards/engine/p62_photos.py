"""Root (text-share decision, part 2): Commons photo pass for live cards on text figures. Search Wikimedia Commons
(PD / CC0 / CC BY / CC BY-SA only, licence read from the file page), pre-filter candidates BY CODE (the card's key terms must appear
in the file title), then the per-card vision judge on the top 2 only. Unique per card. $0 AI images; spend from the reserve bucket.
Usage: python -m features.witcards.engine.p62_photos <cap_usd> <chapter> ..."""
import json
import re
import sys

from . import figures as F
from . import gold as G
from .core import FIG_PREFIX, CapReached, Run, db

STOP = set("the a an of and or in on at to for with by from is are as its it this that law laws principle effect relation between "
           "versus vs how why what when using defining definition concept meaning role case cases simple basic general key".split())


PASS2 = True


def terms(card: dict) -> list[str]:
    t = re.sub(r"\(.*?\)|[^A-Za-z' -]", " ", card.get("title") or "")
    return [w for w in t.lower().split() if len(w) >= 4 and w not in STOP][:5]


def run_photos(chs: list[str], cap: float) -> dict:
    W = db()["witcards"]
    run = Run("p62-photos", cap=cap, bucket="reserve")
    run.tag = "p62-photos-vision"
    used = {d["figure"]["key"] for d in W.find({"figure.key": {"$exists": True}}, {"figure.key": 1})}
    seen_pages = {d["figure"].get("source_url") for d in W.find({"figure.source_url": {"$exists": True}}, {"figure.source_url": 1})}
    out = {}
    for ch in chs:
        path = f"/app/memory/product/phase62/{ch}.json"
        o = json.load(open(path))
        specs = o.setdefault("specs", {})
        got = []
        try:
            todo = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.family": {"$in": list(G.TEXT_FAMILIES)}}, {"_id": 0}))
            obj = {}
            for i in range(0, len(todo), 25):  # one cheap text call names the photographable THING per card (or none)
                part = todo[i:i + 25]
                body = "\n".join(f"{j}) {d['title']}: {d.get('gist')}" for j, d in enumerate(part))
                r = G._json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                                   "For each revision card, name ONE real object, apparatus or phenomenon a photo or textbook diagram on "
                                   "Wikimedia Commons could show for exactly this idea (2-4 words, e.g. 'bimetallic strip', 'vacuum flask', "
                                   "'iron filings magnet', 'Kundt tube', 'tuning fork'), or null if no photo fits.\n" + body +
                                   '\nReply {"things": ["...", null, ...]} in order.', est=0.002, params={"max_tokens": 3000}))
                for d, t in zip(part, (r or {}).get("things") or []):
                    if t:
                        obj[d["id"]] = str(t)
            for d in todo:
                if d["id"] not in obj:
                    continue
                ks = [w for w in re.sub(r"[^A-Za-z ]", " ", obj[d["id"]]).lower().split() if len(w) >= 4 and w not in STOP] or terms(d)
                if len(ks) < 1:
                    continue
                cands = F.commons_multi(run, obj.get(d["id"]) or " ".join(ks[:3]), d["title"])
                cands = [c for c in cands if c["page"] not in seen_pages and
                         sum(k[:5] in c["title"].lower() for k in ks) >= 1][:2]  # code pre-filter: the thing itself
                if not cands and PASS2:  # continuous lane (root): a second query from the card's own title terms
                    tk = terms(d)
                    if len(tk) >= 2:
                        cands = [c for c in F.commons_multi(run, " ".join(tk[:3]), d["title"]) if c["page"] not in seen_pages
                                 and sum(k[:5] in c["title"].lower() for k in tk) >= 2][:2]
                for c in cands:
                    ok, why = F.judge(run, f"{d['title']}: {d.get('gist')}", c["small"])
                    if not ok:
                        continue
                    raw = run.fetch(c["big"], binary=True) or run.fetch(c["fallback"], binary=True) or run.fetch(c["small"], binary=True)
                    if not raw:
                        continue
                    k, _ = F.store(ch.split("-", 3)[-1][:12], raw)
                    if k in used:
                        continue
                    fig = {"key": k, "kind": "free", "source": c["source"], "credit": c["author"], "licence": c["licence"],
                           "source_url": c["page"], "family": "photo"}
                    W.update_one({"id": d["id"]}, {"$set": {"figure": fig}})
                    specs[d["id"]] = {"family": "photo", "page": c["page"], "title": c["title"]}
                    used.add(k)
                    seen_pages.add(c["page"])
                    got.append((d["id"], c["title"][:50]))
                    break
        except CapReached:
            pass
        json.dump(o, open(path, "w"), indent=1, ensure_ascii=False, default=str)
        out[ch] = got
        print(ch, len(got), round(run.spent(), 4), flush=True)
    from .p62_family import rehash
    rehash()
    return out


if __name__ == "__main__":
    r = run_photos(sys.argv[2:], float(sys.argv[1]))
    print(json.dumps({k: len(v) for k, v in r.items()}))
