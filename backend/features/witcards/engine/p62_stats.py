"""Phase 62 chapter report: coverage against the PARSED NCERT section list (root iteration 89), figure mix, gates, spend."""
import re
import sys, json, re, os
sys.path.insert(0, "/app/backend")
from collections import Counter
from features.witcards.engine.core import Run, db, BUCKETS
from features.witcards.engine.text2 import ncert_sections
from features.witcards.engine import gold as G, kit, figgate, rollout as R

W, S = db().witcards, db().wc_spend
out = {}
for ch in sys.argv[1:]:
    P = f"/app/memory/product/phase62/{ch}"
    o = json.load(open(P + ".json"))
    specs = dict(o.get("specs") or {})
    if os.path.exists(P + ".topup.json"):
        t = json.load(open(P + ".topup.json"))
        for k, v in (t.get("specs") or {}).items():
            specs.setdefault(k, v)
    live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}))
    secs = ncert_sections(Run(ch + "-v3", cap=0, bucket="physics"), ch)
    p = R.run_chapter(ch, 1, 0.01, only_prep=True)
    want = set(secs)  # root (iteration 89): the PARSED NCERT section list, never the plan's keys
    nums = sorted(int(re.findall(r"\d+", k)[1]) for k in secs if len(re.findall(r"\d+", k)) > 1)
    chn = next(iter(secs)).split(".")[0]
    gaps = {f"{chn}.{i}" for i in range(nums[0], nums[-1] + 1)} - want  # a heading the PDF lost is still a section to cover
    want |= gaps
    secs = {**secs, **{k: "(heading not parsed)" for k in gaps}}
    tags = Counter((re.search(r", (\d+\.\d+) ", d.get("ncert") or "") or re.search("(beyond)", d.get("ncert") or "")).group(1) for d in live)
    fam = Counter((specs.get(d["id"]) or {}).get("family", "unknown") for d in live)
    txt = sum(v for k, v in fam.items() if k in G.TEXT_FAMILIES)
    figgate.STRICT_CURVES = True
    gate_now = sum(1 for d in live if specs.get(d["id"]) and kit.card_figure_problems(dict(d, figure=specs[d["id"]])))
    from features.witcards.engine.texfix import leaks
    prod = sum(r["usd"] for r in S.find({"chapter": {"$in": [ch + "-v3", ch + "-figpass", ch + "-refig", ch + "-fix88"]}}))
    drops = Counter()
    for d in o.get("dropped") or []:
        w = str((d.get("why") or [""])[0])
        drops["verify" if w.startswith("verify") else "after-verify" if w.startswith("after verify") else "latex" if "LaTeX" in w else "draft-gate"] += 1
    out[ch] = {"live": len(live), "sections": {k: tags.get(k, 0) for k in sorted(want, key=lambda k: int(k.split(".")[1]))},
               "zero_sections": sorted((k for k in want if not tags.get(k) and not secs[k].lstrip().lower().startswith("introduction")), key=lambda k: int(k.split(".")[1])),
               "intro_zero": sorted(k for k in want if not tags.get(k) and secs[k].lstrip().lower().startswith("introduction")), "beyond": tags.get("beyond", 0),
               "figures": dict(fam.most_common()), "text_share": round(txt / max(1, len(live)), 3), "figure_gate_fail_now": gate_now,
               "text_leaks_now": sum(1 for d in live if leaks(d)), "usd": round(prod, 3), "per_card": round(prod / max(1, len(live)), 4),
               "drops": dict(drops), "verify": {k: v for k, v in (o.get("verify") or {}).items() if k != "items"},
               "quality": o.get("quality"), "text_cap": o.get("text_cap"), "dupes": len(o.get("dupes") or [])}
    print(ch, json.dumps(out[ch], ensure_ascii=False))
b = {k: round(sum(r["usd"] for r in S.find({"bucket": k})), 3) for k in BUCKETS}
print("BUCKETS", b, "global", round(sum(b.values()), 3))
json.dump({"chapters": out, "buckets": b}, open("/tmp/stats_out.json", "w"), indent=1, ensure_ascii=False)
