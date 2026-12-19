"""Root (iteration 98): PIV's genetics-cross cards onto real Punnett squares ($0). A card qualifies only when its OWN text states the
cross ("Tt × Tt", "RrYy x rryy") and talks about a cross / offspring; any ratio the card states must match the square's ratio, so the
figure never contradicts the card. The old figure is kept in figure_history."""
import re
import sys
from datetime import datetime, timezone

from . import kit
from .core import db
from .fallbacks import store_spec

CROSS = re.compile(r"\b([A-Za-z]{2}(?:[A-Za-z]{2})?)\s*[×xX]\s*([A-Za-z]{2}(?:[A-Za-z]{2})?)\b")
NOT_MENDEL = re.compile(r"incomplete dominance|co-?dominan|multiple allel|linkage|linked|sex-linked|X-linked|lethal|epista|polygen", re.I)
TALK = re.compile(r"cross|offspring|progeny|F1|F2|Punnett|zygote|gamete", re.I)
CROSSED = re.compile(r"\(([A-Za-z]{2}(?:[A-Za-z]{2})?)\)[^.()]{0,60}?crossed with[^.()]{0,60}?\(([A-Za-z]{2}(?:[A-Za-z]{2})?)\)")
F2 = re.compile(r"F[₂2]\b")
RATIO = re.compile(r"\b(\d{1,2}(?:\s*:\s*\d{1,2}){1,3})\b")


def _geno_ok(g: str) -> bool:
    pairs = [g[i:i + 2] for i in range(0, len(g), 2)]
    return all(p[0].lower() == p[1].lower() for p in pairs) and len({p[0].lower() for p in pairs}) == len(pairs)


def _ratios(spec: dict) -> set:
    from .kit_mech2 import _m
    g = kit.Svg()
    kit.draw(g, spec)
    m = _m(g)
    out = set()
    for k in ("phenotypes", "genotypes"):
        v = list((m.get(k) or {}).values())
        if len(v) > 1:
            out.add(":".join(str(x) for x in sorted(v, reverse=True)))
            out.add(":".join(str(x) for x in v))
    return out


def run(ch: str, apply: bool) -> dict:
    W = db()["witcards"]
    done, skipped = [], []
    for c in W.find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.family": {"$nin": ["punnett", "pedigree", "abo", "sexdet"]}},
                    {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1, "figure": 1}):
        txt = " ".join(str(c.get(f) or "") for f in ("title", "gist", "core", "example"))
        ok = lambda a, b: _geno_ok(a) and _geno_ok(b) and len(a) == len(b)  # noqa: E731
        m = next((m for pat in (CROSS, CROSSED) for m in pat.finditer(txt) if ok(m.group(1), m.group(2))), None)
        pq = (m.group(1), m.group(2)) if m else None
        het = next((h for h in re.finditer(r"\b([A-Z])([a-z])\b", txt) if h.group(1).lower() == h.group(2)), None)  # "Tt", not "In"
        if not pq and F2.search(txt) and "1:2:1" in re.sub(r"\s", "", txt) and het and het.group(1).lower() == het.group(2) \
                and re.search(rf"\b{het.group(1)}{het.group(1)}\b", txt):  # an F2 card stating 1:2:1 with TT / Tt: its cross is Tt x Tt
            pq = (het.group(0), het.group(0))
        if not pq or not TALK.search(txt) or NOT_MENDEL.search(f"{c['title']} {c.get('gist', '')}"):  # a plain Punnett square assumes complete dominance
            continue
        spec = {"family": "punnett", "p1": pq[0], "p2": pq[1], "caption": (f"F₂: {pq[0]} × {pq[1]}" if not m else f"{pq[0]} × {pq[1]}")[:60]}
        stated = {re.sub(r"\s", "", r) for r in RATIO.findall(txt)}
        mine = _ratios(spec)
        if stated and not (stated & mine):  # a square never contradicts a ratio the card states
            skipped.append((c["id"], c["title"][:50], f"card ratio {sorted(stated)} vs square {sorted(mine)}"))
            continue
        fig = store_spec(spec, "Drawn by Wit Cards from the card") if apply else {"family": "punnett"}
        if not fig:
            skipped.append((c["id"], c["title"][:50], "does not render"))
            continue
        done.append((c["id"], c["title"][:50], spec["caption"], (c.get("figure") or {}).get("family")))
        if apply:
            W.update_one({"id": c["id"]}, {"$set": {"figure": fig}, "$push": {"figure_history": {
                "at": datetime.now(timezone.utc).isoformat(), "event": "iteration-98: real Punnett square of the card's own cross",
                "old_family": (c.get("figure") or {}).get("family"), "old": c.get("figure")}}})
    return {"chapter": ch, "refigured": len(done), "done": done, "skipped": skipped}


if __name__ == "__main__":
    r = run(sys.argv[1], "--apply" in sys.argv)
    print(r["refigured"], "refigured")
    for x in r["done"]:
        print("  +", x)
    for x in r["skipped"]:
        print("  -", x)
