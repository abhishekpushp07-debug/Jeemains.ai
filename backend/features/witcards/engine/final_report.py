"""Root (18 Dec): /app/memory/product/phase62/final_content_report.md - per-chapter cards / text-box share / cost, the pending-budget
list with estimates, and the ledger by bucket. $0 (reads the DB and the preflight log only)."""
import json
from collections import defaultdict
from datetime import datetime, timezone

from . import gold as G
from .content_audit import audit
from .core import BUCKETS, GLOBAL_CAP, Run, db

OUT = "/app/memory/product/phase62/final_content_report.md"
PF = "/app/memory/product/phase62/preflight.json"
EST = {  # estimated cost to finish (preflight retry after a $0 kit + draft), from this run's ledger
    "draft_only": 1.0, "retry": 1.3, "big_kit": 1.5, "fresh_bio": 1.45, "fresh_math": 1.3}
NOTES = {
    "neet-bio-12-biotechnology-and-its-applications": ("retry", "30 of 92 ideas are definitional (GM-crop lists, biopiracy, ethics)"),
    "neet-bio-11-respiration-in-plants": ("retry", "one retry used (0.598 → 0.543); needs a new kit first"),
    "neet-bio-12-evolution": ("retry", "first preflight; geological / adaptive-radiation ideas still text"),
    "neet-bio-11-biomolecules": ("retry", "retry used; needs a new kit first"),
    "jee-chem-11-organic-chemistry-some-basic-principles-and-techniques": ("retry", "Chemistry bar 0.80"),
    "jee-chem-12-p-block-elements": ("retry", "kit-only retry used; needs a new kit at ≥0.70"),
    "jee-chem-12-biomolecules": ("big_kit", "twin memo with Bio XI shared 4 picks"),
}


def build() -> str:
    D = db()
    W, S = D["witcards"], D["wc_spend"]
    TX = set(G.TEXT_FAMILIES)
    pf = json.load(open(PF))
    cost = defaultdict(float)
    for r in S.find({}, {"chapter": 1, "usd": 1}):
        cost[str(r.get("chapter") or "").split("-v3")[0]] += float(r.get("usd") or 0)
    chs = defaultdict(lambda: [0, 0])
    for d in W.find({"hidden": {"$ne": True}}, {"chapter_id": 1, "figure.family": 1}):
        c = chs[d["chapter_id"]]
        c[0] += 1
        c[1] += (not d.get("figure")) or (d["figure"].get("family") in TX)
    ccost = lambda ch: sum(v for k, v in cost.items() if k.startswith(ch))  # noqa: E731
    live = {ch: v for ch, v in chs.items() if v[0] >= 30}
    L = [f"# Wit Cards - final content report (Phase 62)", f"_Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}, $0._", ""]
    tot_cards = sum(v[0] for v in live.values())
    tot_txt = sum(v[1] for v in live.values())
    small = {ch: v for ch, v in chs.items() if v[0] < 30}
    L += [f"**Live:** {len(live)} chapters, {tot_cards} cards, text-box share {tot_txt / max(1, tot_cards):.3f}"
          + (f" (plus {len(small)} legacy chapter(s) under 30 cards: " + ", ".join(f"{k} ({v[0]})" for k, v in small.items()) + ")" if small else "") + ".",
          "Iteration-93 gate fixes: see iter93_fixes_report.md.", ""]
    for subj, pre in (("Physics", "jee-phy-"), ("Chemistry", "jee-chem-"), ("Maths", "jee-math-"), ("Biology", "neet-bio-")):
        rows = sorted(ch for ch in live if ch.startswith(pre))
        if not rows:
            continue
        L += [f"## {subj} ({len(rows)} chapters)", "", "| Chapter | Cards | Text boxes | Share | True coverage | Cost (all-time) |", "|---|---|---|---|---|---|"]
        for ch in rows:
            n, t = live[ch]
            cov = (pf.get(ch) or {}).get("coverage_verified")
            L.append(f"| {ch} | {n} | {t} | {t / n:.3f} | {cov if cov is not None else '-'} | ${ccost(ch):.2f} |")
        L.append("")
    L += ["## Pending budget (top-up list)", "", "| Chapter | True coverage | Spent so far | Est. to finish | Note |", "|---|---|---|---|---|"]
    pend = sorted((ch, o) for ch, o in pf.items() if ch not in live and isinstance(o, dict) and o.get("coverage_verified") is not None)
    tot_est = 0.0
    for ch, o in pend:
        kind, note = NOTES.get(ch, ("retry", ""))
        e = EST[kind]
        tot_est += e
        L.append(f"| {ch} | {o['coverage_verified']} | ${ccost(ch):.2f} | ~${e:.2f} | {note} |")
    L += ["", f"Pending total ≈ ${tot_est:.2f}. Chapters never preflighted: Biology ≈ ${EST['fresh_bio']:.2f} each ($0 kits first), "
          f"Maths ≈ ${EST['fresh_math']:.2f} each.", ""]
    L += ["## Ledger by bucket", "", "| Bucket | Budget | Spent | Left |", "|---|---|---|---|"]
    for b, cap in BUCKETS.items():
        sp = Run.spent_bucket(b)
        L.append(f"| {b} | ${cap:.2f} | ${sp:.2f} | ${cap - sp:.2f} |")
    tot = Run.spent_total()
    L += [f"| **Total** | **${GLOBAL_CAP:.2f}** | **${tot:.2f}** | **${GLOBAL_CAP - tot:.2f}** |", "",
          f"Reserve kept for end-of-content fixes and the final independent check: $3.00 (paid drafting stopped).", ""]
    a = audit()
    L += ["## $0 content audit (all live chapters)", "",
          f"{a['live_chapters']} chapters / {a['live_cards']} cards checked: raw LaTeX and editor leaks, empty figures, duplicate figure within a "
          "chapter, exam tags (importer check), aliases resolving to one live card (and every retired id resolving), takedown fallback on every "
          f"web / Commons / owned figure. Open issues: {a['counts'] or 'none'}.", ""]
    from .bio_targets import markdown as _bio_md
    live_bio = {k: v[0] for k, v in chs.items() if k.startswith("neet-bio-")}
    L += ["", _bio_md(live_bio)]
    open(OUT, "w").write("\n".join(L))
    return OUT


if __name__ == "__main__":
    print(build())
