"""Root (iteration 96): $0 spell-check of all card text against a Biology / Chemistry / Physics / Maths term list.

The term list is every word of the chapters' NCERT text (cached by numgate) plus every word used by 3+ live cards. A card word
of 6+ letters outside the list that is ONE edit from a single listed word seen 3+ times is a typo and is replaced.
Run: python3 -m features.witcards.engine.spellgate [--fix]"""
import glob
import json
import re
import sys
from collections import Counter, defaultdict

from .core import db

# Checked by hand (iteration 96): correct scientific names the generic word list lacks; never "corrected".
KEEP = set("""siemen virial poynting nyholm ethenol unactivated methoxide dihaloalkane haloalkene dihalide nitroethane trichloroethane
diethoxyethane phthalamide ethanamide diammine hydroxido thiocyanato chlorin tectum oxocation radiata osmoreceptor tumefaciens
biomolecular lobular rcoona""".split())
FIELDS = ("title", "gist", "core", "example", "trap", "insight", "shortcut", "formula")
WORD = re.compile(r"\b[a-z]{6,}\b")


def _edits1(w: str) -> set:
    a = "abcdefghijklmnopqrstuvwxyz"
    sp = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    return ({l + r[1:] for l, r in sp if r} | {l + r[1] + r[0] + r[2:] for l, r in sp if len(r) > 1}
            | {l + c + r[1:] for l, r in sp if r for c in a} | {l + c + r for l, r in sp for c in a})


def vocab() -> Counter:
    v = Counter()
    for fp in glob.glob("/app/backend/.runlogs/ncert_secs/*.json"):
        for t in json.load(open(fp)).values():
            v.update(re.findall(r"[a-z]+", str(t).lower()))
    return v


def scan(fix: bool = False) -> dict:
    W = db()["witcards"]
    v = vocab()
    cardw = Counter()
    docs = list(W.find({"hidden": {"$ne": True}}, {"_id": 1, "id": 1, "chapter_id": 1, **{f: 1 for f in FIELDS}}))
    for d in docs:
        cardw.update(set(WORD.findall(" ".join(str(d.get(f) or "") for f in FIELDS).lower())))
    from spellchecker import SpellChecker
    en = SpellChecker()
    known = {w for w, n in v.items() if n >= 1} | {w for w, n in cardw.items() if n >= 3} | set(en.word_frequency.keys())
    for w in list(cardw):  # plural / -ed / -ing / British-American forms of listed words are words too
        if w not in known and (w.rstrip("s") in known or w[:-1] in known or w[:-2] in known or w[:-3] in known
                               or w.replace("ise", "ize") in known or w.replace("ize", "ise") in known):
            known.add(w)
    strong = {w for w in v if v[w] >= 2}  # a correction must be a term the NCERT text itself uses
    hits, per = [], defaultdict(int)
    for d in docs:
        upd = {}
        for f in FIELDS:
            t = d.get(f)
            if not isinstance(t, str):
                continue
            new = t
            for w in set(WORD.findall(t.lower())):
                if w in known or w in KEEP or re.search(r"\b[A-Z]" + w[1:] + r"\b", t) and w[1:] in known:
                    continue  # a listed term, a checked science name, or a symbol with its subscript run in (Fparallel, Vsurface)
                c = [x for x in _edits1(w) if x in strong]
                if len(c) == 1:
                    hits.append((d["id"], f, w, c[0]))
                    per[d["chapter_id"].split("-")[1]] += 1
                    new = re.sub(r"\b" + w + r"\b", c[0], new)
                    new = re.sub(r"\b" + w.capitalize() + r"\b", c[0].capitalize(), new)
            if new != t:
                upd[f] = new
        if fix and upd:
            W.update_one({"_id": d["_id"]}, {"$set": upd})
    return {"per_subject": dict(per), "hits": hits}


if __name__ == "__main__":
    r = scan("--fix" in sys.argv)
    print("SPELL", r["per_subject"], len(r["hits"]))
    for h in r["hits"][:60]:
        print(h)
