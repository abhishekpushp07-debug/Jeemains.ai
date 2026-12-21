"""Root (20 Dec): NMC Unit 2 families with thin coverage - 9 grounded cards, neet-plus bucket, hard cap $0.40 (approved).
Textbook first (kebo105 / kebo101, current and pre-2023 read the same for these lines); the Lab Manual only where the textbook is silent,
with its reversed ovary line patched (neetplus.CONFLICTS). Malvaceae / Asteraceae: every floral character from NCERT; the family
attribution alone from Wikipedia (cached via the fetch cache, quoted) -> Beyond NCERT. No habit / economic cards.
  python -m features.witcards.engine.fam80 plan | run | label"""
import json
import sys
from datetime import datetime, timezone

from .core import db

CH = "neet-bio-11-morphology-of-flowering-plants"
SUB = f"{CH}-s94"
CAP = 0.40
OUT = "/app/memory/product/phase76/fam80.json"
K105 = "NCERT Biology XI kebo105 (2026-27; same lines in the pinned pre-2023 PDF)"
WIKI_M = ("https://en.wikipedia.org/wiki/Malvaceae", "Cotton (four species of Gossypium), kenaf (Hibiscus cannabinus), cacao (Theobroma cacao), "
          "kola nut (Cola spp.), and okra (Abelmoschus esculentus) are important agricultural crops. ... A number of species, including Hibiscus "
          "syriacus, Hibiscus rosa-sinensis and Alcea rosea are garden plants.")
WIKI_A = ("https://en.wikipedia.org/wiki/Asteraceae", "The family is commonly known as the aster, daisy, composite, or sunflower family. ... "
          "Commercially important plants in Asteraceae include ... Helianthus annuus (sunflower) ... Some examples are ... Tagetes ...")

GROUPS = {  # key -> label, source line, beyond, notes (the ONLY text the writer may use), briefs
    "f1": {"name": "Brassicaceae: mustard (NCERT)", "beyond": False,
           "tag": "NCERT Biology XI, 5.5-5.8, Fig 5.16 (mustard, Family: Brassicaceae)",
           "src": f"{K105}, 5.5-5.8 and Figure 5.16 · NMC NEET UG 2026 Unit 2: Cruciferae",
           "notes": ("Figure 5.16 ... floral diagram and floral formula ... represents the mustard plant (Family: Brassicaceae). "
                     "Rendered formula: ⊕ ⚥ K2+2 C4 A2+4 G(2) with a line under G. Legend: ⊕ for actinomorphic, ⚥ for bisexual, G with a line "
                     "below for superior ovary; fusion is indicated by enclosing the figure within bracket. "
                     "Actinomorphic, e.g., mustard, datura, chilli. The ovary in such flowers is said to be superior, e.g., mustard, china rose "
                     "and brinjal. When more than one carpel is present, they may be free or fused; syncarpous when carpels are fused, as in "
                     "mustard and tomato. In parietal placentation, the ovules develop on the inner wall of the ovary or on peripheral part. "
                     "Ovary is one-chambered but it becomes two-chambered due to the formation of the false septum, e.g., mustard and Argemone."),
           "briefs": ["Mustard (Brassicaceae) floral formula ⊕ ⚥ K2+2 C4 A2+4 G(2), G underlined: actinomorphic, bisexual, sepals 2+2, "
                      "petals 4, stamens 2+4, two fused carpels in a superior ovary",
                      "Mustard (Brassicaceae) gynoecium: syncarpous, superior (hypogynous flower), parietal placentation in a one-chambered "
                      "ovary made two-chambered by a false septum"]},
    "f2": {"name": "Stamen attachment: mustard and Gramineae (NCERT Lab Manual)", "beyond": True,
           "tag": "NCERT Biology Lab Manual (XI), Exercise 11 · NCERT Biology XI 5.5",
           "src": "NCERT Biology Lab Manual (XI), Exercise 11, Androecium · kebo105 5.5 · NMC NEET UG 2026 Unit 2: Cruciferae, Graminae",
           "notes": ("Lab Manual Exercise 11, attachment of filament to anther: (i) Basifixed: Filament attached to the base of anther, e.g., "
                     "Mustard. (iii) Dorsifixed: Filament attached to the back of anther, e.g., Passion flower. (iv) Versatile: Anther lobes "
                     "attached with filament in the middle portion with both ends free, e.g., Gramineae family. "
                     "Textbook kebo105: There may be a variation in the length of filaments within a flower, as in Salvia and mustard. "
                     "Mustard floral formula A2+4: six stamens in two groups."),
           "briefs": ["Mustard (Brassicaceae) stamens: six in two groups (A2+4), filaments of different lengths within the flower, "
                      "basifixed anthers (filament attached to the anther base)",
                      "Gramineae (grass family) anthers are versatile: the filament attaches at the middle of the anther, both ends free"]},
    "f3": {"name": "Wheat: a Poaceae monocot (NCERT)", "beyond": False,
           "tag": "NCERT Biology XI, Table 1.1 and 5.1, 5.7 (wheat, Family: Poaceae)",
           "src": "NCERT Biology XI kebo101 Table 1.1 (Wheat: Triticum aestivum, Poaceae, Poales, Monocotyledonae) and kebo105 5.1, 5.7 · "
                  "NMC NEET UG 2026 Unit 2: Graminae",
           "notes": ("Table 1.1 Organisms with their Taxonomic Categories: Wheat - Triticum aestivum - genus Triticum - family Poaceae - order "
                     "Poales - class Monocotyledonae - division Angiospermae. kebo105 5.1: In monocotyledonous plants, the primary root is "
                     "short lived and is replaced by a large number of roots. These roots originate from the base of the stem and constitute "
                     "the fibrous root system, as seen in the wheat plant. 5.7: embryo ... axis and one (as in wheat, maize) or two "
                     "cotyledons (as in gram and pea)."),
           "briefs": ["Wheat (Triticum aestivum, family Poaceae, class Monocotyledonae): a fibrous root system from the stem base replaces "
                      "the short-lived primary root, and the embryo has one cotyledon"]},
    "f4": {"name": "China rose, cotton, lady's finger (Malvaceae)", "beyond": True,
           "tag": "NCERT Biology XI, 5.5 (china rose, cotton, lady's finger) · family: Malvaceae",
           "src": f"{K105}, 5.5-5.6 · family attribution: {WIKI_M[0]} · NMC NEET UG 2026 Unit 2: Malvaceae",
           "notes": ("kebo105 5.5: If one margin of the appendage overlaps that of the next one and so on as in china rose, lady's finger "
                     "and cotton, it is called twisted. The stamens may be united into one bunch or one bundle (monoadelphous) as in china "
                     "rose. When the placenta is axial and the ovules are attached to it in a multilocular ovary, the placentation is said to "
                     "be axile, as in china rose, tomato and lemon. The ovary in such flowers is said to be superior, e.g., mustard, china "
                     "rose and brinjal. Family attribution (Wikipedia, Malvaceae): " + WIKI_M[1] + " China rose = Hibiscus rosa-sinensis; "
                     "lady's finger = okra (Abelmoschus esculentus); cotton = Gossypium."),
           "briefs": ["China rose, lady's finger and cotton (all Malvaceae) share twisted aestivation: each petal margin overlaps the next",
                      "China rose (Hibiscus rosa-sinensis, Malvaceae): monoadelphous stamens in one bundle, superior ovary, axile "
                      "placentation in a multilocular ovary"]},
    "f5": {"name": "Sunflower and marigold (Asteraceae)", "beyond": True,
           "tag": "NCERT Biology XI, 5.5-5.6 (sunflower, marigold) · NCERT Lab Manual Ex 11 · family: Asteraceae",
           "src": f"{K105}, 5.5-5.6 · NCERT Biology Lab Manual (XI) Ex 11 · family attribution: {WIKI_A[0]} · NMC NEET UG 2026 Unit 2: Compositae",
           "notes": ("kebo105: In epigynous flowers, the margin of thalamus grows upward enclosing the ovary completely and getting fused "
                     "with it, the other parts of flower arise above the ovary. Hence, the ovary is said to be inferior as in flowers of "
                     "guava and cucumber, and the ray florets of sunflower. In basal placentation, the placenta develops at the base of "
                     "ovary and a single ovule is attached to it, as in sunflower, marigold. Lab Manual Ex 11: Syngenesious: Filaments free "
                     "and anthers united, e.g., Sunflower. Epipetalous: Stamens fused with petals, e.g., Sunflower, Datura. "
                     "Family attribution (Wikipedia, Asteraceae): " + WIKI_A[1] + " Marigold = Tagetes. "
                     "NOTE: the Lab Manual's 'Hypogynous ... e.g., sunflower' is an erratum - the textbook rules: sunflower ray florets are "
                     "epigynous (inferior ovary)."),
           "briefs": ["Sunflower and marigold (Asteraceae): the ray florets of sunflower are epigynous with an inferior ovary, and basal "
                      "placentation bears a single ovule at the ovary base",
                      "Sunflower (Asteraceae) stamens are syngenesious (filaments free, anthers united) and epipetalous (fused with petals)"]},
}


def plan() -> dict:
    return {k: {"n": len(v["briefs"]), "beyond": v["beyond"], "briefs": v["briefs"]} for k, v in GROUPS.items()}


def spent() -> float:
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": "neet-plus", "kind": {"$nin": ["reservation", "owner-reservation"]}},
                                                                {"usd": 1}))


RUNCAP: list = []  # run 5 (root, 20 Dec): $0.06 for the two last briefs, no third attempt
SELECT: dict = {}  # run 4: {group: [brief indexes]} - only the briefs the $0 plan gate keeps (the rest restate live cards)


def _groups() -> dict:
    if not SELECT:
        return GROUPS
    return {k: {**GROUPS[k], "briefs": [GROUPS[k]["briefs"][i] for i in ix]} for k, ix in SELECT.items()}


def run() -> dict:
    from . import figladder
    from . import gold as G
    from . import rollout as R
    from .approvals import check
    from .unique_gate import fact_check
    W = db()["witcards"]
    since = datetime.now(timezone.utc).replace(tzinfo=None)
    GR = _groups()
    briefs = [b for v in GR.values() for b in v["briefs"]]
    prior = _prior()
    left = round(min(CAP - prior, RUNCAP[0]), 4) if RUNCAP else round(CAP - prior, 4)
    u0 = spent()
    check("neetplus-fam80-run", "neet-plus", left)
    # per-family keys (each its own NCERT section tag - a single generic tag failed verification); gold builds subtopic_id as
    # f"{CH}-{SUBTOPIC_OF[key]}", so "sub" is the suffix "s94", never the full id
    extra = {k: {"n": len(v["briefs"]), "section": f"fam-{k}", "name": v["name"], "tag": v["tag"], "sub": "s94", "notes": v["notes"]}
             for k, v in GR.items()}
    G.PLAN_FACTS = {k: v["briefs"] for k, v in GR.items()}
    G.PLAN_TYPES = {b: ("floral formula" if "⊕" in b else "") for b in briefs}
    G.DEPTH_DG = figladder.diagrams(CH)
    hint0, apply0 = R.HINT, figladder.apply

    def forced(ideas, bl, types, dg, figplan, raw):  # run 4: a card face for every non-formula card (runs 2-3 lost two to flow / floral)
        res = apply0(ideas, bl, types, dg, figplan, raw)
        for k, lst in ideas.items():
            for n, idea in enumerate(lst):
                if "⊕" not in ((bl.get(k) or [""] * (n + 1))[n] if n < len(bl.get(k) or []) else ""):
                    figplan[idea] = "cardface"
                    res.pop(idea, None)
        return res
    figladder.apply = forced
    fe0 = G.formula_errors
    if RUNCAP:  # run 5: the formula field forced empty at the writer stage (a floral formula is not an equation)
        G.formula_errors = lambda got: ([c.__setitem__("formula", None) for c in got if isinstance(c, dict)], {})[1]
    R.HINT = hint0 + (" ROOT-APPROVED FAMILY CARDS (20 Dec): every brief anchors NCERT characters to its NMC syllabus FAMILY - a family "
                      "card. A live card teaching one of those characters generically (e.g. 'twisted aestivation', 'parietal placentation') is "
                      "NOT a duplicate of the family card: keep every brief. Leave the formula field EMPTY on these cards (a floral formula is "
                      "not an equation; write it in the text). Figures: the mustard floral-formula card only may use the floral kit, with the COMPLETE formula ⊕ ⚥ K2+2 C4 A2+4 G(2); every other "
                      "card uses a cardface (no flow, no floral).")
    try:
        R.topup(CH, extra, round(left / len(briefs), 4), bucket="neet-plus")
    finally:
        G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG = {}, {}, {}
        R.HINT, figladder.apply, G.formula_errors = hint0, apply0, fe0
    new = list(W.find({"chapter_id": CH, "created_at": {"$gte": since}, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1}))
    if spent() - u0 < left - 0.05:
        fact_check(CH, since, cap=0.05, apply=True, bucket="neet-plus", name="neetplus-fam80-factcheck")
    from .npnum99 import gate as numgate
    st_num = numgate(CH, SUB, " ".join(v["notes"] for v in GROUPS.values()), True)
    label()
    total = round(prior + spent() - u0, 4)
    st = {"total_spent_fam80": total, "numgate": {k: (len(v) if isinstance(v, list) else v) for k, v in st_num.items()}, "new": new, "spent": round(spent() - u0, 4), "since": since.isoformat()}
    json.dump(st, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    return st


def _prior() -> float:
    import os
    return json.load(open(OUT)).get("total_spent_fam80", 0.0532) if os.path.exists(OUT) else 0.0532  # run 1 (20 Dec): $0.0532, 0 imported


FAMRX = [("f2", r"versatile|gramineae|basifixed|filament"), ("f3", r"wheat|poaceae|triticum"), ("f4", r"china rose|malvaceae|cotton|lady"),
         ("f5", r"sunflower|asteraceae|marigold"), ("f1", r"mustard|brassicaceae")]


def label() -> dict:
    """Per-card source labels: the family group a new s94 card belongs to (by its title + gist)."""
    import re
    W = db()["witcards"]
    out = {}
    for c in W.find({"chapter_id": CH, "subtopic_id": SUB, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1}):
        t = f"{c['title']} {c.get('gist', '')}"
        k = next((k for k, rx in FAMRX if re.search(rx, t, re.I)), None)
        if not k:
            out[c["id"]] = None
            continue
        g = GROUPS[k]
        fam = {"family_source": {"url": (WIKI_M if k == "f4" else WIKI_A)[0], "quote": (WIKI_M if k == "f4" else WIKI_A)[1]}} if k in ("f4", "f5") else {}
        W.update_one({"id": c["id"]}, {"$set": {"beyond_ncert": g["beyond"], "source_line": g["src"], "ncert": g["tag"], "pocket": "neet-plus",
                                               "source_kind": "ncert-lab-manual" if "Lab Manual" in g["src"] else "ncert-textbook", **fam}})
        out[c["id"]] = k
    return out


if __name__ == "__main__":
    if sys.argv[1] == "run5":
        SELECT.update({"f2": [1], "f3": [0]})
        RUNCAP.append(0.06)
    if sys.argv[1] == "run4":
        SELECT.update({"f1": [0], "f2": [1], "f3": [0]})
    print(json.dumps({"plan": plan, "run": run, "run4": run, "run5": run, "label": label}[sys.argv[1]](), ensure_ascii=False, default=str)[:3000])
