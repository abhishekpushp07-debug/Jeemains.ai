"""Root (iteration 98): Biology chapters drafted before the section-splitter fix.
  distribution(ch)  - free: cards per NCERT section vs that section's share of the (corrected) NCERT text -> skew flag.
  ground(ch, apply) - only for flagged chapters, <= $0.03: each card vs its top-3 NCERT facts (facts v2), one cheap yes/no "is this
                      card's main fact stated in NCERT?"; a 'no' is retired as an alias of the nearest live card of the same chapter."""
import json
import math
import re
import sys
from collections import Counter

from .core import Run, db
from .factplan import _toks

OUT = "/app/memory/product/phase62/ground98.json"


def _secs(ch: str):
    from ..importer import chapter_index
    from . import text2 as T
    subs = {s["id"].rsplit("-", 1)[1]: str(s["section"]) for s in chapter_index()[ch]["subtopics"] if s.get("section")}
    secs = T.ncert_sections(Run("ground98-text", 0), ch)
    return subs, {k: v for k, v in secs.items() if k in set(subs.values())}


def distribution(ch: str) -> dict:
    subs, secs = _secs(ch)
    tot = sum(len(v) for v in secs.values()) or 1
    cards = Counter((re.search(r", (\d+\.\d+) ", d.get("ncert") or "") or [None, "?"])[1]
                    for d in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"ncert": 1}))
    n = sum(cards.values()) or 1
    rows = {k: {"text": round(len(secs.get(k, "")) / tot, 3), "cards": cards.get(k, 0), "card_share": round(cards.get(k, 0) / n, 3)}
            for k in sorted(set(secs) | set(cards), key=lambda z: [int(x) if x.isdigit() else 0 for x in z.split(".")])}
    over = [k for k, r in rows.items() if r["cards"] >= 8 and r["card_share"] > 2.5 * max(r["text"], 0.02)]
    under = [k for k, r in rows.items() if r["text"] >= 0.12 and r["card_share"] < r["text"] / 3]
    return {"chapter": ch, "cards": n, "sections": rows, "over": over, "under": under, "skewed": bool(over or under)}


def _vec(docs: dict) -> dict:
    df, n = Counter(w for v in docs.values() for w in set(v)), len(docs)
    out = {}
    for k, v in docs.items():
        x = {w: (1 + math.log(c)) * math.log((n + 1) / (df[w] + 0.5)) for w, c in v.items()}
        nm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        out[k] = {w: a / nm for w, a in x.items()}
    return out


def _cos(a: dict, b: dict) -> float:
    return sum(v * b.get(w, 0.0) for w, v in a.items())


def ground(ch: str, apply: bool) -> dict:
    from . import factplan as FP
    from .approvals import check
    from .text2 import _json
    from .unique_gate import alias_to
    subs, secs = _secs(ch)
    facts = FP.extract(ch, secs, subs)
    check(f"ground-{ch}", "biology-depth", 0.03)
    run = Run(f"ground-{ch}", 0.03, bucket="biology-depth")
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1}))
    docs = {("f", i): Counter(_toks(x["fact"])) for i, x in enumerate(facts)}
    docs.update({("c", c["id"]): Counter(_toks(f"{c['title']} {c['title']} {c.get('gist', '')} {c.get('core', '')}")) for c in cards})
    vec = _vec(docs)
    top = {c["id"]: sorted(range(len(facts)), key=lambda i: -_cos(vec[("c", c["id"])], vec[("f", i)]))[:3] for c in cards}
    verdict = {}
    for j in range(0, len(cards), 15):
        part = cards[j:j + 15]
        txt = "\n".join(f"{q}) CARD: {c['title']}: {c.get('gist', '')} {str(c.get('core', ''))[:300]}\n   NCERT: "
                        + " || ".join(facts[i]["fact"] for i in top[c["id"]]) for q, c in enumerate(part))
        raw = str(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                         "Each CARD is followed by the closest facts of the NCERT chapter. Answer y if the card's MAIN teaching is stated "
                         "in NCERT (one of these facts, or directly implied by them), n if its main teaching is not NCERT content (extra "
                         "detail, outside the book, speculation).\n" + txt + '\nReply {"s": "0:y 1:n ..."}', est=0.004,
                         params={"max_tokens": 2000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
        got = dict(re.findall(r"(\d+):([yn])", raw))
        for q, c in enumerate(part):
            verdict[c["id"]] = got.get(str(q))
    fail = [c for c in cards if verdict.get(c["id"]) == "n"]
    keep = [c for c in cards if verdict.get(c["id"]) != "n"]
    retired = []
    for c in fail:
        near = max(keep, key=lambda k: _cos(vec[("c", c["id"])], vec[("c", k["id"])]), default=None)
        if not near:
            continue
        retired.append({"id": c["id"], "title": c["title"], "alias_of": near["id"], "alias_title": near["title"]})
        if apply:
            W.update_one({"id": c["id"]}, {"$set": {"hidden": True, "alias_of": near["id"],
                                                     "hidden_reason": "iteration-98 grounding: main teaching not in NCERT (pre-splitter-fix draft)"}})
            alias_to(near["id"], c["id"])
    out = {"chapter": ch, "facts": len(facts), "cards": len(cards), "unanswered": sum(1 for v in verdict.values() if v is None),
           "failed": len(fail), "retired": retired, "spent": round(run.spent(), 4)}
    allr = json.load(open(OUT)) if __import__("os").path.exists(OUT) else {}
    allr[ch] = out
    json.dump(allr, open(OUT, "w"), indent=1)
    return out


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("ground98")
    if sys.argv[1] == "dist":
        for ch in sys.argv[2:]:
            d = distribution(ch)
            print(json.dumps({k: d[k] for k in ("chapter", "cards", "over", "under", "skewed")}), flush=True)
    else:
        for ch in sys.argv[2:]:
            r = ground(ch, sys.argv[1] == "apply")
            print(json.dumps({k: (len(v) if k == "retired" else v) for k, v in r.items()}), flush=True)
