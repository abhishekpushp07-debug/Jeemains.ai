"""Phase 90 Match content pilot v3 (owner decision C, 20 Dec): ADVANCED sets (L60-100) + look-alike pairs above L35 for the two
pilot chapters, from existing live cards only (cards pilot2 did not use). Same pipeline as v2 - writer -> $0 lint -> code gates
-> strong verifier (q1/q2/q3 + anchor + level_ok + lookalike_ok) -> verified-only store gate - appended to match_sets.
Bucket match-pilot3 ($1.50) under the parent match ($100).
SPEND GUARD (the pilot2 cache-miss lesson): every invocation runs under its OWN ledger label whose cap is the budget declared on
the command line, so no invocation can ever spend more than it declared; a rebuild declares 0 and can only replay the cache.
    python -m features.match.pilot3 canary 0.20 | run <budget> | rebuild 0 | report"""
import collections
import json
import os
import sys
import time
from datetime import datetime, timezone

from features.match import lint
from features.match.pilot import CHAPTERS, finish
from features.match.pilot2 import CARDS as CARDS2, DRAFT_RULES, VERIFY_RULES, draft, gate_verified, verify
from features.witcards.engine.approvals import check
from features.witcards.engine.core import CapReached, Run, db, match_spent

CAP, BUCKET = 1.50, "match-pilot3"
N3 = {"jee-phy-11-laws-of-motion": 49, "jee-chem-11-chemical-bonding-and-molecular-structure": 40}
OUT = "/app/memory/product/phase90"
RUNF = f"{OUT}/pilot3_run.json"
PER_CARD_DEFAULT = 0.0133  # measured v2 draft+verify cost per card; the canary replaces it

ADV = """

THIS PASS MAKES ADVANCED SETS ONLY (level 60-100). Build a set only from the card's genuinely advanced content - its trap,
insight, shortcut, example, limiting cases, exceptions, multi-condition results - never from a basic definition, unit or symbol.
Set level 60-100 and every fact level >= 55, each with a level_reason that names WHY it is advanced. Never inflate a basic fact.
If the card has no genuinely advanced content, return null for it.
LOOK-ALIKES: EXISTING ANCHORS lists anchors already in the game (level >= 35). If students genuinely confuse your set's anchor with
one of them (same form, a reversed condition, a near-identical law) while they are about different things, put that existing
anchor's exact text in "lookalike_of"; otherwise "lookalike_of": null."""

VQ = """
Also, for EACH set: "level_ok": is the given set level (60-100) justified - are its facts genuinely advanced (limits, exceptions,
conditions, multi-step reasoning) per the source card, and not basic definitions? And "lookalike_ok": when "lookalike_of" is
given, would students genuinely confuse the two anchors while they are about different things (false when none is given)?
Add both booleans to each verdict object."""


def used(ch: str) -> set:
    W = db()["witcards"]
    cs = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "formula": 1}).sort("id", 1))
    cs.sort(key=lambda c: (0 if c.get("formula") else 1, c["id"]))
    n = CARDS2[ch] + (40 if "chem" in ch else 0)  # pilot2 run + the chemistry top-up
    return {c["id"] for c in cs[:n]}


def cards3(ch: str, pool: str = "unused") -> list:
    u = used(ch)
    if pool == "rich":  # already-used formula cards with the most advanced text (trap + insight + example + shortcut)
        cs = [c for c in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}) if c["id"] in u]
        cs.sort(key=lambda c: -sum(len(str(c.get(k) or "")) for k in ("trap", "insight", "example", "shortcut")))
        return cs[: N3[ch]]
    cs = [c for c in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}).sort("id", 1) if c["id"] not in u]
    return cs[: N3[ch]]


def existing(ch: str) -> list:
    return [x for x in db()["match_sets"].find({"chapter_id": ch, "status": "pilot"}, {"_id": 0}) if x["level"] >= 35]


def build(ch: str, budget: float, mode: str, canary: bool, pool: str = "unused") -> dict:
    run = Run(f"match3:{ch}:{mode}:{int(time.time())}", budget, BUCKET)  # per-invocation cap = declared budget
    stats = {"chapter": ch, "cards": 0, "skipped_by_model": 0, "traps": 0, "traps_unresolved": 0, "traps_dropped_by_verifier": 0,
             "budget_skipped_batches": 0, "verifier_why": [], "lint_examples": [], "verdicts": {}, "lookalikes": [],
             "lint": collections.Counter(), "reject": collections.Counter()}
    u0 = Run.spent_bucket(BUCKET)
    ex = existing(ch)
    rules = DRAFT_RULES + ADV + "\nEXISTING ANCHORS: " + json.dumps([x["anchor"]["text"] for x in ex], ensure_ascii=False)
    cs = cards3(ch, pool)[: 10 if canary else None]
    stats["cards"] = len(cs)
    drafted = []
    for i in range(0, len(cs), 10):
        try:
            drafted += draft(run, ch, cs[i:i + 10], stats, rules=rules)
        except CapReached:
            stats["budget_skipped_batches"] += 1
    kept_d = []
    for d in drafted:  # $0 advanced-level lint (the v2 lint already ran inside draft)
        st = d["set"]
        if (st.get("level") or 0) < 60:
            stats["lint"]["set_level_below_60"] += 1
            continue
        pool = [f for f in st["fact_pool"] if (f.get("level") or 0) >= 55]
        stats["lint"]["fact_level_below_55"] += len(st["fact_pool"]) - len(pool)
        if len(pool) < 2:
            stats["reject"]["under_2_advanced"] += 1
            continue
        st["fact_pool"] = pool
        kept_d.append(d)
    stats["drafted_sets"] = len(kept_d)
    others = [d["set"]["anchor"]["text"] for d in kept_d] + [x["anchor"]["text"] for x in db()["match_sets"].find({"chapter_id": ch, "status": "pilot"})]
    kept = []
    for i in range(0, len(kept_d), 6):
        try:
            kept += verify(run, kept_d[i:i + 6], others, stats, rules=VERIFY_RULES + VQ, extra_q="level_ok")
        except CapReached:
            stats["budget_skipped_batches"] += 1
            stats["reject"]["unverified_budget"] += len(kept_d[i:i + 6])
    stats["verified_sets"] = len(kept)
    sets = finish(ch, kept, stats)
    by_card = {k["card"]["id"]: k for k in kept}
    for s in sets:
        s["generation"] = "pilot3"
        s["set_id"] = "m3-" + s["set_id"][3:]  # never collides with a v2 set from the same card (gate_verified reads [3:])
        k = by_card.get(s["set_id"][3:])
        s["_lookalike_of"] = (k or {}).get("set", {}).get("lookalike_of")
    stats["accepted_sets"] = len(sets)
    stats["spent"] = round(Run.spent_bucket(BUCKET) - u0, 4)
    return {"stats": stats, "sets": sets}


def store(ch: str, r: dict) -> int:
    """Verified-only gate, dedup vs stored (anchor + fact akeys), look-alike keys shared with the named partner, append."""
    st, M = r["stats"], db()["match_sets"]
    have = list(M.find({"chapter_id": ch, "status": "pilot"}, {"_id": 0}))
    seen_a = {lint.akey(x["anchor"]["text"]): x for x in have}
    seen_f = {lint.akey(f["text"]) for x in have for f in x["fact_pool"]}
    add = []
    for x in gate_verified(r["sets"], st["verdicts"], []):
        if lint.akey(x["anchor"]["text"]) in seen_a or any(x["set_id"] == h["set_id"] for h in have):
            st["reject"]["dup_vs_stored_anchor"] += 1
            continue
        x["fact_pool"] = [f for f in x["fact_pool"] if lint.akey(f["text"]) not in seen_f]
        if len(x["fact_pool"]) < 2:
            st["reject"]["under_2_after_dedup"] += 1
            continue
        x["source_quotes"] = [f["source_quote"] for f in x["fact_pool"]]
        partner_text, ok = x.pop("_lookalike_of", None), (st["verdicts"].get(x["set_id"][3:]) or {}).get("lookalike_ok", True)
        partner = seen_a.get(lint.akey(partner_text or ""))
        if partner and partner["level"] >= 35 and ok:
            key = partner.get("trap_key") or "trap-" + partner["set_id"][3:]  # a deliberate trap pair (lookalike_key = keep apart)
            x["trap_key"] = key
            M.update_one({"set_id": partner["set_id"]}, {"$set": {"trap_key": key}})
            st["lookalikes"].append({"new": x["anchor"]["text"], "partner": partner["anchor"]["text"], "key": key, "partner_level": partner["level"]})
        add.append(x)
    for x in r["sets"]:
        x.pop("_lookalike_of", None)
    if add:
        M.insert_many([dict(x, built_at=datetime.now(timezone.utc).isoformat()) for x in add])
    return len(add)


def main(mode: str, budget: float) -> dict:
    check("match-pilot3-" + mode.split("-")[0], BUCKET, CAP)
    left = CAP - Run.spent_bucket(BUCKET)
    if budget > left + 1e-9:
        raise SystemExit(f"REFUSED: declared budget ${budget:.2f} > ${left:.4f} left in {BUCKET}")
    res = {"declared_budget": budget, "bucket_left_before": round(left, 4)}
    if mode in ("canary", "canary-chem", "canary-rich"):
        r = build(list(CHAPTERS)[0 if mode == "canary" else 1], budget, mode, canary=True, pool="rich" if mode == "canary-rich" else "unused")
        st = r["stats"]
        per = st["spent"] / max(1, st["cards"])
        total_cards = sum(N3.values())
        res.update({"canary": st, "accepted": [s["anchor"]["text"] + f" (L{s['level']}) :: " + " | ".join(f["text"] for f in s["fact_pool"]) for s in r["sets"]],
                    "cost_per_card": round(per, 5), "estimate_full_run": round(per * (total_cards - st["cards"]) + 0.02, 3),
                    "yield_sets_per_card": round(st["accepted_sets"] / max(1, st["cards"]), 2)})
    else:  # run / rebuild: estimate BEFORE spending; a rebuild declares 0 and can only replay the cache
        if mode == "run":
            per = max([json.load(open(f"{OUT}/pilot3_{k}.json")).get("cost_per_card", 0) for k in ("canary", "canary-chem", "canary-rich") if os.path.exists(f"{OUT}/pilot3_{k}.json")] or [PER_CARD_DEFAULT])
            est = round(per * sum(N3.values()) + 0.02, 3)  # the worst canary's $/card x every card (cached ones counted too)
            res["estimate"] = est
            if budget < est:
                raise SystemExit(f"REFUSED: declared ${budget:.2f} < estimate ${est:.3f}")
        for ch in CHAPTERS:
            r = build(ch, budget / len(CHAPTERS) if mode == "run" else 0.0, mode, canary=False, pool="rich")  # the canaries showed only the rich pool yields
            res[ch] = r["stats"]
            res[ch]["stored"] = store(ch, r) if r["stats"]["budget_skipped_batches"] == 0 else 0
        prev = json.load(open(RUNF)) if os.path.exists(RUNF) else {}
        prev.update({k: v for k, v in res.items() if k in CHAPTERS})
        json.dump(prev, open(RUNF, "w"), indent=1, ensure_ascii=False, default=str)
    res["bucket_spent"] = round(Run.spent_bucket(BUCKET), 4)
    res["parent_spent"] = round(match_spent(), 4)
    json.dump(res, open(f"{OUT}/pilot3_{mode}.json", "w"), indent=1, ensure_ascii=False, default=str)
    return res


def report() -> dict:
    """$0: sample_sheet_v3.md - every pilot3 set with q1/q2/q3, level_ok, lint; look-alike pairs; counts by level band."""
    M, run = db()["match_sets"], (json.load(open(RUNF)) if os.path.exists(RUNF) else {})
    md, rep = ["# Match W1 content pilot v3 - advanced sets (L60-100) + look-alike pairs", ""], {"bucket_spent": round(Run.spent_bucket(BUCKET), 4), "parent_spent": round(match_spent(), 4), "chapters": {}}
    for ch in CHAPTERS:
        st = run.get(ch, {})
        allsets = list(M.find({"chapter_id": ch, "status": "pilot"}, {"_id": 0}))
        new = sorted([x for x in allsets if x.get("generation") == "pilot3"], key=lambda x: -x["level"])
        bands = collections.Counter("L60-70" if x["level"] <= 70 else "L71-100" for x in allsets if x["level"] >= 60)
        pairs = collections.Counter(x["lookalike_key"] for x in allsets if x.get("lookalike_key") and x["level"] >= 35)
        rep["chapters"][ch] = {"new_sets": len(new), "sets_L60plus": dict(bands), "lookalike_groups_ge35": {k: v for k, v in pairs.items() if v >= 2},
                               "spent": st.get("spent"), "lint": st.get("lint"), "reject": st.get("reject"), "lookalikes": st.get("lookalikes"), "verifier_rejected_examples": (st.get("verifier_why") or [])[:12]}
        md += [f"## {ch}", f"new advanced sets: {len(new)} · L60+ sets in chapter: {dict(bands)} · look-alike pairs (>= L35): {rep['chapters'][ch]['lookalike_groups_ge35']}", "",
               f"lint {json.dumps(st.get('lint'), ensure_ascii=False)} · rejects {json.dumps(st.get('reject'), ensure_ascii=False)}", ""]
        V = st.get("verdicts") or {}
        for x in new:
            v = (V.get(x["set_id"][3:]) or {}).get("facts", {})
            md += [f"### {x['anchor']['text']} · L{x['level']} · `{x['set_id']}`" + (f" · look-alike key `{x['lookalike_key']}`" if x.get("lookalike_key") else ""),
                   f"*level reason:* {x.get('level_reason', '')}  ", f"*why:* {x['anchor'].get('why', '')}", "", "| fact | L | source quote | q1/q2/q3 | lint |", "|---|---|---|---|---|"]
            for f in x["fact_pool"]:
                fv = v.get(f["text"], {})
                md.append(f"| {f['text']} | {f['level']} | “{f['source_quote']}” | {'/'.join('✓' if fv.get(k) else '✗' for k in ('entailed', 'this_anchor', 'teaches')) if fv else 'n/a'} | {', '.join(lint.fact_flags(f['text'])) or 'clean'} |")
            md.append("")
    open(f"{OUT}/sample_sheet_v3.md", "w").write("\n".join(md))
    json.dump(rep, open(f"{OUT}/pilot3_report.json", "w"), indent=1, ensure_ascii=False, default=str)
    return rep


if __name__ == "__main__":
    m = sys.argv[1]
    out = report() if m == "report" else main(m, float(sys.argv[2]))
    print(json.dumps(out, ensure_ascii=False, default=str)[:3500])
