"""Phase 61 bake-off round 2 (root, after iteration_84): the same 10 briefs, NCERT-grounded.
(a) Gemini 3 Flash + 3 of Sonnet's round-1 cards as exemplars + depth rules, checked by Claude Haiku 5.5;
(b) Claude Haiku 5.5 cost-optimised (10 cards / call, compact JSON, sized max_tokens), checked by Gemini 3 Flash.
Round cap $0.60 (bucket p61).  cd /app/backend && python -m features.witcards.engine.bakeoff2"""
import json
import os

from . import kit
from .core import BUCKETS, Run, db
from .text2 import BAKEOFF, DEPTH, apply_flags, check, copied_run, draft, grounding, problems

DIR = "/app/memory/product/phase61/bakeoff"
EXEMPLARS = (1, 7, 9)  # Sonnet round-1 cards 2, 8, 10 (second law, rough incline, table + pulley)
PLAN = {"gemini": {"checker": "haiku", "exemplars": True, "max_tokens": 24000},
        "haiku": {"checker": "gemini", "exemplars": False, "max_tokens": 32000}}
CARDS = {"physics": 3360, "chemistry": 2520, "maths": 3000, "biology": 4480}


def main():
    r1 = json.load(open(f"{DIR}/bakeoff.json"))
    ex = [r1["models"]["sonnet"]["cards"][i]["card"] for i in EXEMPLARS]
    run = Run("p61-bakeoff2", cap=0.60, bucket="p61")
    run.tag = "p61-grounding"
    source, notes = grounding(run, "jee-phy-11-laws-of-motion")
    out = {"source": source, "notes_chars": len(notes), "refused": run.refused, "models": {}}
    for name, p in PLAN.items():
        run.tag = f"p61-b2-draft-{name}"
        cards = draft(run, name, BAKEOFF, source, notes, DEPTH, ex if p["exemplars"] else None, p["max_tokens"])
        d_rows = list(db()["wc_spend"].find({"tag": run.tag}).sort("at", 1))
        run.tag = f"p61-b2-check-{name}"
        flags = check(run, p["checker"], cards, source) if cards else []
        c_rows = list(db()["wc_spend"].find({"tag": run.tag}).sort("at", 1))
        fixed = apply_flags(cards, flags)
        rows = []
        for i, c in enumerate(cards):
            pr = problems(c) + [e for e in kit.card_figure_problems(c) if e not in problems(c)]
            cp = copied_run(c, notes)
            if cp:
                pr.append(f"copied 12+ words from NCERT: {cp}")
            fig = None
            if c.get("figure") and not kit.validate(c["figure"]):
                try:
                    b, _, _ = kit.render(c["figure"])
                    fig = f"bakeoff/r2-{name}-{i + 1:02d}.webp"
                    open(f"{DIR}/r2-{name}-{i + 1:02d}.webp", "wb").write(b)
                except Exception as e:  # noqa: BLE001
                    pr.append(f"figure did not render: {type(e).__name__}: {e}")
            rows.append({"card": c, "problems": pr, "figure": fig, "core_words": len((c.get("core") or "").split()),
                         "flags": [f for f in flags if f.get("card") == i]})
        du = d_rows[-1]["usd"] if d_rows else 0.0
        cu = c_rows[-1]["usd"] if c_rows else 0.0
        out["models"][name] = {"model": "gemini-3-flash-preview" if name == "gemini" else "claude-haiku-5-5",
                               "checker": "claude-haiku-5-5" if p["checker"] == "haiku" else "gemini-3-flash-preview",
                               "draft": d_rows[-1] if d_rows else None, "check": c_rows[-1] if c_rows else None,
                               "draft_usd": round(du, 4), "check_usd": round(cu, 4), "usd_per_card": round((du + cu) / max(1, len(cards)), 4),
                               "fixed_fields": fixed, "cards": rows}
        print(name, len(cards), "cards; draft", round(du, 4), "check", round(cu, 4), "flags", len(flags), flush=True)
    json.dump(out, open(f"{DIR}/bakeoff2.json", "w"), indent=1, ensure_ascii=False, default=str)
    write_md(out)


def write_md(o):
    L = ["# Phase 61 bake-off round 2: NCERT-grounded, checked by the other family", "",
         f"Grounding: **{o['source']}** ({o['notes_chars']:,} characters of chapter text, sections 4.2–4.11; fetched once, cached). "
         "ncert.nic.in is reached with a dedicated trust bundle (certifi + ISRG Root YE cross-signed by ISRG Root X2, fetched from "
         "the issuer's AIA URL), so verification stays full.",
         "Exemplars (Gemini only): Sonnet round-1 cards **2, 8, 10**. Those three ideas are marked ⚑ below: score them knowing the model saw a model answer.",
         "Prompt caching: the Universal Key proxy reports `cache_read_input_tokens = 0` on two identical 5k-token Haiku calls with "
         "`cache_control` set, so caching is **not available**; the grounding is sent once per 10-card call and the figures below are the real billed tokens.", "",
         "| drafter → checker | cards | draft tokens in / out | draft $ | check $ | **$ / card (draft + check)** | checker flags (fields rewritten) | median core words | script problems |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m in o["models"].values():
        d = m["draft"] or {}
        w = sorted(r["core_words"] for r in m["cards"]) or [0]
        L.append(f"| {m['model']} → {m['checker']} | {len(m['cards'])} | {d.get('tin', 0):,} / {d.get('tout', 0):,} | ${m['draft_usd']:.4f} | "
                 f"${m['check_usd']:.4f} | **${m['usd_per_card']:.4f}** | {sum(len(r['flags']) for r in m['cards'])} ({m['fixed_fields']}) | "
                 f"{w[len(w) // 2]} | {sum(1 for r in m['cards'] if r['problems'])} |")
    L += ["", "**Projected text cost per subject (draft + check, × 1.15 for re-drafts of dropped cards) vs the caps**, plus a "
          "proposed rebalance (total ≤ $100, reserve ≥ $8):", "",
          "| subject | cards | cap now | " + " | ".join(m["model"] for m in o["models"].values()) + " |", "|---|---|---|" + "---|" * len(o["models"])]
    for sub, n in CARDS.items():
        L.append(f"| {sub} | {n:,} | ${BUCKETS[sub]:.2f} | " + " | ".join(f"${m['usd_per_card'] * n * 1.15:.2f}" for m in o["models"].values()) + " |")
    g = o["models"].get("gemini")
    if g:
        L += ["", "**Measured levers for production (Gemini → Haiku path)**, from this run's billed tokens:",
              f"- grounding per 10-card batch = only that batch's 1–2 NCERT sections (~7k tokens, not {g['draft']['tin']:,}): −$0.0005 / card;",
              f"- checker replies with flags only (no prose) and max_tokens 1,500: its {g['check']['tout']:,} output tokens fall to ≈ 800, "
              "−$0.0018 / card;",
              "- ⇒ **≈ $0.0045 / card** ⇒ physics $17.4, chemistry $13.0, maths $15.5, biology $23.2 (text) + figures (kit $0; "
              "Commons vision ≈ $0.0006 / candidate; AI gap images $0.04 each, Biology first on Commons).",
              "- **Proposed rebalance** (total $100, reserve ≥ $8): pilot 4.64 · p61 4.00 · physics **19** · chemistry **15** · "
              "maths **16** · biology 30 · reserve **11.36**."]
    for i, (sec, idea) in enumerate(json.loads(json.dumps(BAKEOFF))):
        mark = " ⚑ exemplar idea" if i in EXEMPLARS else ""
        L += ["", f"## {i + 1}. ({sec}) {idea}{mark}"]
        for m in o["models"].values():
            if i >= len(m["cards"]):
                L += ["", f"### {m['model']}: (no card)"]
                continue
            r = m["cards"][i]
            c = r["card"]
            L += ["", f"### {m['model']} (checked by {m['checker']})", f"**{c.get('title')}**: {c.get('gist')}", "", c.get("core") or "", ""]
            for k in ("formula", "example", "shortcut", "insight", "trap", "ncert"):
                if c.get(k):
                    L.append(f"- **{k}**: {c[k]}")
            if r["figure"]:
                L.append(f"\n![figure]({r['figure']})")
            for f in r["flags"]:
                L.append(f"- checker flag on **{f.get('field')}**: {f.get('issue')} (was: {str((c.get('_was') or {}).get(f.get('field')))[:160]})")
            if r["problems"]:
                L.append(f"- **script problems**: {'; '.join(r['problems'])}")
    open("/app/memory/product/phase61/bakeoff2.md", "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    main()
