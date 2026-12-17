"""Phase 61 bake-off (Pocket B): the same 10-card brief drafted by Claude Haiku 5.5, Gemini 3 Flash and Claude Sonnet 5.5
through the Emergent Universal Key, bucket p61. Writes phase61/bakeoff.md plus the rendered Figure Kit figures.
    cd /app/backend && python -m features.witcards.engine.bakeoff"""
import json
import os

from . import kit
from .core import Run, db
from .text2 import BAKEOFF, MODELS, copied_run, draft, grounding, problems

CH = "jee-phy-11-laws-of-motion"
DIR = "/app/memory/product/phase61/bakeoff"


def main():
    os.makedirs(DIR, exist_ok=True)
    run = Run(CH, cap=100, bucket="p61")
    run.tag = "p61-grounding"
    source, notes = grounding(run, CH)
    out = {"source": source, "refused": run.refused, "models": {}}
    for name in MODELS:
        run.tag = f"p61-bakeoff-{name}"
        cards = draft(run, name, BAKEOFF, source, notes)
        rows_ = list(db()["wc_spend"].find({"tag": run.tag}).sort("at", 1))
        usd = rows_[-1]["usd"] if rows_ else 0.0  # the call whose cards these are (earlier failed / re-keyed calls are listed in the report)
        rows = []
        for i, c in enumerate(cards):
            p = problems(c)
            cp = copied_run(c, notes)
            if cp:
                p.append(f"copied 12+ words: {cp}")
            fig = None
            if c.get("figure") and not kit.validate(c["figure"]):
                try:
                    b, _, _ = kit.render(c["figure"])
                    fig = f"bakeoff/{name}-{i + 1:02d}.webp"
                    open(f"{DIR}/{name}-{i + 1:02d}.webp", "wb").write(b)
                except Exception as e:  # noqa: BLE001 -- a spec the renderer cannot draw is a spec problem
                    p.append(f"figure did not render: {type(e).__name__}: {e}")
            rows.append({"card": c, "problems": p, "figure": fig, "core_words": len((c.get("core") or "").split())})
        out["models"][name] = {"model": MODELS[name][1], "cards": rows, "usd": round(usd, 4), "usd_per_card": round(usd / max(1, len(cards)), 4)}
        print(name, len(cards), "cards", round(usd, 4), "$", flush=True)
    json.dump(out, open(f"{DIR}/bakeoff.json", "w"), indent=1, ensure_ascii=False)
    write_md(out)


def write_md(out):
    L = ["# Phase 61 bake-off: the same 10-card brief, three drafters", "",
         f"Grounding: **{out['source']}**. NCERT ncert.nic.in refused: {json.dumps(out['refused']) or 'none'} (recorded in wc_refusals; never bypassed).",
         "Brief: the 10 ideas below, schema v3, Figure Kit specs (rendered by our code). Bucket p61. Reviewer: score each model "
         "(accuracy, depth, exam use, clarity, figure fit; each /10).", "",
         "| model | cards | $ (10 cards) | $ / card | median core words | cards with script problems |", "|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        w = sorted(r["core_words"] for r in m["cards"]) or [0]
        L.append(f"| {m['model']} | {len(m['cards'])} | ${m['usd']:.4f} | ${m['usd_per_card']:.4f} | {w[len(w) // 2]} | {sum(1 for r in m['cards'] if r['problems'])} |")
    L += ["", "**Drafting cost alone vs the subject caps** (cards planned: Physics 29 ch × 120, Chemistry 21 × 120, Maths 25 × 120, "
          "Biology 32 × 140; the cap also has to pay the checker, fixes, vision samples and gap images):", "",
          "| subject (cap) | cards | cap $ / card | " + " | ".join(m["model"] for m in out["models"].values()) + " |", "|---|---|---|" + "---|" * len(out["models"])]
    for sub, cards, cap in (("Physics ($18)", 3360, 18), ("Chemistry ($16)", 2520, 16), ("Maths ($14)", 3000, 14), ("Biology ($30)", 4480, 30)):
        L.append(f"| {sub} | {cards} | ${cap / cards:.4f} | " + " | ".join(f"${m['usd_per_card'] * cards:.2f}" for m in out["models"].values()) + " |")
    L += ["", "Ledger notes: the first Haiku call ($0.0849) spent its 16k max_tokens with no text (max_tokens removed for Claude); the "
          "first Sonnet call ($0.2349) was re-run because that change re-keyed its cache (builder error). Both are counted in bucket p61."]
    for i, (sec, idea) in enumerate(BAKEOFF):
        L += ["", f"## {i + 1}. ({sec}) {idea}"]
        for name, m in out["models"].items():
            if i >= len(m["cards"]):
                L += ["", f"### {m['model']}: (no card)"]
                continue
            r = m["cards"][i]
            c = r["card"]
            L += ["", f"### {m['model']}", f"**{c.get('title')}**: {c.get('gist')}", "", c.get("core") or "", ""]
            for k in ("formula", "example", "shortcut", "insight", "trap", "ncert"):
                if c.get(k):
                    L.append(f"- **{k}**: {c[k]}")
            if r["figure"]:
                L.append(f"\n![figure]({r['figure']})")
            L.append(f"- figure spec: `{json.dumps(c.get('figure'), ensure_ascii=False)[:600]}`")
            if r["problems"]:
                L.append(f"- **script problems**: {'; '.join(r['problems'])}")
    open("/app/memory/product/phase61/bakeoff.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
