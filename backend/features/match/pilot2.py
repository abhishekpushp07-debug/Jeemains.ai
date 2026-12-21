"""Phase 90 Match content pilot v2 (root, 20 Dec: the v1 sample sheet failed the content bar - label tiles, missing conditions,
wrong grouping, tile != quote, worked-arithmetic anchors, ASCII notation, empty level reasons).
v2 = stricter writer + anchor rules -> $0 lint (features/match/lint.py: notation auto-fix, label / worked-calc / ascii flags,
level reasons) -> code gates (verbatim quote, tile fit, numbers) -> strong verifier with 3 questions per fact (entailed by the
quote? true of THIS anchor and not better elsewhere? teaches alone?) + 1 per anchor (recognisable?) -> dedup / traps (v1 finish).
Bucket match-pilot2 ($1.50) under the parent match ($100). Canary first. Replaces only the chapter's CARD sets (v1 archived to
match_sets_v1); the $0 rules Q<->A sets stay (linted, reported).
    python -m features.match.pilot2 canary | run | report"""
import collections
import json
import os
import sys
from datetime import datetime, timezone

from features.match import lint, tilefit
from features.match.pilot import CHAPTERS, FLASH, PRO, PRO_PARAMS, _json, card_text, finish, gate_fact
from features.witcards.engine.approvals import check
from features.witcards.engine.core import MATCH_PARENT_CAP, CapReached, Run, db, match_spent
from features.witcards.engine.texfix import tex_to_unicode

CAP, BUCKET = 1.50, "match-pilot2"
CARDS = {"jee-phy-11-laws-of-motion": 55, "jee-chem-11-chemical-bonding-and-molecular-structure": 36}  # physics top-up to >= 25 sets
DRAFT_BATCH, VERIFY_BATCH = 10, 6
OUT = "/app/memory/product/phase90"
RUNF = f"{OUT}/pilot2_run.json"

DRAFT_RULES = """You cut verified study cards into a 2048-style tile game for JEE students: a student slides FACT tiles into their ANCHOR.
For EACH card make at most ONE set.
ANCHOR (anchor.text, <= 40 chars): a recognisable formula, law, concept or named structure a student would name - e.g. "F = ma",
"tanθ = v²/(rg)", "Bond order", "H₂O Lewis structure", "Newton's third law". NEVER a worked calculation or arithmetic
("Total e⁻ = 6 + 2(1) = 8", "V = 8 − n"), never a sentence. anchor.why: one line (<= 140 chars) on why it matters.
FACT TILES (fact_pool, 2-10): each tile is a SELF-CONTAINED TRUE STATEMENT about THIS anchor that a student learns from on its own.
  Good formats: "Unit: N·s", "Lift accel ↑: N = m(g + a)", "N₂: bond order 3", "Cl: r_cov 99 pm < r_vdW 180 pm",
  "Static friction ≤ μₛN", "Acts on different bodies". Include the CONDITION whenever the fact needs one.
  NEVER: a Title-Case heading or label ("System method", "Isoelectronic species", "Average Position"), a method tip
  ("Resolve N horizontally"), a fact that belongs to a different formula of the chapter (the flat-road v = √(μₛrg) is NOT a fact of
  the banking formula), filler, or anything not stated in / strictly entailed by THIS card.
  text: <= 34 characters; peek: the full statement (<= 120 characters);
  type: one of unit|dimension|symbol|condition|consequence|example|value|site|product|cause|other (pick the true one);
  source_quote: an EXACT verbatim copy (5-25 words) of the card text whose meaning IS the tile's meaning - copy, never paraphrase;
  level 1-100 + level_reason (one short line, REQUIRED): basics (unit, symbol, definition) 5-30; conditions, special cases 35-65;
  subtle limits / exceptions / traps 70-95; ~+10 for class-12 depth or a PYQ (asked_in) fact;
  trap (optional, ONLY when the card's own "trap" field names a look-alike this fact is confused with):
  {"lookalike": "<that look-alike, short>", "correction": "<= 100 chars: where it really belongs and why"}.
NOTATION: Unicode maths - "−" (never ASCII "-") for minus, subscripts H₂O / m₁ / μₛ, superscripts sp³ / v²; when no Unicode
subscript exists (capital letters), write it out ("r of A + r of B" or "r(A) + r(B)"), never "rA + rB".
The set also needs: level 1-100 + level_reason (REQUIRED, one short line: why a student meets this set at that level);
kind: formula|concept|process|structure|value; lookalike_key: a short slug shared by sets students confuse (or null).
Skip a card (null) if it has no recognisable anchor or fewer than 2 such facts.
Return JSON: {"sets": [{"card_id": "...", "set": {...} | null}]}"""

VERIFY_RULES = """You are a strict JEE subject expert. For each set, judge the anchor and EVERY fact tile against the given SOURCE CARD.
For each FACT answer three questions about the TILE TEXT itself (its meaning, not merely that a quote exists):
 q1 "entailed": is the tile's own meaning stated in or strictly entailed by its quote / the source card, and scientifically correct?
 q2 "this_anchor": is it true of THIS anchor, and NOT better placed under another anchor in OTHER ANCHORS (name it in "better" if so)?
 q3 "teaches": read BESIDE ITS ANCHOR (the anchor is the tile's subject), does the tile teach a student something - a statement
    with its needed condition? Compact anchor-relative formats DO teach: under "Impulse J = ∫F dt", "Unit: N·s" teaches; under
    "Lami's theorem", "Forces form a closed triangle" teaches; "N₂: bond order 3" teaches under "Bond order". It does NOT teach
    when it is a heading or label ("System method", "Isoelectronic species"), a method tip ("Resolve N horizontally"), or lacks a
    condition it needs (a bare "N = m(g + a)" without "accelerating up"; "Smooth surface: aₓ = 0" without "no horizontal force";
    "Gentle slope: longer path" without "same height").
Be strict and literal: a tile passes only if all three are clearly yes. If unsure, answer false.
For the ANCHOR answer: "anchor_recognisable": is it a recognisable formula, law, concept or named structure (not a worked calculation)?
Also check each trap correction (correct + grounded).
Return JSON: {"verdicts": [{"set": "<card_id>", "anchor_recognisable": bool, "facts": [{"i": <index>, "entailed": bool,
"this_anchor": bool, "better": "<anchor or null>", "teaches": bool, "why": "<= 12 words"}], "trap_ok": [{"i": <index>, "ok": bool}]}]}"""


def cards(ch: str, lo: int = 0, hi: int | None = None) -> list:
    cs = list(db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}).sort("id", 1))
    cs.sort(key=lambda c: (0 if c.get("formula") else 1, c["id"]))
    return cs[lo:CARDS[ch] if hi is None else hi]


def lint_set(st: dict, stats: dict) -> dict | None:
    """$0, before the verifier: notation fixes + flags. Returns the cleaned set or None (rejected)."""
    a = st.get("anchor") or {}
    if isinstance(a, str):  # the model sometimes returns the anchor as a bare string
        a = {"text": a}
    st["fact_pool"] = [f for f in (st.get("fact_pool") or []) if isinstance(f, dict)]
    at, fx = lint.fix(a.get("text") or "")
    for f in fx:
        stats["lint"]["fixed_" + f] += 1
    af = lint.anchor_flags(at)
    if af:
        for f in af:
            stats["lint"]["anchor_" + f] += 1
        stats["lint_examples"].append(f"ANCHOR {at}: {', '.join(af)}")
        return None
    if not (st.get("level_reason") or "").strip():
        stats["lint"]["set_level_reason_empty"] += 1
        stats["lint_examples"].append(f"SET {at}: empty level_reason")
        return None
    a["text"] = at
    pool = []
    for f in st.get("fact_pool") or []:
        t, fx = lint.fix(f.get("text") or "")
        for x in fx:
            stats["lint"]["fixed_" + x] += 1
        fl = lint.fact_flags(t) + ([] if (f.get("level_reason") or "").strip() else ["fact_level_reason_empty"])
        if fl:
            for x in fl:
                stats["lint"]["fact_" + x] += 1
            stats["lint_examples"].append(f"{t}: {', '.join(fl)}")
            continue
        f["text"] = t
        pool.append(f)
    if len(pool) < 2:
        stats["reject"]["under_2_after_lint"] += 1
        return None
    return {**st, "anchor": a, "fact_pool": pool}


def draft(run: Run, ch: str, batch: list, stats: dict, rules: str | None = None) -> list:
    payload = [{"card_id": c["id"], **card_text(c), "asked_in": len(c.get("asked_in") or []), "beyond_ncert": bool(c.get("beyond_ncert")),
                "class": 12 if "-12-" in ch else 11} for c in batch]
    r = _json(run.ai("text", *FLASH, "Reply with JSON only.", (rules or DRAFT_RULES) + "\n\nCARDS:\n" + json.dumps(payload, ensure_ascii=False), est=0.02))
    out, by = [], {c["id"]: c for c in batch}
    for item in (r or {}).get("sets") or []:
        c, st = by.get(item.get("card_id")), item.get("set")
        if not c or not st:
            stats["skipped_by_model"] += 1
            continue
        st = lint_set(st, stats)
        if not st:
            continue
        if not tilefit.fits(st["anchor"]["text"]):
            stats["reject"]["anchor_fit"] += 1
            continue
        src, pool = " ".join(card_text(c).values()), []
        for f in st["fact_pool"]:
            why = gate_fact(f, src)
            if why:
                stats["reject"][why] += 1
                continue
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_after_gates"] += 1
            continue
        out.append({"card": c, "set": {**st, "fact_pool": pool[:10]}})
    return out


def verify(run: Run, items: list, others: list, stats: dict, rules: str | None = None, extra_q: str | None = None) -> list:
    body = [{"set": it["card"]["id"], "source_card": card_text(it["card"]), "anchor": it["set"]["anchor"]["text"],
             "facts": [{"i": i, "text": f["text"], "quote": f["source_quote"], **({"trap_correction": f["trap"]["correction"]} if f.get("trap") else {})}
                       for i, f in enumerate(it["set"]["fact_pool"])],
             **({"level": it["set"].get("level"), "lookalike_of": it["set"].get("lookalike_of")} if extra_q else {})} for it in items]
    r = _json(run.ai("text", *PRO, "Reply with JSON only.", (rules or VERIFY_RULES) + "\n\nOTHER ANCHORS: " + json.dumps(others, ensure_ascii=False)
                     + "\n\nSETS:\n" + json.dumps(body, ensure_ascii=False), est=0.05, params=PRO_PARAMS))
    vs, kept = {v.get("set"): v for v in (r or {}).get("verdicts") or []}, []
    for it in items:
        cid, v = it["card"]["id"], vs.get(it["card"]["id"])
        if not v:
            stats["reject"]["no_verdict"] += 1
            continue
        if not v.get("anchor_recognisable"):
            stats["reject"]["verifier_anchor"] += 1
            stats["verdicts"][cid] = {"anchor": it["set"]["anchor"]["text"], "anchor_recognisable": False}
            continue
        if extra_q and not v.get(extra_q):  # pilot3: e.g. "level_ok" - the advanced level must be justified by the card
            stats["reject"]["verifier_" + extra_q] += 1
            stats["verdicts"][cid] = {"anchor": it["set"]["anchor"]["text"], extra_q: False}
            continue
        fv = {x.get("i"): x for x in v.get("facts") or []}
        bad_trap = {x.get("i") for x in v.get("trap_ok") or [] if not x.get("ok")}
        pool, rec = [], {"anchor": it["set"]["anchor"]["text"], "anchor_recognisable": True, "facts": {}}
        for i, f in enumerate(it["set"]["fact_pool"]):
            x = fv.get(i) or {}
            q = {k: bool(x.get(k)) for k in ("entailed", "this_anchor", "teaches")}
            rec["facts"][f["text"]] = {**q, "better": x.get("better"), "why": x.get("why")}
            failed = [k for k, ok in q.items() if not ok]
            if failed:
                for k in failed:
                    stats["reject"]["verifier_" + k] += 1
                stats["verifier_why"].append(f"{f['text']} [{'/'.join(failed)}]: {x.get('why') or ''}")
                continue
            if i in bad_trap:
                f.pop("trap", None)
                stats["traps_dropped_by_verifier"] += 1
            pool.append(f)
        if extra_q:
            rec["lookalike_ok"] = bool(v.get("lookalike_ok"))
        stats["verdicts"][cid] = rec
        if len(pool) < 2:
            stats["reject"]["under_2_after_verify"] += 1
            continue
        it["set"]["fact_pool"] = pool
        kept.append(it)
    return kept


def build(ch: str, canary: bool = False, lo: int = 0, hi: int | None = None, extra_others: list | None = None) -> dict:
    run = Run(f"match2:{ch}", CAP, BUCKET)
    stats = {"chapter": ch, "cards": 0, "skipped_by_model": 0, "traps": 0, "traps_unresolved": 0, "traps_dropped_by_verifier": 0,
             "budget_skipped_batches": 0, "verifier_why": [], "lint_examples": [], "verdicts": {},
             "lint": collections.Counter(), "reject": collections.Counter()}
    u0 = Run.spent_bucket(BUCKET)
    cs = cards(ch, lo, hi)[: DRAFT_BATCH if canary else None]
    stats["cards"] = len(cs)
    drafted = []
    for i in range(0, len(cs), DRAFT_BATCH):
        try:
            drafted += draft(run, ch, cs[i:i + DRAFT_BATCH], stats)
        except CapReached:
            stats["budget_skipped_batches"] += 1
    stats["drafted_sets"] = len(drafted)
    others = [d["set"]["anchor"]["text"] for d in drafted] + list(extra_others or [])
    kept = []
    for i in range(0, len(drafted), VERIFY_BATCH):
        try:
            kept += verify(run, drafted[i:i + VERIFY_BATCH], others, stats)
        except CapReached:  # unverified sets are never stored
            stats["budget_skipped_batches"] += 1
            stats["reject"]["unverified_budget"] += len(drafted[i:i + VERIFY_BATCH])
    stats["verified_sets"] = len(kept)
    sets = finish(ch, kept, stats)
    for s in sets:
        s["generation"] = "pilot2"  # content generation; "version" stays the schema version (0)
    stats["accepted_sets"] = len(sets)
    stats["spent"] = round(Run.spent_bucket(BUCKET) - u0, 4)
    return {"stats": stats, "sets": sets}


def store(ch: str, sets: list, V: dict) -> None:
    sets = gate_verified(sets, V, [])
    M = db()["match_sets"]
    old = list(M.find({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}, "generation": {"$ne": "pilot2"}}, {"_id": 0}))  # archive v1 only
    if old:
        db()["match_sets_v1"].insert_many([dict(o, archived_at=datetime.now(timezone.utc).isoformat()) for o in old])
    M.delete_many({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}})
    M.insert_many([dict(s, built_at=datetime.now(timezone.utc).isoformat()) for s in sets])


def main(mode: str) -> dict:
    check("match-pilot2-" + mode, BUCKET, CAP)
    res = {}
    if mode == "canary":
        r = build("jee-phy-11-laws-of-motion", canary=True)
        st = r["stats"]
        per_card = st["spent"] / max(1, st["cards"])
        proj = per_card * sum(CARDS.values())  # the canary's calls are cached, so they are part of (not on top of) the run
        res = {"canary": st, "accepted": [s["anchor"]["text"] + " :: " + " | ".join(f["text"] for f in s["fact_pool"]) for s in r["sets"]],
               "cost_per_card": round(per_card, 5), "projected_total": round(proj, 3), "fits_cap": proj <= CAP - 0.05,
               "yield_sets_per_card": round(st["accepted_sets"] / max(1, st["cards"]), 2)}
    elif mode == "run":
        for ch in CHAPTERS:
            r = build(ch)
            res[ch] = r["stats"]
            if r["stats"]["budget_skipped_batches"] == 0 and r["sets"]:
                store(ch, r["sets"], r["stats"]["verdicts"])
                res[ch]["stored"] = True
        json.dump(res, open(RUNF, "w"), indent=1, ensure_ascii=False, default=str)
    elif mode == "chemtop":  # root's bar: Chemistry >= 25 card sets - the next 40 unused cards, appended (dedup vs stored)
        ch = "jee-chem-11-chemical-bonding-and-molecular-structure"
        M = db()["match_sets"]
        have = list(M.find({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}}, {"_id": 0}))
        seen_a = {lint_norm(x["anchor"]["text"]) for x in have}
        seen_f = {lint_norm(f["text"]) for x in have for f in x["fact_pool"]}
        seen_id = {x["set_id"] for x in have}
        r = build(ch, lo=CARDS[ch], hi=CARDS[ch] + 40, extra_others=[x["anchor"]["text"] for x in have])
        st, add = r["stats"], []
        for x in r["sets"]:
            if x["set_id"] in seen_id or lint_norm(x["anchor"]["text"]) in seen_a:
                st["reject"]["dup_vs_stored_anchor"] += 1
                continue
            x["fact_pool"] = [f for f in x["fact_pool"] if lint_norm(f["text"]) not in seen_f]
            if len(x["fact_pool"]) < 2:
                st["reject"]["under_2_after_dedup_vs_stored"] += 1
                continue
            x["source_quotes"] = [f["source_quote"] for f in x["fact_pool"]]
            add.append(x)
        add = gate_verified(add, st["verdicts"], [])
        if add and st["budget_skipped_batches"] == 0:
            M.insert_many([dict(x, built_at=datetime.now(timezone.utc).isoformat()) for x in add])
        st["appended"] = len(add)
        st["total_card_sets"] = M.count_documents({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}})
        res[ch + ":top"] = st
        prev = json.load(open(RUNF)) if os.path.exists(RUNF) else {}
        prev[ch + ":top"] = st
        json.dump(prev, open(RUNF, "w"), indent=1, ensure_ascii=False, default=str)
    json.dump(res, open(f"{OUT}/pilot2_{mode}.json", "w"), indent=1, ensure_ascii=False, default=str)
    return res


MANUAL = {"F⃗ₚₛₑᵤ₀ = −m a⃗fᵣₐₘₑ": "F⃗(pseudo) = −m a⃗(frame)",  # $0 glyph repair (no Unicode subscript d / o-vs-0), logged
          "R − fcart = (mₕ + mc)a": "R − fcart = (mh + mc)a",  # root 20 Dec: one subscript style (no Unicode c -> all plain lowercase)
          "Orbital Conservation": "Conservation of Orbitals in MO Formation"}  # root: rename only to the card's exact wording (its title)
DROP_SETS = {"md-wc-chem11-cbams-v3-064": "root 20 Dec: weak anchor 'Hybridisation Conditions', no better exact wording in the card"}
DROP_FACTS = {("md-wc-chem11-cbams-v3-081", "Condition: Vapor phase"): "root 20 Dec: low teaching value beside the anchor"}
REJECTS_EVER = f"{OUT}/verifier_rejects_run1.json"  # any-reject-wins across independent verifications


def verdicts() -> dict:
    run = json.load(open(RUNF)) if os.path.exists(RUNF) else {}
    out = {}
    for st in run.values():
        out.update(st.get("verdicts") or {})
    return out


def gate_verified(sets: list, V: dict, log: list) -> list:
    """Store gate (root 20 Dec): a fact tile ships only with q1/q2/q3 all true from the strong verifier UNDER ITS OWN SET's
    source card; a set below 2 verified facts goes. (Rules Q<->A sets are not model-made and are not gated here.)"""
    out = []
    for x in sets:
        fv = (V.get(x["set_id"][3:]) or {}).get("facts", {})
        pool = []
        for f in x["fact_pool"]:
            v = fv.get(f["text"])
            if v and all(v.get(q) for q in ("entailed", "this_anchor", "teaches")):
                pool.append(f)
            else:
                log.append({"set_id": x["set_id"], "text": f["text"], "why": "no verifier verdict under this set" if not v else "verifier said no"})
        if len(pool) < 2:
            log.append({"set_id": x["set_id"], "set_removed": True, "why": f"{len(pool)} verified facts"})
            continue
        x["fact_pool"], x["source_quotes"] = pool, [f["source_quote"] for f in pool]
        out.append(x)
    return out


def consolidate() -> dict:
    """$0 post-pass per chapter. (1) Sets whose anchors are the same (lint.akey) merge into the first. (2) An exact duplicate tile
    inside one set goes. (3) Look-alike tiles ACROSS sets (same text, the same text once a label naming the other set's anchor is
    stripped - "He₂: B.O. = 0" ~ "B.O. = 0" under "He₂ ..." - or token Jaccard >= 0.6) keep both tiles but put their sets under ONE
    lookalike_key, so the engine never seats them together (REQ-9021). Every change is logged."""
    import re as _re
    M, log, V = db()["match_sets"], {"merged": [], "facts_dropped": [], "linked": [], "manual": [], "gate": []}, verdicts()
    stop = set("a an the of is are in on to by for and or no not at as be".split())
    toks = lambda t: {w for w in _re.findall(r"[a-z0-9]+", lint.akey(t).replace("=", " ")) if w not in stop}  # noqa: E731
    for ch in CHAPTERS:
        sets = sorted(M.find({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}}, {"_id": 0}), key=lambda x: x["set_id"])
        rej = set((json.load(open(REJECTS_EVER)) if os.path.exists(REJECTS_EVER) else {}).get(ch, []))
        W = db()["witcards"]
        for x in list(sets):
            if x["set_id"] in DROP_SETS:
                log["manual"].append({"set_id": x["set_id"], "dropped_set": DROP_SETS[x["set_id"]]})
                sets.remove(x)
                continue
            new = MANUAL.get(x["anchor"]["text"])
            if new:
                card = W.find_one({"id": x["source_card_ids"][0]}, {"_id": 0}) or {}
                src = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "formula"))
                backed = new in src or lint.akey(new) == lint.akey(tex_to_unicode(str(card.get("formula") or "")))
                same_style = lint.akey(new) == lint.akey(x["anchor"]["text"])  # notation only: NFKC folds ₕ -> h, so the content is unchanged
                if not (backed or same_style) or not tilefit.fits(new):
                    log["manual"].append({"set_id": x["set_id"], "dropped_set": f"rename to {new!r} not source-backed or does not fit"})
                    sets.remove(x)
                    continue
                log["manual"].append({"set_id": x["set_id"], "from": x["anchor"]["text"], "to": new, "backing": "card wording" if backed else "notation only"})
                x["anchor"]["text"] = new
            before = len(x["fact_pool"])
            x["fact_pool"] = [f for f in x["fact_pool"] if (x["set_id"], f["text"]) not in DROP_FACTS and f["text"] not in rej]
            if len(x["fact_pool"]) != before:
                log["manual"].append({"set_id": x["set_id"], "dropped_facts": before - len(x["fact_pool"])})
        keep, by_a = [], {}
        for x in sets:
            k = lint.akey(x["anchor"]["text"])
            if k in by_a:
                base = by_a[k]
                have = {lint.akey(f["text"]) for f in base["fact_pool"]}
                add = [f for f in x["fact_pool"] if lint.akey(f["text"]) not in have][: 10 - len(base["fact_pool"])]
                base["fact_pool"] += add
                base["source_card_ids"] = sorted(set(base["source_card_ids"]) | set(x["source_card_ids"]))
                log["merged"].append({"into": base["set_id"], "from": x["set_id"], "anchor": x["anchor"]["text"], "facts_added": [f["text"] for f in add]})
                continue
            by_a[k] = x
            keep.append(x)
        for x in keep:
            seen, pool = set(), []
            for f in x["fact_pool"]:
                if lint.akey(f["text"]) in seen:
                    log["facts_dropped"].append({"set_id": x["set_id"], "text": f["text"], "why": "exact duplicate in the same set"})
                    continue
                seen.add(lint.akey(f["text"]))
                pool.append(f)
            x["fact_pool"], x["source_quotes"] = pool, [f["source_quote"] for f in pool]
        par = {x["set_id"]: x["set_id"] for x in keep}
        def root(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        by_key = collections.defaultdict(list)
        for x in keep:
            if x.get("lookalike_key"):
                by_key[x["lookalike_key"]].append(x["set_id"])
        for ids in by_key.values():
            for o in ids[1:]:
                par[root(o)] = root(ids[0])
        anc = {x["set_id"]: lint.akey(x["anchor"]["text"]) for x in keep}
        allf = [(x["set_id"], f["text"]) for x in keep for f in x["fact_pool"]]
        for i, (sa, ta) in enumerate(allf):
            for sb, tb in allf[i + 1:]:
                if sa == sb:
                    continue
                ka, kb = lint.akey(ta), lint.akey(tb)
                lab = lambda k, other: ":" in k and k.split(":", 1)[0] in anc[other] and k.split(":", 1)[1]  # noqa: E731
                A, B = toks(ta), toks(tb)
                why = ("same text" if ka == kb else "label variant" if (lab(ka, sb) == kb or lab(kb, sa) == ka) else
                       "near duplicate" if len(A & B) >= 2 and len(A & B) / max(1, len(A | B)) >= 0.6 else "")
                if why:
                    log["linked"].append({"a": f"{sa}: {ta}", "b": f"{sb}: {tb}", "why": why})
                    par[root(sb)] = root(sa)
        comp = collections.defaultdict(list)
        for x in keep:
            comp[root(x["set_id"])].append(x)
        for members in comp.values():
            if len(members) < 2:
                continue
            key = next((m["lookalike_key"] for m in members if m.get("lookalike_key")), None) or "lk-" + members[0]["set_id"][3:]
            for m in members:
                m["lookalike_key"] = key
        keep = gate_verified(keep, V, log["gate"])
        M.delete_many({"chapter_id": ch, "status": "pilot", "kind": {"$ne": "question"}})
        M.insert_many([dict(x, consolidated_at=datetime.now(timezone.utc).isoformat()) for x in keep])
        log[ch] = len(keep)
    json.dump(log, open(f"{OUT}/consolidate_v2.json", "w"), indent=1, ensure_ascii=False)
    return log


def lint_norm(t: str) -> str:
    return " ".join((t or "").split()).lower()


def report() -> dict:
    """$0: v2 report + sample_sheet_v2.md (15 sets per chapter: fact, L, type, quote, trap, verifier q1/q2/q3, lint)."""
    M = db()["match_sets"]
    run = json.load(open(RUNF)) if os.path.exists(RUNF) else {}
    rep = {"match_pilot2_spent": round(Run.spent_bucket(BUCKET), 4), "cap": CAP, "match_parent_spent": round(match_spent(), 4),
           "match_parent_cap": MATCH_PARENT_CAP, "chapters": {}}
    md = ["# Match W1 content pilot v2 - sample sheet (15 sets per chapter)", "",
          "Columns: tile · level · type · verbatim source quote · trap · verifier (q1 entailed / q2 this anchor / q3 teaches) · lint.", ""]
    for ch in CHAPTERS:
        st = run.get(ch, {})
        sets = list(M.find({"chapter_id": ch, "status": "pilot"}, {"_id": 0}).sort("set_id", 1))
        card_sets, qas = [x for x in sets if x["kind"] != "question"], [x for x in sets if x["kind"] == "question"]
        nf = [len(x["fact_pool"]) for x in card_sets]
        qa_lint = {x["set_id"]: lint.anchor_flags(x["anchor"]["text"]) + [g for f in x["fact_pool"] for g in lint.fact_flags(f["text"]) if g != "label_tile"] for x in qas}
        rep["chapters"][ch] = {"cards_used": st.get("cards"), "card_sets": len(card_sets), "qa_pairs": len(qas),
                               "facts_per_set_avg": round(sum(nf) / max(1, len(nf)), 2), "spent": st.get("spent"),
                               "usd_per_set": round((st.get("spent") or 0) / max(1, len(card_sets)), 4), "lint": st.get("lint"), "reject": st.get("reject"),
                               "level_reason_empty": sum(1 for x in sets if not (x.get("level_reason") or "").strip()),
                               "verifier_rejected_examples": (st.get("verifier_why") or [])[:15], "lint_examples": (st.get("lint_examples") or [])[:15],
                               "qa_lint_flags": {k: v for k, v in qa_lint.items() if v}}
        md += [f"## {ch}", "", f"lint: {json.dumps(st.get('lint'), ensure_ascii=False)}  ", f"rejects: {json.dumps(st.get('reject'), ensure_ascii=False)}", ""]
        top = run.get(ch + ":top") or {}
        verd = {**(st.get("verdicts") or {}), **(top.get("verdicts") or {})}
        if top:
            rep["chapters"][ch]["top_up"] = {k: top.get(k) for k in ("cards", "accepted_sets", "appended", "spent", "lint", "reject")}
            rep["chapters"][ch]["spent"] = round((st.get("spent") or 0) + (top.get("spent") or 0), 4)
            rep["chapters"][ch]["usd_per_set"] = round(rep["chapters"][ch]["spent"] / max(1, len(card_sets)), 4)
            md += [f"top-up (next 40 cards): appended {top.get('appended')} · lint {json.dumps(top.get('lint'), ensure_ascii=False)} · rejects {json.dumps(top.get('reject'), ensure_ascii=False)}", ""]
        for x in card_sets[:: max(1, len(card_sets) // 15)][:15]:
            v = verd.get((x.get("source_card_ids") or [""])[0], {}).get("facts", {})
            md += [f"### {x['anchor']['text']}  ·  L{x['level']}  ·  {x['kind']}  ·  `{x['set_id']}`", f"*why:* {x['anchor'].get('why', '')}  ",
                   f"*level reason:* {x.get('level_reason', '')}  ", f"*source:* {', '.join(x.get('source_card_ids') or [])}", "",
                   "| fact (tile) | L | type | source quote | trap | q1/q2/q3 | lint |", "|---|---|---|---|---|---|---|"]
            for f in x["fact_pool"]:
                tr = f"→ `{f['trap']['anchor_set_id']}`: {f['trap']['correction']}" if f.get("trap") else ""
                fv = v.get(f["text"], {})
                q = "/".join("✓" if fv.get(k) else "✗" for k in ("entailed", "this_anchor", "teaches")) if fv else "n/a"
                md.append(f"| {f['text']} | {f['level']} | {f['type']} | “{f['source_quote']}” | {tr} | {q} | {', '.join(lint.fact_flags(f['text'])) or 'clean'} |")
            md.append("")
    json.dump(rep, open(f"{OUT}/pilot2_report.json", "w"), indent=1, ensure_ascii=False, default=str)
    open(f"{OUT}/sample_sheet_v2.md", "w").write("\n".join(md))
    return rep


if __name__ == "__main__":
    out = report() if sys.argv[1] == "report" else consolidate() if sys.argv[1] == "consolidate" else main(sys.argv[1])
    print(json.dumps(out, ensure_ascii=False, default=str)[:3500])
