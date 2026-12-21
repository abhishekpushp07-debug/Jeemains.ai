"""Phase 90 (REQ-9017..9025, REQ-9039..9042): the Match W1 content pilot - anchors + levelled fact pools (+ traps) cut from the
live, non-hidden Wit Cards of 2 JEE chapters, and 10 question <-> answer pairs per chapter from served Rapid Fire questions.
Draft: Gemini 3 Flash. Strong verify: Gemini 3.1 Pro (every fact stated in / strictly entailed by its source and correct).
Code gates: verbatim source quote, tile fit (tilefit.py), numbers from the source, text gate, dedup, look-alikes.
Spend: bucket match-pilot ($1.50), preview-only, measured-cost guard, disk guard, canary first (projected cost must fit).
Writes ONLY the new collection match_sets.   python -m features.match.pilot canary | run | report"""
import json
import re
import sys
from datetime import datetime, timezone

from features.witcards.engine.approvals import check
from features.witcards.engine.core import MATCH_PARENT_CAP, CapReached, Run, db, match_spent
from features.witcards.engine.texfix import tex_to_unicode
from features.witcards.engine.textgate99 import LATEX_RE, chip_bad
from features.match import tilefit

CHAPTERS = {"jee-phy-11-laws-of-motion": "Physics", "jee-chem-11-chemical-bonding-and-molecular-structure": "Chemistry"}
FLASH, PRO = ("gemini", "gemini-3-flash-preview"), ("gemini", "gemini-3.1-pro-preview")
PRO_PARAMS = None  # canary 2 with thinking_level "low": $0.004/card but it passed the 2 facts default thinking rightly rejected -> default thinking (quality first)
CAP, BUCKET = 1.50, "match-pilot"
CARDS_PER_CHAPTER, DRAFT_BATCH, VERIFY_BATCH, QA_PER_CHAPTER = 35, 10, 6, 10  # 35: $0.0166/card (canary 1) inside $1.50
TYPES = {"unit", "dimension", "symbol", "condition", "consequence", "example", "value", "site", "product", "cause", "answer", "other"}
OUT = "/app/memory/product/phase90"
FIELDS = ("title", "gist", "core", "formula", "insight", "trap", "shortcut", "example")
norm = lambda s: re.sub(r"\s+", " ", (s or "")).strip().lower()  # noqa: E731
NUM = re.compile(r"\d+(?:\.\d+)?")


def _json(t):
    m = re.search(r"[\[{].*[\]}]", t or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:  # noqa: BLE001
        return None


def card_text(c: dict) -> dict:
    out = {f: str(c.get(f) or "") for f in FIELDS}
    if out["formula"]:
        out["formula"] = tex_to_unicode(out["formula"])
    return out


def cards(ch: str) -> list:
    W = db()["witcards"]
    cs = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}).sort("id", 1))
    # pilot sample: formula cards first (anchors), then the rest, to CARDS_PER_CHAPTER
    cs.sort(key=lambda c: (0 if c.get("formula") else 1, c["id"]))
    return cs[:CARDS_PER_CHAPTER]


DRAFT_RULES = """You cut verified study cards into a 2048-style tile game for JEE students. For EACH card make at most ONE set:
- anchor.text: the card's key formula in plain Unicode math (e.g. "F = ma", "Bond order = ½(Nb − Na)") or, if it has none, the
  concept name. At most 40 characters. anchor.why: one line (<=140 chars) on why it matters.
- fact_pool: 2-10 facts that belong ONLY to this anchor. Each fact:
  text: a SHORT tile (<= 34 characters, words of <= 12 letters where possible), crisp, no filler;
  peek: the full statement (<= 120 characters);
  type: one of unit|dimension|symbol|condition|consequence|example|value|site|product|cause|other;
  source_quote: an EXACT verbatim copy (5-25 words) of the card text that states it - copy, never paraphrase;
  level 1-100 + level_reason (one line): basics (unit, symbol, definition) 5-30; conditions, special cases 35-65;
  subtle limits / exceptions / traps 70-95; add ~10 for class-12 depth or a PYQ (asked_in) fact;
  trap (optional, ONLY when the card's own "trap" field names a look-alike this fact gets confused with):
  {"lookalike": "<that look-alike concept/formula, short>", "correction": "<= 100 chars: where it really belongs and why"}.
- Facts must be stated in or strictly entailed by THIS card. Never invent. No fact that is equally true of another common
  anchor of the chapter (e.g. "is a vector" alone). No duplicate facts.
- set level 1-100 + level_reason; kind: formula|concept|process|structure|value; lookalike_key: a short slug shared by sets that
  students confuse (or null).
Skip a card (return null for it) if it has no clean anchor or fewer than 2 grounded facts.
Return JSON: {"sets": [{"card_id": "...", "set": {...} | null}]}"""

VERIFY_RULES = """You are a strict JEE subject expert and fact-checker. For each set, check the anchor and EVERY fact against its
SOURCE CARD text only. A fact is ok only if ALL hold: (1) stated in or strictly entailed by the source card (no outside facts,
no generalisation beyond it), (2) scientifically correct, (3) the tile text reads clearly and unambiguously on its own next to the
anchor, (4) it could not equally belong to any OTHER anchor listed under OTHER ANCHORS. Also check each trap correction the same
way (correct + grounded). Return JSON: {"verdicts": [{"set": "<card_id>", "anchor_ok": bool, "facts": [{"i": <index>, "ok": bool,
"why": "<= 12 words"}], "trap_ok": [{"i": <index>, "ok": bool}]}]}"""


def gate_fact(f: dict, src: str) -> str:
    t = f.get("text") or ""
    if not t or len(t) > 60:
        return "text_missing_or_long"
    if not tilefit.fits(t):
        return "tile_fit"
    if LATEX_RE.search(t) or chip_bad(t):
        return "text_gate"
    q = norm(f.get("source_quote"))
    if len(q) < 8 or q not in norm(src):
        return "quote_not_verbatim"
    if any(n not in src for n in NUM.findall(t)):
        return "number_not_in_source"
    if (f.get("type") or "other") not in TYPES:
        f["type"] = "other"
    lv = f.get("level")
    if not isinstance(lv, (int, float)) or not 1 <= lv <= 100:
        return "level"
    return ""


def draft(run: Run, ch: str, batch: list, stats: dict) -> list:
    payload = [{"card_id": c["id"], **card_text(c), "asked_in": len(c.get("asked_in") or []), "beyond_ncert": bool(c.get("beyond_ncert")),
                "class": 12 if "-12-" in ch else 11} for c in batch]
    r = _json(run.ai("text", *FLASH, "Reply with JSON only.", DRAFT_RULES + "\n\nCARDS:\n" + json.dumps(payload, ensure_ascii=False), est=0.02))
    out = []
    by = {c["id"]: c for c in batch}
    for item in (r or {}).get("sets") or []:
        c, st = by.get(item.get("card_id")), item.get("set")
        if not c or not st:
            stats["skipped_by_model"] += 1
            continue
        src = " ".join(card_text(c).values())
        a = st.get("anchor") or {}
        if not a.get("text") or not tilefit.fits(a["text"]):
            stats["reject"]["anchor_fit_or_missing"] += 1
            continue
        pool = []
        for f in st.get("fact_pool") or []:
            why = gate_fact(f, src)
            if why:
                stats["reject"][why] = stats["reject"].get(why, 0) + 1
                continue
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_facts_after_gates"] += 1
            continue
        out.append({"card": c, "set": {**st, "fact_pool": pool[:10]}})
    return out


def verify(run: Run, items: list, others: list, stats: dict) -> list:
    body = [{"set": it["card"]["id"], "source_card": card_text(it["card"]), "anchor": it["set"]["anchor"]["text"],
             "facts": [{"i": i, "text": f["text"], "peek": f.get("peek"), **({"trap_correction": f["trap"]["correction"]} if f.get("trap") else {})}
                       for i, f in enumerate(it["set"]["fact_pool"])]} for it in items]
    r = _json(run.ai("text", *PRO, "Reply with JSON only.", VERIFY_RULES + "\n\nOTHER ANCHORS: " + json.dumps(others, ensure_ascii=False)
                     + "\n\nSETS:\n" + json.dumps(body, ensure_ascii=False), est=0.05, params=PRO_PARAMS))
    vs = {v.get("set"): v for v in (r or {}).get("verdicts") or []}
    kept = []
    for it in items:
        v = vs.get(it["card"]["id"])
        if not v:
            stats["reject"]["no_verdict"] += 1
            continue
        if not v.get("anchor_ok"):
            stats["reject"]["verifier_anchor"] += 1
            continue
        ok = {x.get("i") for x in v.get("facts") or [] if x.get("ok")}
        bad_trap = {x.get("i") for x in v.get("trap_ok") or [] if not x.get("ok")}
        pool = []
        for i, f in enumerate(it["set"]["fact_pool"]):
            if i not in ok:
                stats["reject"]["verifier_fact"] += 1
                stats["verifier_why"].append(f"{f['text']}: " + next((x.get("why") or "" for x in v.get("facts") or [] if x.get("i") == i), ""))
                continue
            if i in bad_trap:
                f.pop("trap", None)
                stats["traps_dropped_by_verifier"] += 1
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_facts_after_verify"] += 1
            continue
        it["set"]["fact_pool"] = pool
        kept.append(it)
    return kept


def finish(ch: str, kept: list, stats: dict) -> list:
    """Dedup + look-alikes + trap resolution + the stored shape (schema v0)."""
    sets, seen_anchor, seen_fact = [], set(), {}
    for it in kept:
        st, c = it["set"], it["card"]
        ak = norm(st["anchor"]["text"])
        if ak in seen_anchor:
            stats["reject"]["dup_anchor"] += 1
            continue
        seen_anchor.add(ak)
        pool = []
        for f in st["fact_pool"]:
            k = norm(f["text"])
            if k in seen_fact:  # REQ-9021: a fact text that could sit under two anchors -> the later copy goes
                stats["reject"]["dup_fact_text"] += 1
                continue
            seen_fact[k] = c["id"]
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_after_dedup"] += 1
            continue
        sid = f"md-{c['id']}"
        sets.append({"set_id": sid, "chapter_id": ch, "subject": CHAPTERS[ch], "exams": c.get("exams") or ["JEE"],
                     "kind": st.get("kind") if st.get("kind") in ("formula", "concept", "process", "structure", "value") else "concept",
                     "anchor": {"text": st["anchor"]["text"], "level": int(st.get("level") or 30), "why": (st["anchor"].get("why") or "")[:140]},
                     "level": int(st.get("level") or 30), "level_reason": st.get("level_reason") or "",
                     "fact_pool": [{"fact_id": f"{sid}.f{i + 1}", "text": f["text"], "peek": (f.get("peek") or "")[:120], "level": int(f["level"]),
                                    "level_reason": f.get("level_reason") or "", "type": f.get("type") or "other", "source_quote": f["source_quote"],
                                    **({"_trap": f["trap"]} if f.get("trap") else {})} for i, f in enumerate(pool)],
                     "lookalike_key": st.get("lookalike_key") or None, "source_card_ids": [c["id"]],
                     "source_quotes": [f["source_quote"] for f in pool], "status": "pilot", "version": 0})
    # traps: resolve the named look-alike to another set's anchor in the chapter (token overlap); unresolved -> dropped
    toks = lambda s: set(re.findall(r"[a-zα-ω0-9]+", norm(s)))  # noqa: E731
    for s in sets:
        for f in s["fact_pool"]:
            t = f.pop("_trap", None)
            if not t:
                continue
            best = max(((len(toks(t.get("lookalike")) & toks(o["anchor"]["text"])) / max(1, len(toks(o["anchor"]["text"]))), o["set_id"])
                        for o in sets if o["set_id"] != s["set_id"]), default=(0, None))
            if best[0] >= 0.5 and f["level"] >= 30:
                f["trap"] = {"anchor_set_id": best[1], "correction": (t.get("correction") or "")[:100]}
                stats["traps"] += 1
            else:
                stats["traps_unresolved"] += 1
    return sets


QA_RULES = """Shorten each multiple-choice question into a 2-tile pair for a tile game: "q" = the question as a tile (<= 60 chars, keep its
meaning exactly), "a" = the correct option as a tile (<= 34 chars, the SAME answer, never another option). Also "peek_q" (<= 120 chars, the
full question), "level" 1-100 + "level_reason". Skip (null) a question that needs its options to make sense or has no short answer.
Return JSON: {"pairs": [{"qid": "...", "pair": {...} | null}]}"""
QA_VERIFY = """For each pair check against the ORIGINAL question, options, correct answer and explanation: the short question means the same,
"a" is exactly the correct answer, and the pair is correct. Return JSON: {"verdicts": [{"qid": "...", "ok": bool, "why": "<= 12 words"}]}"""


def qa(run: Run, ch: str, stats: dict) -> list:
    C = db()["content_cards"]
    qs = [q for q in C.find({"wc.served": True, "wc.links": ch, "verified": 1}, {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "formula": 1})
          if not q.get("formula") and len(q.get("prompt") or "") <= 110 and isinstance(q.get("answer"), int) and len(str((q.get("options") or [""])[q["answer"]] if q.get("options") else "")) <= 40]
    qs.sort(key=lambda q: q["id"])
    qs = qs[:24]
    body = [{"qid": q["id"], "question": q["prompt"], "options": q["options"], "correct": q["options"][q["answer"]], "explain": q.get("explain")} for q in qs]
    r = _json(run.ai("text", *FLASH, "Reply with JSON only.", QA_RULES + "\n\nQUESTIONS:\n" + json.dumps(body, ensure_ascii=False), est=0.02))
    pairs = [p for p in (r or {}).get("pairs") or [] if p.get("pair") and tilefit.fits(p["pair"].get("q") or "") and tilefit.fits(p["pair"].get("a") or "")]
    stats["qa_drafted"] = len(pairs)
    byq = {q["qid"]: q for q in body}
    v = _json(run.ai("text", *PRO, "Reply with JSON only.", QA_VERIFY + "\n\nPAIRS:\n" + json.dumps([{**byq[p["qid"]], "short_q": p["pair"]["q"], "short_a": p["pair"]["a"]}
                                                                                                     for p in pairs if p["qid"] in byq], ensure_ascii=False), est=0.05, params=PRO_PARAMS))
    ok = {x.get("qid") for x in (v or {}).get("verdicts") or [] if x.get("ok")}
    out = []
    for p in pairs:
        if p["qid"] not in ok or len(out) >= QA_PER_CHAPTER:
            continue
        q, pr = byq[p["qid"]], p["pair"]
        sid = f"mq-{p['qid'][:12]}"
        lv = int(pr.get("level") or 30)
        out.append({"set_id": sid, "chapter_id": ch, "subject": CHAPTERS[ch], "exams": ["JEE"], "kind": "question",
                    "anchor": {"text": pr["q"], "level": lv, "why": (pr.get("peek_q") or q["question"])[:140]}, "level": lv, "level_reason": pr.get("level_reason") or "",
                    "fact_pool": [{"fact_id": f"{sid}.a", "text": pr["a"], "peek": q["correct"][:120], "level": lv, "level_reason": pr.get("level_reason") or "",
                                   "type": "answer", "source_quote": q["correct"]}],
                    "lookalike_key": None, "source_card_ids": [], "source_question_ids": [p["qid"]], "source_quotes": [q["question"], q["correct"]],
                    "status": "pilot", "version": 0})
    stats["qa_accepted"] = len(out)
    return out


def qa_rules(ch: str) -> list:
    """$0 (owner: rules / code wherever a model is not needed): question <-> answer pairs straight from served, verified Rapid
    Fire questions whose own prompt and correct option already fit a 5x5 tile - no rewrite, so nothing to verify beyond the source."""
    C = db()["content_cards"]
    out = []
    for q in C.find({"wc.served": True, "wc.links": ch, "verified": 1}, {"_id": 0}).sort("id", 1):
        if q.get("formula") or not isinstance(q.get("answer"), int) or not q.get("options"):
            continue
        p, a = (q.get("prompt") or "").strip(), str(q["options"][q["answer"]]).strip()
        if not (tilefit.fits(p) and tilefit.fits(a)) or re.search(r"all of|none of|both|above", a, re.I):
            continue
        pyq = bool(re.search(r"JEE|NEET|PYQ", str(q.get("source_label") or ""), re.I))
        lv = 40 if pyq else 25
        sid = f"mq-{q['id'][:14]}"
        out.append({"set_id": sid, "chapter_id": ch, "subject": CHAPTERS[ch], "exams": ["JEE"], "kind": "question",
                    "anchor": {"text": p, "level": lv, "why": (q.get("explain") or "")[:140]}, "level": lv,
                    "level_reason": "served Rapid Fire question" + (" asked in an exam" if pyq else ", recall basics"),
                    "fact_pool": [{"fact_id": f"{sid}.a", "text": a, "peek": a[:120], "level": lv, "level_reason": "the question's correct option",
                                   "type": "answer", "source_quote": a}],
                    "lookalike_key": None, "source_card_ids": [], "source_question_ids": [q["id"]], "source_quotes": [p, a], "status": "pilot", "version": 0})
        if len(out) >= QA_PER_CHAPTER:
            break
    return out


def build(ch: str, canary: bool = False) -> dict:
    run = Run(f"match:{ch}", CAP, BUCKET)  # own ledger label: the chapter cap counts only Match pilot spend
    stats = {"chapter": ch, "cards": 0, "drafted_sets": 0, "verified_sets": 0, "skipped_by_model": 0, "traps": 0, "traps_unresolved": 0,
             "traps_dropped_by_verifier": 0, "verifier_why": [],
             "reject": {k: 0 for k in ("anchor_fit_or_missing", "under_2_facts_after_gates", "no_verdict", "verifier_anchor", "verifier_fact",
                                       "under_2_facts_after_verify", "dup_anchor", "dup_fact_text", "under_2_after_dedup")}}
    u0 = Run.spent_bucket(BUCKET)
    cs = cards(ch)[: DRAFT_BATCH if canary else None]
    stats["cards"] = len(cs)
    drafted = []
    stats["budget_skipped_batches"] = 0
    for i in range(0, len(cs), DRAFT_BATCH):
        try:
            drafted += draft(run, ch, cs[i:i + DRAFT_BATCH], stats)
        except CapReached:  # the cap refuses an uncached call: skip that batch, keep what is cached / done
            stats["budget_skipped_batches"] += 1
    stats["drafted_sets"] = len(drafted)
    others = [d["set"]["anchor"]["text"] for d in drafted]
    kept = []
    for i in range(0, len(drafted), VERIFY_BATCH):
        try:
            kept += verify(run, drafted[i:i + VERIFY_BATCH], others, stats)
        except CapReached:  # unverified sets are never stored
            stats["budget_skipped_batches"] += 1
            stats["reject"]["unverified_budget"] = stats["reject"].get("unverified_budget", 0) + len(drafted[i:i + VERIFY_BATCH])
    stats["verified_sets"] = len(kept)
    sets = finish(ch, kept, stats)
    if not canary:
        try:
            sets += qa(run, ch, stats)
        except CapReached:
            stats["qa_skipped_budget"] = True
        M = db()["match_sets"]
        M.delete_many({"chapter_id": ch, "status": "pilot"})
        if sets:
            M.insert_many([dict(s, built_at=datetime.now(timezone.utc).isoformat()) for s in sets])
    stats["accepted_sets"] = len(sets)
    stats["spent"] = round(Run.spent_bucket(BUCKET) - u0, 4)
    return {"stats": stats, "sets": sets}


def main(mode: str):
    if mode != "qa0":
        check("match-pilot-" + mode, BUCKET, CAP)
    res = {}
    if mode == "canary":
        r = build("jee-phy-11-laws-of-motion", canary=True)
        st = r["stats"]
        per_card = st["spent"] / max(1, st["cards"])
        proj = per_card * sum(min(CARDS_PER_CHAPTER, len(cards(c))) for c in CHAPTERS) + 0.12  # + Q<->A
        res = {"canary": st, "cost_per_card": round(per_card, 5), "projected_total": round(proj, 3), "fits_cap": proj + st["spent"] <= CAP}
    elif mode == "chem":  # rerun Chemistry from the cache after the cap stop (no new spend: uncached calls are refused)
        for ch in CHAPTERS:
            res[ch] = build(ch)["stats"]
        prev = json.load(open(f"{OUT}/pilot_run.json")) if __import__("os").path.exists(f"{OUT}/pilot_run.json") else {}
        json.dump({**prev, **res}, open(f"{OUT}/pilot_run.json", "w"), indent=1, ensure_ascii=False, default=str)
    elif mode == "qa0":
        M = db()["match_sets"]
        for ch in CHAPTERS:
            qs = qa_rules(ch)
            M.delete_many({"chapter_id": ch, "status": "pilot", "kind": "question"})
            if qs:
                M.insert_many([dict(x, built_at=datetime.now(timezone.utc).isoformat()) for x in qs])
            res[ch] = {"qa_rules": len(qs)}
        prev = json.load(open(f"{OUT}/pilot_run.json"))
        for ch in CHAPTERS:
            prev[ch].update(qa_accepted=res[ch]["qa_rules"], qa_method="rules, $0 (served verified Rapid Fire prompt + correct option, unchanged)")
        json.dump(prev, open(f"{OUT}/pilot_run.json", "w"), indent=1, ensure_ascii=False, default=str)
    elif mode == "run":
        left = CAP - Run.spent_bucket(BUCKET)
        assert left > 0.3, f"match-pilot left ${left:.3f}"
        for ch in CHAPTERS:
            res[ch] = build(ch)["stats"]
    json.dump(res, open(f"{OUT}/pilot_{mode}.json", "w"), indent=1, ensure_ascii=False, default=str)
    return res


def report() -> dict:
    """$0: the pilot report (yield, facts/set, rejection reasons, $/set, level spread) + the 30-set sample sheet."""
    import collections
    M = db()["match_sets"]
    run = json.load(open(f"{OUT}/pilot_run.json")) if __import__("os").path.exists(f"{OUT}/pilot_run.json") else {}
    spent = round(Run.spent_bucket(BUCKET), 4)
    rep = {"spent_total_bucket": spent, "cap": CAP, "match_parent_spent": round(match_spent(), 4), "match_parent_cap": MATCH_PARENT_CAP, "chapters": {}}
    md = ["# Match W1 content pilot - sample sheet (15 sets per chapter, source quotes beside each fact)", ""]
    for ch in CHAPTERS:
        sets = list(M.find({"chapter_id": ch, "status": "pilot"}, {"_id": 0}).sort("set_id", 1))
        st = run.get(ch, {})
        card_sets = [x for x in sets if x["kind"] != "question"]
        nf = [len(x["fact_pool"]) for x in card_sets]
        lv = collections.Counter(min(9, x["level"] // 10) * 10 for x in sets)
        flv = collections.Counter(min(9, f["level"] // 10) * 10 for x in card_sets for f in x["fact_pool"])
        rep["chapters"][ch] = {"cards_used": st.get("cards"), "sets_accepted": len(card_sets), "qa_pairs": sum(1 for x in sets if x["kind"] == "question"),
                               "yield_sets_per_card": round(len(card_sets) / max(1, st.get("cards") or 1), 2), "facts_per_set_avg": round(sum(nf) / max(1, len(nf)), 2),
                               "facts_per_set_min_max": [min(nf or [0]), max(nf or [0])], "traps": sum(1 for x in card_sets for f in x["fact_pool"] if f.get("trap")),
                               "rejections": st.get("reject"), "verifier_rejected_examples": (st.get("verifier_why") or [])[:12],
                               "spent": st.get("spent"), "usd_per_set": round((st.get("spent") or 0) / max(1, len(sets)), 4),
                               "set_level_spread": dict(sorted(lv.items())), "fact_level_spread": dict(sorted(flv.items())),
                               "qa_drafted": st.get("qa_drafted"), "qa_accepted": st.get("qa_accepted")}
        md += [f"## {ch}", ""]
        pick = card_sets[:: max(1, len(card_sets) // 13)][:13] + [x for x in sets if x["kind"] == "question"][:2]
        for x in pick[:15]:
            md += [f"### {x['anchor']['text']}  ·  L{x['level']}  ·  {x['kind']}  ·  `{x['set_id']}`", f"*why:* {x['anchor'].get('why', '')}  ",
                   f"*level reason:* {x.get('level_reason', '')}  ", f"*source:* {', '.join(x.get('source_card_ids') or x.get('source_question_ids') or [])}", "",
                   "| fact (tile) | L | type | source quote | trap |", "|---|---|---|---|---|"]
            for f in x["fact_pool"]:
                tr = f"→ `{f['trap']['anchor_set_id']}`: {f['trap']['correction']}" if f.get("trap") else ""
                md.append(f"| {f['text']} | {f['level']} | {f['type']} | “{f['source_quote']}” | {tr} |")
            md.append("")
    json.dump(rep, open(f"{OUT}/pilot_report.json", "w"), indent=1, ensure_ascii=False)
    open(f"{OUT}/sample_sheet.md", "w").write("\n".join(md))
    return rep


if __name__ == "__main__":
    if sys.argv[1] == "report":
        print(json.dumps(report(), ensure_ascii=False, default=str)[:3000])
        sys.exit(0)
    print(json.dumps(main(sys.argv[1]), ensure_ascii=False, default=str)[:3000])
