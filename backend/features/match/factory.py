"""Phase 92 (Match W3): content factory v1 - live cards -> clusters -> writer (Flash) -> $0 gates -> traps (card + Rapid Fire
distractors) -> strong verifier (Pro, verdicts stored) -> ambiguity detector -> schema v1 -> phase 91 importer + countgate.
Offline builder (like pilot*.py): bucket match-jee-phy ($12), every call cached by content key. Design: phase92/design_memo.md.
    python -m features.match.factory estimate CH[,CH..]
    python -m features.match.factory run CH[,CH..] --budget USD [--dry]      (dry = build + verify, store nothing)
    python -m features.match.factory lane PLAN.json                           (supervised wc_matchfac: {"batch", "budget"}; held_exit at checkpoints)
    python -m features.match.factory sheet CH"""
import collections
import json
import os
import re
import sys
import time

from features.match import importer, lint, tilefit
from features.match.pilot import FLASH, NUM, PRO, PRO_PARAMS, _json, card_text, norm
from features.match.pilot2 import DRAFT_RULES, VERIFY_RULES, lint_set
from features.match.router import learned_line
from features.match.store import SETS, now, sync_db
from features.witcards.engine.approvals import check
from features.witcards.engine.core import CapReached, Run

BUCKET, CAP = "match-jee-phy", 21.0
OUT = "/app/memory/product/phase92"
CKPT = f"{OUT}/fac"
PER_CARD = float(os.environ.get("MATCHFAC_PER_CARD", "0.0068"))  # pilot2 Physics 0.2954/55 = 0.0054 x 1.25 margin; the canary replaces it
DRAFT_CARDS, VERIFY_BATCH, CLUSTER_MAX, QA_MAX = 10, 6, 4, 8
BATCHES = {
    "phy11a": ["jee-phy-11-units-and-measurement", "jee-phy-11-motion-in-a-straight-line", "jee-phy-11-motion-in-a-plane", "jee-phy-11-laws-of-motion",
               "jee-phy-11-work-energy-and-power", "jee-phy-11-system-of-particles-and-rotational-motion", "jee-phy-11-gravitation"],
}
BATCHES["phy11b"] = ["jee-phy-11-mechanical-properties-of-solids", "jee-phy-11-mechanical-properties-of-fluids", "jee-phy-11-thermal-properties-of-matter",
                      "jee-phy-11-thermodynamics", "jee-phy-11-kinetic-theory", "jee-phy-11-oscillations", "jee-phy-11-waves"]
BATCHES["phy12a"] = ["jee-phy-12-electric-charges-and-fields", "jee-phy-12-electrostatic-potential-and-capacitance", "jee-phy-12-current-electricity",
                      "jee-phy-12-moving-charges-and-magnetism", "jee-phy-12-magnetism-and-matter", "jee-phy-12-electromagnetic-induction", "jee-phy-12-alternating-current"]
BATCHES["phy12b"] = ["jee-phy-12-electromagnetic-waves", "jee-phy-12-ray-optics-and-optical-instruments", "jee-phy-12-wave-optics", "jee-phy-12-dual-nature-of-radiation-and-matter",
                      "jee-phy-12-atoms", "jee-phy-12-nuclei", "jee-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits", "jee-phy-12-experimental-skills"]
BATCHES["canary"] = BATCHES["phy11a"][:3]
BATCHES["q0probe"] = ["jee-phy-11-motion-in-a-plane"]
BATCHES["all"] = BATCHES["phy11a"] + BATCHES["phy11b"] + BATCHES["phy12a"] + BATCHES["phy12b"]
TOK = re.compile(r"[a-zα-ω0-9]+")
STOP = set("the a an of in on to and or is are for by with as at its it be from that this which their".split())

FAC_RULES = (DRAFT_RULES
             .replace("For EACH card make at most ONE set.", "Cards come in CLUSTERS of 1-4 related cards. For EACH CLUSTER make at most ONE set (one concept, one anchor).")
             .replace("text: <= 34 characters;", "text: <= 30 characters (HARD LIMIT - count; shorter wins);")
             .replace("FACT TILES (fact_pool, 2-10):", "FACT TILES (fact_pool, 2-10; use every card of the cluster that adds a true fact):")
             .replace("source_quote: an EXACT verbatim copy", "source_card_id: the card_id whose text holds the quote; source_quote: an EXACT verbatim copy")
             .replace("Skip a card (null)", "LEVELS ARE HONEST: never give a level above what the card's own depth supports (no stretching to fill a band).\nSkip a cluster (null)")
             .replace('Return JSON: {"sets": [{"card_id": "...", "set": {...} | null}]}', 'Return JSON: {"sets": [{"cluster": "<cluster id>", "set": {...} | null}]}'))
FAC_RULES += """

TILE CHECK (a machine gate drops every tile that fails it - do not waste a tile):
- Every fact tile is a COMPLETE STATEMENT: it contains a symbol or number (=, ∝, <, >, →, :, digits, Greek, ², ₀) or a relation verb
  (is, are, has, gives, equals, depends, defines, varies, remains, needs, produces, conserves ...). A noun phrase alone is dropped.
  BAD (label): "Force in dyne", "Energy in erg", "Larger unit, smaller n", "Base ∪ Derived units".
  GOOD: "1 dyne = 10⁻⁵ N", "1 erg = 10⁻⁷ J", "Larger unit → smaller n", "h fixes the kilogram".
- <= 30 characters, counted with spaces. If the fact cannot be said in 30 characters, skip it.
- Prefer 3-6 facts per set when the cluster's cards hold them; every fact quotes its own card verbatim.
- GLYPHS: subscripts only ₀-₉ ₊₋₌₍₎ ₐₑₒₓₔₕₖₗₘₙₚₛₜ ᵢⱼᵣᵤᵥ; superscripts only ⁰-⁹ ⁺⁻ⁿ; vectors with U+20D7 (a⃗); hats î ĵ k̂. Any other
  subscript is written as a plain lowercase letter in EVERY symbol of that tile (ac, Fc, vx, vy). No letter exponents (lˣ): skip.
- No abbreviations or truncation dots ("const.", "approx.", "resist."): write the word out or skip the tile. No tile ends in "."
- No derivation steps: a tile that only rearranges or substitutes into the anchor formula ("a = (ωR)²/R") teaches nothing; skip it."""
FLASH_PARAMS = {"max_tokens": 12000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}  # writer only: the Pro verifier keeps default thinking
FAC_VERIFY = (VERIFY_RULES
              .replace("Also check each trap correction (correct + grounded).",
                       'For each fact with a TRAP (a look-alike anchor it is confused with) answer: "false_of_lookalike" - is the tile FALSE / not true of'
                       ' that look-alike anchor (a trap is only fair if the fact is true of exactly one of the two)? and "correction_ok" - is the'
                       " correction line correct and grounded?")
              .replace('"trap_ok": [{"i": <index>, "ok": bool}]', '"trap_ok": [{"i": <index>, "false_of_lookalike": bool, "correction_ok": bool}]')
              .replace('"teaches": bool,', '"teaches": bool, "correct": bool,')
              .replace("Return JSON:", "q3 teaches is NO for a pure algebra restatement / rearrangement / substitution step of the anchor.\n"
                       'q0 "correct": is the fact CORRECT as standard NCERT/JEE physics, independent of the card wording (NO if true only of the card'
                       " sentence but misleading in general, e.g. a needless condition)? q0 applies to trap facts and corrections too.\nReturn JSON:", 1)
              .replace("]}]}", ']}], "questions": [{"q": "<id>", "stem_ok": bool}]}')
              + "\nQUESTIONS (if given): for each trimmed stem answer stem_ok - does the trimmed stem still have exactly the given answer, with no other option fitting?")
FAC_VERIFY_Q = "correct"


# ---------------------------------------------------------------------------------------------------------------- sources
def live_cards(db, ch: str) -> list:
    return list(db["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}).sort("id", 1))


def used_cards(db, ch: str) -> set:
    """Cards already serving a NON-factory set (the W1 pilot sets keep theirs, REQ-9220); factory reruns re-read their own cards."""
    return {c for x in db[SETS].find({"chapter_id": ch, "status": "published", "owner": {"$ne": "mf"}}, {"source_card_ids": 1}) for c in x.get("source_card_ids") or []}


def _toks(c: dict) -> set:
    t = card_text(c)
    return {w for w in TOK.findall(norm(" ".join([t["title"], t["formula"], (t["gist"] or "").split(".")[0]]))) if w not in STOP and len(w) > 1}


def clusters(cards: list) -> list:
    """$0, deterministic (REQ-9201): greedy agglomeration by token Jaccard >= 0.34, <= CLUSTER_MAX cards, stable id order."""
    toks = {c["id"]: _toks(c) for c in cards}
    out, left = [], list(cards)
    while left:
        seed = left.pop(0)
        cl, ts = [seed], set(toks[seed["id"]])
        for c in list(left):
            if len(cl) >= CLUSTER_MAX:
                break
            t = toks[c["id"]]
            if t and ts and len(t & ts) / len(t | ts) >= 0.34:
                cl.append(c)
                ts |= t
                left.remove(c)
        out.append(cl)
    return out


# ---------------------------------------------------------------------------------------------------------------- writer + gates
def gate_fact(f: dict, by_card: dict) -> str:
    t = f.get("text") or ""
    c = by_card.get(f.get("source_card_id"))
    if not c:  # $0 repair: the writer dropped / mangled the id -> the ONE cluster card that holds the quote verbatim
        q = norm(f.get("source_quote"))
        hold = [x for x in by_card.values() if len(q) >= 8 and q in norm(" ".join(card_text(x).values()))]
        if len(hold) != 1:
            return "no_source_card"
        c = hold[0]
        f["source_card_id"] = c["id"]
    src = " ".join(card_text(c).values())
    if not t or len(t) > 60:
        return "text_missing_or_long"
    if not tilefit.fits(t):
        return "tile_fit"
    q = norm(f.get("source_quote"))
    if len(q) < 8 or q not in norm(src):
        return "quote_not_verbatim"
    if any(n not in src for n in NUM.findall(t)):
        return "number_not_in_source"
    lv = f.get("level")
    if not isinstance(lv, (int, float)) or not 1 <= lv <= 100:
        return "level"
    return ""


REPAIR, SUFFIX = False, ""  # root 21 Dec: coverage repair pocket - only uncovered cards, add-only, its own checkpoints
REPAIR_NOTE = ("\n- REPAIR PASS: these cards have no Match set yet. Write sets only from them; every rule above still applies (a card that"
               " cannot carry a set honestly is skipped).")
FIT_QUEUE = "/app/memory/product/phase92/fit_queue.json"  # root 21 Dec: tiles dropped by the stricter fit gate - rewrite from the same quote
REWRITE = ""
FIRST_REPAIR = ["jee-phy-11-gravitation", "jee-phy-11-work-energy-and-power", "jee-phy-11-thermodynamics"]


def draft(run: Run, ch: str, batch: list, stats: dict, rules: str | None = None, subject: str | None = None, params: dict | None = None) -> list:
    """batch: list of clusters. One Flash call; $0 lint + gates on the answer. phase 93: rules / subject (notation canon) for factory v2."""
    payload = [{"cluster": f"c{i}", "cards": [{"card_id": c["id"], **card_text(c), "asked_in": len(c.get("asked_in") or []), "beyond_ncert": bool(c.get("beyond_ncert"))}
                                              for c in cl], "class": 12 if "-12-" in ch else 11} for i, cl in enumerate(batch)]
    r = _json(run.ai("text", *FLASH, "Reply with JSON only.", (rules or FAC_RULES) + (REPAIR_NOTE + REWRITE if REPAIR else "") + "\n\nCLUSTERS:\n" + json.dumps(payload, ensure_ascii=False), est=0.02, params=params or FLASH_PARAMS))
    out, answered = [], set()
    for item in (r or {}).get("sets") or []:
        m = re.fullmatch(r"c(\d+)", str(item.get("cluster") or ""))
        st = item.get("set")
        if m:
            answered.add(int(m.group(1)))
        if not m or int(m.group(1)) >= len(batch) or not st:
            stats["skipped_by_model"] += 1
            if m and int(m.group(1)) < len(batch) and "writer_skips" in stats:  # phase 93: the writer's own skip reason, per card
                stats["writer_skips"].append({"card": batch[int(m.group(1))][0]["id"], "why": str(item.get("skip") or "")[:60]})
            continue
        cl = batch[int(m.group(1))]
        def g(x):  # writer shape: str or dict; $0 notation repair (glyphs, dots, brackets) - the verifier sees the repaired text
            t = x.get("text") or "" if isinstance(x, dict) else str(x)
            n, words, _ = lint.notation(lint.subject_fix(t, subject) if subject else t)
            stats["notation"]["changed"] += n != t
            if words:
                stats["reject"]["plain_word"] += 1
                return None
            return {**x, "text": n} if isinstance(x, dict) else n
        at0 = st.get("anchor") or ""
        st["anchor"] = g(at0)
        st["fact_pool"] = [y for y in (g(f) for f in st.get("fact_pool") or []) if y is not None]
        at = (st["anchor"] or {}).get("text", "") if isinstance(st["anchor"], dict) else (st["anchor"] or "")
        if not at or [k for k in lint.fact_flags(at) if k in ("unsafe_glyph", "mixed_subscript")]:
            stats["reject"]["anchor_glyph"] += 1
            stats["verifier_why"].append(f"ANCHOR-GLYPH {at}")
            continue
        st = lint_set(st, stats)
        if not st:
            continue
        if not tilefit.fits(st["anchor"]["text"]):
            stats["reject"]["anchor_fit"] += 1
            continue
        by_card, pool = {c["id"]: c for c in cl}, []
        for f in st["fact_pool"]:
            why = gate_fact(f, by_card)
            if why:
                stats["reject"][why] += 1
                continue
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_after_gates"] += 1
            continue
        out.append({"cluster": cl, "set": {**st, "fact_pool": pool[:10]}})
    if "writer_skips" in stats:  # phase 93: clusters the writer left out entirely
        stats["writer_skips"] += [{"card": batch[i][0]["id"], "why": "omitted"} for i in range(len(batch)) if i not in answered]
    return out


# ---------------------------------------------------------------------------------------------------------------- traps
def _overlap(a: str, b: str) -> float:
    ta, tb = set(TOK.findall(norm(a))), set(TOK.findall(norm(b)))
    return len(ta & tb) / max(1, len(tb))


TRAP_RULES = """You see a chapter's Match anchors (id: text) and its fact tiles at level >= 31. Propose TRAPS: a fact that students commonly
pin on ANOTHER anchor of this list. Name that look-alike anchor by its id from the list, and give a correction (<= 100 characters)
that says why the fact belongs to its own anchor. Only propose a trap when the fact is FALSE of the look-alike anchor. At most one
trap per fact; quality over quantity. Return JSON: {"traps": [{"fact": "<fact ref>", "lookalike": "<anchor id>", "correction": "..."}]}"""


def name_traps(run: Run, drafted: list, stats: dict) -> None:
    """root (21 Dec): the writer names the look-alike from the chapter's anchor list (one Flash call); the verifier still rules."""
    anchors = {d["cluster"][0]["id"]: d["set"]["anchor"]["text"] for d in drafted}
    facts = {f"{k}.{j}": (d, f) for k, d in ((d["cluster"][0]["id"], d) for d in drafted) for j, f in enumerate(d["set"]["fact_pool"]) if (f.get("level") or 0) >= 31 and not f.get("_trap")}
    if len(anchors) < 2 or not facts:
        return
    body = {"anchors": anchors, "facts": {ref: {"anchor": ref.rsplit(".", 1)[0], "text": f["text"]} for ref, (d, f) in facts.items()}}
    r = _json(run.ai("text", *FLASH, "Reply with JSON only.", TRAP_RULES + "\n\n" + json.dumps(body, ensure_ascii=False), est=0.01, params=FLASH_PARAMS))
    for t in (r or {}).get("traps") or []:
        hit, la = facts.get(str(t.get("fact"))), str(t.get("lookalike") or "")
        if hit and la in anchors and la != hit[0]["cluster"][0]["id"] and t.get("correction"):
            hit[1]["_trap"] = {"key": la, "anchor": anchors[la], "correction": str(t["correction"])[:100], "from": "writer"}
            stats["traps_proposed"] = stats.get("traps_proposed", 0) + 1


def resolve_traps(db, ch: str, drafted: list, stats: dict) -> None:
    """Card traps (writer, from the card's own trap field) + Rapid Fire distractor traps ($0) -> a look-alike anchor in the chapter."""
    anchors = [(d["cluster"][0]["id"], d["set"]["anchor"]["text"]) for d in drafted]
    for d in drafted:
        for f in d["set"]["fact_pool"]:
            t = f.pop("trap", None)
            if not t or (f.get("level") or 0) < 31:
                stats["traps_unresolved"] += bool(t)
                continue
            best = max(((_overlap(t.get("lookalike") or "", a), k, a) for k, a in anchors if k != d["cluster"][0]["id"]), default=(0, None, None))
            if best[0] >= 0.5:
                f["_trap"] = {"key": best[1], "anchor": best[2], "correction": (t.get("correction") or "")[:100], "from": "card"}
            else:
                stats["traps_unresolved"] += 1
    facts = {lint.fkey(f["text"]): (d, f) for d in drafted for f in d["set"]["fact_pool"]}
    for q in db["content_cards"].find({"wc.served": True, "wc.links": ch, "verified": 1}, {"_id": 0, "id": 1, "options": 1, "answer": 1, "explain": 1}).sort("id", 1):
        opts = q.get("options") or []
        if not isinstance(q.get("answer"), int) or q["answer"] >= len(opts):
            continue
        hit = facts.get(lint.fkey(str(opts[q["answer"]])))
        if not hit or hit[1].get("_trap") or (hit[1].get("level") or 0) < 31:
            continue
        d, f = hit
        for i, o in enumerate(opts):
            if i == q["answer"]:
                continue
            best = max(((_overlap(str(o), a), k, a) for k, a in anchors if k != d["cluster"][0]["id"]), default=(0, None, None))
            if best[0] >= 0.6 and q.get("explain"):
                f["_trap"] = {"key": best[1], "anchor": best[2], "correction": str(q["explain"]).split(". ")[0][:100], "from": f"rf:{q['id']}"}
                break


# ---------------------------------------------------------------------------------------------------------------- verifier
def verify(run: Run, items: list, others: list, stats: dict, questions: list | None = None) -> list:
    body = [{"set": it["cluster"][0]["id"], "source_cards": [{"card_id": c["id"], **card_text(c)} for c in it["cluster"]], "anchor": it["set"]["anchor"]["text"],
             "facts": [{"i": i, "text": f["text"], "quote": f["source_quote"],
                        **({"trap_lookalike_anchor": f["_trap"]["anchor"], "trap_correction": f["_trap"]["correction"]} if f.get("_trap") else {})}
                       for i, f in enumerate(it["set"]["fact_pool"])]} for it in items]
    r = _json(run.ai("text", *PRO, "Reply with JSON only.", FAC_VERIFY + "\n\nOTHER ANCHORS: " + json.dumps(others, ensure_ascii=False)
                     + "\n\nSETS:\n" + json.dumps(body, ensure_ascii=False)
                     + ("\n\nQUESTIONS:\n" + json.dumps([{k: q[k] for k in ("q", "stem", "full", "options", "answer")} for q in questions], ensure_ascii=False) if questions else ""),
                     est=0.05, params=PRO_PARAMS))
    for v in (r or {}).get("questions") or []:
        for q in questions or []:
            if q["q"] == v.get("q"):
                q["stem_ok"] = bool(v.get("stem_ok"))
    vs, kept = {v.get("set"): v for v in (r or {}).get("verdicts") or []}, []
    for it in items:
        v = vs.get(it["cluster"][0]["id"])
        if not v:
            stats["reject"]["no_verdict"] += 1
            continue
        if not v.get("anchor_recognisable"):
            stats["reject"]["verifier_anchor"] += 1
            stats["verifier_why"].append(f"ANCHOR {it['set']['anchor']['text']}: not recognisable")
            continue
        fv = {x.get("i"): x for x in v.get("facts") or []}
        tv = {x.get("i"): x for x in v.get("trap_ok") or []}
        pool = []
        for i, f in enumerate(it["set"]["fact_pool"]):
            x = fv.get(i) or {}
            q = {kk: bool(x.get(kk)) for kk in ("correct", "entailed", "this_anchor", "teaches")}
            failed = [kk for kk, ok in q.items() if not ok]
            if failed:
                for kk in failed:
                    stats["reject"]["verifier_" + kk] += 1
                stats["verifier_why"].append(f"{f['text']} [{'/'.join(failed)}]: {x.get('why') or ''}")
                if not q["correct"]:  # q0: the card itself may mislead -> the content lanes review it
                    stats["card_review"].append({"card": f.get("source_card_id"), "fact": f["text"], "quote": f.get("source_quote"), "why": x.get("why") or ""})
                continue
            f["verify"] = {"ok": True, "by": f"factory-v1:{PRO[1]}", "q": q, "why": (x.get("why") or "")[:80]}
            if f.get("_trap"):
                t = tv.get(i) or {}
                if t.get("false_of_lookalike") and t.get("correction_ok"):
                    f["_trap"]["verified"] = True
                    stats["traps_verified"] += 1
                else:
                    f.pop("_trap")
                    stats["traps_dropped_by_verifier"] += 1
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_after_verify"] += 1
            continue
        it["set"]["fact_pool"] = pool
        kept.append(it)
    return kept


# ---------------------------------------------------------------------------------------------------------------- shape
def to_v1(ch: str, it: dict, stats: dict, seen: dict, subject: str = "Physics") -> dict | None:
    st, cl = it["set"], it["cluster"]
    sid = "mf-" + cl[0]["id"]
    pool = []
    for f in st["fact_pool"]:  # ambiguity detector (REQ-9209): one meaning under one anchor only
        k = lint.fkey(f["text"])
        if seen.get(k, sid) != sid:
            stats["reject"]["ambiguous_across_anchors"] += 1
            continue
        seen[k] = sid
        pool.append(f)
    if len(pool) < 2:
        stats["reject"]["under_2_after_ambiguity"] += 1
        return None
    why = (st["anchor"].get("why") or "").strip() or (card_text(cl[0])["gist"].split(". ")[0])
    cited = [c["id"] for c in cl if any(f["source_card_id"] == c["id"] for f in pool)]
    x = {"set_id": sid, "chapter_id": ch, "subject": subject, "exams": sorted({e for c in cl for e in (c.get("exams") or ["JEE"]) if e in ("JEE", "NEET", "BITSAT")}) or ["JEE"],
         "kind": st.get("kind") if st.get("kind") in ("formula", "concept", "process", "structure", "value") else "concept",
         "anchor": {"text": st["anchor"]["text"], "level": int(st.get("level") or 30), "why": why[:140]},
         "level": int(st.get("level") or 30), "level_reason": st.get("level_reason") or "",
         "fact_pool": [{"fact_id": f"{sid}.f{i + 1}", "text": f["text"], **({"peek": f["peek"][:120]} if f.get("peek") else {}), "level": int(f["level"]),
                        "level_reason": f.get("level_reason") or "", "type": f.get("type") if f.get("type") in importer.SCHEMA["properties"]["fact_pool"]["items"]["properties"]["type"]["enum"] else "other",
                        "source_quote": f["source_quote"], "source_card_id": f["source_card_id"], "verify": f["verify"], "_trap": f.get("_trap")} for i, f in enumerate(pool)],
         "lookalike_key": st.get("lookalike_key") or None, "trap_key": None, "source_card_ids": cited,
         "source_quotes": [f["source_quote"] for f in pool], "version": 1, "status": "published", "owner": "mf"}
    x["learned_line"] = learned_line(x)
    return x


def link_traps(sets: list, stats: dict) -> None:
    by_key = {x["set_id"][3:]: x for x in sets}
    for x in sets:
        for f in x["fact_pool"]:
            t = f.pop("_trap", None)
            o = by_key.get((t or {}).get("key"))
            if t and t.get("verified") and o:
                f["trap"] = {"anchor_set_id": o["set_id"], "correction": t["correction"]}
                stats["traps"] += 1
                stats["trap_sources"][t["from"].split(":")[0]] += 1


TRIM = [(re.compile(p, re.I), w) for p, w in ((r"^which of the following (is|are) ", ""), (r"^what is the ", ""), (r"^what is ", ""), (r"^the ", ""), (r"\s*\?$", "?"))]


def qa_candidates(db, ch: str) -> list:
    """Served + verified Rapid Fire whose answer fits a tile; the stem as written if it fits, else a $0-trimmed stem (verifier-checked)."""
    out = []
    for q in db["content_cards"].find({"wc.served": True, "wc.links": ch, "verified": 1}, {"_id": 0}).sort("id", 1):
        opts = q.get("options") or []
        if q.get("formula") or not isinstance(q.get("answer"), int) or q["answer"] >= len(opts):
            continue
        p, a = re.sub(r"_{3,}|…+|\.{3,}", "__", (q.get("prompt") or "").strip()), str(opts[q["answer"]]).strip()  # the blank shows as "__"
        if not tilefit.fits(a) or re.search(r"all of|none of|both|above", a, re.I) or lint.fact_flags(a) and len(a.split()) > 3:
            continue
        stem = p
        for rx, w in TRIM:
            if tilefit.fits(stem):
                break
            stem = rx.sub(w, stem).strip()
        if tilefit.fits(stem):
            out.append({"q": q["id"], "stem": stem[:1].upper() + stem[1:], "full": p, "options": [str(o) for o in opts], "answer": a, "trimmed": stem != p, "src": q})
        if len(out) >= QA_MAX * 2:
            break
    return out


def qa_sets(db, ch: str, stats: dict, cands: list | None = None, subject: str = "Physics") -> list:
    """$0 Q<->A (REQ-9207): served + verified Rapid Fire whose prompt and correct option fit tiles as written (the W1 rules path)."""
    out = []
    for c in cands if cands is not None else qa_candidates(db, ch):
        if c["trimmed"] and not c.get("stem_ok"):  # a trimmed stem is used only when the verifier confirmed it keeps exactly that answer
            stats["reject"]["qa_stem_not_confirmed"] += 1
            continue
        q, p, a = c["src"], c["stem"], c["answer"]
        sid = f"mq-{q['id'][:14]}"
        lv = 40 if re.search(r"JEE|NEET|PYQ", str(q.get("source_label") or ""), re.I) else 25
        x = {"set_id": sid, "chapter_id": ch, "subject": subject, "exams": ["JEE"], "kind": "question",
             "anchor": {"text": p, "level": lv, "why": (q.get("explain") or a)[:140]}, "level": lv, "level_reason": "served Rapid Fire question" + (" asked in an exam" if lv == 40 else ", recall basics"),
             "fact_pool": [{"fact_id": f"{sid}.a", "text": a, "peek": c["full"][:120], "level": lv, "level_reason": "the question's correct option", "type": "answer",
                            "source_quote": a, "verify": {"ok": True, "by": "rapid-fire-served" + ("+stem-verified" if c["trimmed"] else "")}}],
             "lookalike_key": None, "trap_key": None, "source_card_ids": [], "source_question_ids": [q["id"]], "source_quotes": [p, a],
             "version": 1, "status": "published", "owner": "mq"}
        x["learned_line"] = learned_line(x)
        out.append(x)
        if len(out) >= QA_MAX:
            break
    stats["qa"] = len(out)
    return out


# ---------------------------------------------------------------------------------------------------------------- run
def estimate(db, chs: list) -> dict:
    per = {}
    for ch in chs:
        n = len([c for c in live_cards(db, ch) if c["id"] not in used_cards(db, ch)])
        per[ch] = {"cards": n, "usd": round(n * PER_CARD, 4)}
    return {"per_card": PER_CARD, "chapters": per, "usd": round(sum(v["usd"] for v in per.values()), 4)}


def build(db, ch: str, budget: float) -> dict:
    run = Run(f"matchfac:{ch}", booked(db, [ch], "") + budget, BUCKET)  # Run caps the chapter's ALL-TIME ledger: allow `budget` more
    stats = {"chapter": ch, "cards": 0, "clusters": 0, "skipped_by_model": 0, "traps": 0, "traps_verified": 0, "traps_unresolved": 0, "traps_dropped_by_verifier": 0,
             "budget_skipped_batches": 0, "verifier_why": [], "lint_examples": [], "lint": collections.Counter(), "reject": collections.Counter(),
             "trap_sources": collections.Counter(), "card_review": [], "notation": collections.Counter()}
    u0 = Run.spent_bucket(BUCKET)
    global REWRITE
    fq = [q for q in (json.load(open(FIT_QUEUE)) if REPAIR and os.path.exists(FIT_QUEUE) else []) if q["chapter"] == ch and q["card"]]
    REWRITE = ("\n- REWRITE: each tile below came from the quoted card sentence but was too long for a tile (at most 4 lines of about 9"
               " characters). Write a SHORTER tile from the SAME quote (quote it verbatim), or skip it:\n"
               + "\n".join(f'  card {q["card"]}: tile "{q["tile"]}" (quote: "{q["quote"]}")' for q in fq)) if fq else ""
    used = used_cards(db, ch) if not REPAIR else {c for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"source_card_ids": 1, "fact_pool.source_card_id": 1})
                                                  for c in (x.get("source_card_ids") or []) + [f.get("source_card_id") for f in x["fact_pool"]] if c}
    used = set(used) - {q["card"] for q in fq}  # queued rewrites: their cards are drafted again even when other sets cite them
    cs = [c for c in live_cards(db, ch) if c["id"] not in used]  # Laws of Motion: the pilot's cards stay with the pilot sets (REQ-9220)
    cls = clusters(cs)
    stats.update(cards=len(cs), clusters=len(cls), cards_already_used=len(used))
    batches, cur = [], []
    for cl in cls:  # ~DRAFT_CARDS cards per writer call, whole clusters only
        if cur and sum(len(x) for x in cur) + len(cl) > DRAFT_CARDS:
            batches.append(cur)
            cur = []
        cur.append(cl)
    if cur:
        batches.append(cur)
    drafted = []
    for b in batches:
        try:
            drafted += draft(run, ch, b, stats)
        except CapReached:
            stats["budget_skipped_batches"] += 1
    stats["drafted_sets"] = len(drafted)
    canon = lint.chapter_canon([d["set"]["anchor"]["text"] for d in drafted] + [f["text"] for d in drafted for f in d["set"]["fact_pool"]]
                               + [t for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"anchor.text": 1, "fact_pool.text": 1})
                                  for t in [x["anchor"]["text"]] + [f["text"] for f in x["fact_pool"]]])
    for d in drafted:  # root 21 Dec: one written form per symbol across the chapter (quotes stay verbatim)
        for tile in [d["set"]["anchor"]] + d["set"]["fact_pool"]:
            c = canon(tile["text"])
            stats["notation"]["canon"] += c != tile["text"]
            tile["text"] = c
    try:
        name_traps(run, drafted, stats)
    except CapReached:
        stats["budget_skipped_batches"] += 1
    resolve_traps(db, ch, drafted, stats)
    qcand = qa_candidates(db, ch)
    # REQ-9211 cache safety: the verifier prompt may only depend on this run's deterministic drafts + the chapter's NON-factory
    # (pilot) anchors - never on factory sets a previous pass stored (that changed the key on every rerun and re-paid the verifier).
    others = sorted({d["set"]["anchor"]["text"] for d in drafted} | {x["anchor"]["text"] for x in db[SETS].find({"chapter_id": ch, "status": "published", "owner": {"$nin": [] if REPAIR else ["mf"]}}, {"anchor.text": 1})})
    kept = []
    for i in range(0, len(drafted), VERIFY_BATCH):
        try:
            kept += verify(run, drafted[i:i + VERIFY_BATCH], others, stats, qcand if i == 0 else None)
        except CapReached:  # REQ-9212: unverified sets are never stored
            stats["budget_skipped_batches"] += 1
            stats["reject"]["unverified_budget"] += len(drafted[i:i + VERIFY_BATCH])
    stats["verified_sets"] = len(kept)
    seen: dict = {}
    if REPAIR:  # a repair set never reuses a fact meaning a stored set of the chapter already carries
        for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"set_id": 1, "fact_pool.text": 1}):
            for f in x["fact_pool"]:
                seen.setdefault(lint.fkey(f["text"]), x["set_id"])
    sets = [x for x in (to_v1(ch, it, stats, seen) for it in kept) if x]
    link_traps(sets, stats)
    for x in sets:
        for f in x["fact_pool"]:
            f.pop("_trap", None)
    qa = qa_sets(db, ch, stats, qcand)
    stats.update(accepted_sets=len(sets), spent=round(Run.spent_bucket(BUCKET) - u0, 4), ai_calls=run.ai_calls, cached_ai=run.cached_ai)
    return {"stats": stats, "sets": sets, "qa": qa}


def booked(db, chs: list, since: str) -> float:
    """$ already booked for these chapters since the plan was set (all invocations, restarts and crash recoveries included)."""
    return round(sum(x.get("usd", 0) for x in db["wc_spend"].find({"bucket": BUCKET, "chapter": {"$in": [f"matchfac:{c}" for c in chs]}, "at": {"$gte": since}}, {"usd": 1})), 4)


def run_chapters(chs: list, budget: float, name: str, dry: bool = False, since: str | None = None) -> dict:
    db = sync_db()
    est = estimate(db, chs)
    check(f"match-jee-phy-{name}", BUCKET, CAP)
    if since:  # the plan's declared budget is CUMULATIVE: a restart never re-declares it (canary lesson, 21 Dec)
        spent = booked(db, BATCHES["all"], since)  # every Physics chapter since the plan: batches share one cumulative budget
        if spent >= budget:
            raise SystemExit(f"REFUSED: plan budget ${budget:.4f} already booked (${spent:.4f} since {since}) - nothing spent")
        budget = round(budget - spent, 4)
        est["usd"] = min(est["usd"], budget)  # remaining chapters are mostly cached; the cap below still binds every call
    if budget + 1e-9 < est["usd"]:  # REQ (W1 spend guard): refused before any paid call
        raise SystemExit(f"REFUSED: declared budget ${budget:.4f} is below the estimate ${est['usd']:.4f} ({est['chapters']}) - nothing spent")
    os.makedirs(CKPT, exist_ok=True)
    out, left = {}, budget
    for ch in chs:
        cp = f"{CKPT}/{ch}{SUFFIX}.json"
        if since and os.path.exists(cp) and json.load(open(cp)).get("at", "") >= since and not dry:
            print("MATCHFAC-RESUME-SKIP", ch, flush=True)  # stored under this plan already: checkpoint resume
            continue
        r = build(db, ch, left)
        left -= r["stats"]["spent"]
        rep = {"status": "dry"}
        if not dry:
            rep = importer.import_batch(r["sets"], "mf", db=db) if r["sets"] else {"status": "empty"}
            if r["qa"]:
                rep["qa"] = importer.import_batch(r["qa"], "mq", db=db)
        st = r["stats"]
        st.update(lint=dict(st["lint"]), reject=dict(st["reject"]), trap_sources=dict(st["trap_sources"]), notation=dict(st["notation"]))
        json.dump({"at": now(), "chapter": ch, "dry": dry, "stats": st, "sets": r["sets"], "qa": r["qa"], "import": rep}, open(f"{CKPT}/{ch}{SUFFIX}.json", "w"), ensure_ascii=False, indent=1)
        out[ch] = {k: st[k] for k in ("cards", "clusters", "drafted_sets", "verified_sets", "accepted_sets", "traps", "qa", "spent", "ai_calls", "cached_ai")}
        out[ch]["reject_top"] = dict(collections.Counter(st["reject"]).most_common(6))
        out[ch]["imported"] = rep.get("imported"), rep.get("rejected")
        print("MATCHFAC-CHAPTER", ch, json.dumps(out[ch], ensure_ascii=False, default=str), flush=True)
        from features.witcards.engine.watchdog import held_exit
        held_exit()  # checkpoint: the chapter is stored + its calls cached
    return {"estimate": est, "chapters": out, "bucket_spent": round(Run.spent_bucket(BUCKET), 4)}


# ---------------------------------------------------------------------------------------------------------------- reports ($0)
def _band(lv: int) -> str:
    return "L1-30" if lv <= 30 else "L31-70" if lv <= 70 else "L71-100"


def chapter_report(db, ch: str) -> dict:
    """REQ-9214 / 9215: coverage = eligible live cards cited by >= 1 stored set; sets per band; ceiling; traps; Q<->A; rejects; $."""
    from features.match.engine import level_window
    sets = list(db[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
    live = {c["id"] for c in live_cards(db, ch)}
    cited = {c for x in sets for c in x.get("source_card_ids") or []} & live
    row = db["match_v1_chapters"].find_one({"chapter_id": ch}, {"_id": 0}) or {}
    ck = json.load(open(f"{CKPT}/{ch}.json")) if os.path.exists(f"{CKPT}/{ch}.json") else {"stats": {}}
    deal = {L: len(level_window(sets, L)["sets"]) for L in (20, 50, 85)}
    return {"chapter": ch, "live_cards": len(live), "cited_cards": len(cited), "coverage": round(len(cited) / max(1, len(live)), 3),
            "sets": len(sets), "card_sets": sum(x["kind"] != "question" for x in sets), "qa": sum(x["kind"] == "question" for x in sets),
            "bands": dict(collections.Counter(_band(x["level"]) for x in sets)), "content_ceiling": row.get("content_ceiling"),
            "deal_L20_full_cap3": deal[20] >= 3, "deal_L50_full_cap4": deal[50] >= 4, "window_sets": deal,
            "traps": sum(1 for x in sets for f in x["fact_pool"] if f.get("trap")), "rejects": ck["stats"].get("reject"), "spent": ck["stats"].get("spent")}


def sheet(db, ch: str, n: int = 20) -> str:
    """REQ-9217: n sets spread over levels, with quotes, levels, verifier answers and lint / fit / schema status."""
    sets = sorted(db[SETS].find({"chapter_id": ch, "status": "published", "owner": "mf"}, {"_id": 0}), key=lambda x: (x["level"], x["set_id"]))
    pick = [sets[round(i * (len(sets) - 1) / max(1, n - 1))] for i in range(min(n, len(sets)))] if sets else []
    pick = list({x["set_id"]: x for x in pick}.values())
    L = [f"# Sample sheet · {ch} · {len(pick)} of {len(sets)} factory sets", ""]
    for i, x in enumerate(pick, 1):
        sch = "ok" if not list(importer._VALIDATOR.iter_errors(x)) else "SCHEMA FAIL"
        af = lint.anchor_flags(x["anchor"]["text"]) + ([] if tilefit.fits(x["anchor"]["text"]) else ["no_fit"])
        L += [f"## {i}. {x['anchor']['text']}  ·  L{x['level']} ({x['kind']})  ·  `{x['set_id']}`",
              f"- level reason: {x['level_reason']}", f"- why: {x['anchor']['why']}", f"- lint/fit: {', '.join(af) or 'clean'} · schema: {sch} · sources: {', '.join(x['source_card_ids'])}",
              "", "| # | tile | L | level reason | quote (verbatim) | card | q1 entailed / q2 this anchor / q3 teaches | lint/fit | trap |", "|---|---|---|---|---|---|---|---|---|"]
        for j, f in enumerate(x["fact_pool"], 1):
            q = (f.get("verify") or {}).get("q") or {}
            fl = lint.fact_flags(f["text"]) + ([] if tilefit.fits(f["text"]) else ["no_fit"])
            tr = f"→ {f['trap']['anchor_set_id']}: {f['trap']['correction']}" if f.get("trap") else ""
            yn = " / ".join("yes" if q.get(k) else "no" for k in ("entailed", "this_anchor", "teaches"))
            L.append(f"| {j} | {f['text']} | {f['level']} | {f['level_reason']} | {f['source_quote']} | {f.get('source_card_id', '')} | {yn} | {', '.join(fl) or 'clean'} | {tr} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    a = sys.argv[1:]
    chs = BATCHES.get(a[1], a[1].split(",")) if len(a) > 1 else []
    bud = float(a[a.index("--budget") + 1]) if "--budget" in a else 0.0
    if a[0] == "sheet":
        for ch in chs:
            open(f"{OUT}/sample_{ch}.md", "w").write(sheet(sync_db(), ch))
            print("sheet", ch)
    elif a[0] == "report":
        print(json.dumps([chapter_report(sync_db(), ch) for ch in chs], ensure_ascii=False, indent=1))
    elif a[0] == "estimate":
        print(json.dumps(estimate(sync_db(), chs), indent=1))
    elif a[0] in ("run", "lane"):
        name = "run"
        if a[0] == "lane":  # supervised wc_matchfac: batch + declared budget come from the plan file (no supervisor edit to scale)
            from features.witcards.engine.supervised import require_preview
            require_preview("match content factory")
            plan = json.load(open(a[1]))
            if isinstance(plan, list) or plan.get("factory") == "v2":  # phase 93 (W4): factory v2 - Chemistry / Maths; same lane, same watchdog, same conf
                from features.match import factory2
                factory2.lane(plan)
                sys.exit(0)
            if not (plan.get("batch") or plan.get("batches")):
                print("MATCHFAC-NO-PLAN", flush=True)
                sys.exit(0)
            for pre in plan.get("pre") or []:  # one-time supervised pre-steps (paid parts need the supervisor-only preview flag)
                done = f"{OUT}/pre_{pre}.json"
                if os.path.exists(done) and json.load(open(done)).get("since") == plan["since"] + str(plan.get("pre_at", "")):
                    continue
                from features.match import regate
                rr = {"regate_notation": regate.regate_notation, "q0_pilot": regate.q0_pilot, "q0_pilot_q": lambda: regate.q0_pilot(only=plan.get("q0_only"))}[pre]()
                json.dump(dict(rr, since=plan["since"] + str(plan.get("pre_at", ""))), open(done, "w"), ensure_ascii=False, indent=1, default=str)
                print("MATCHFAC-PRE", pre, json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in rr.items()}), flush=True)
            for name in plan.get("batches") or [plan["batch"]]:  # root 21 Dec: one cumulative budget, evidence at the end of each batch
                ev = f"{OUT}/w3_batch_{name}.json"
                if os.path.exists(ev) and json.load(open(ev)).get("since") == plan["since"]:
                    continue
                t = time.time()
                if name == "repair":  # root order first, then the next lowest coverage; Experimental Skills is never moved ahead
                    REPAIR, SUFFIX = True, ".repair"
                    dbr = sync_db()
                    cov = {ch: chapter_report(dbr, ch)["coverage"] for ch in BATCHES["all"]}
                    BATCHES["repair"] = FIRST_REPAIR + sorted((c for c in BATCHES["all"] if c not in FIRST_REPAIR), key=lambda c: cov[c])
                r = run_chapters(BATCHES[name], float(plan["budget"]), name, since=plan["since"])
                db = sync_db()
                for ch in BATCHES[name]:
                    open(f"{OUT}/sample_{ch}.md", "w").write(sheet(db, ch))
                rev = [x for ch in BATCHES[name] if os.path.exists(f"{CKPT}/{ch}.json") for x in json.load(open(f"{CKPT}/{ch}.json"))["stats"].get("card_review", [])]
                json.dump({"since": plan["since"], "at": now(), "batch": name, "run": r, "report": [chapter_report(db, ch) for ch in BATCHES[name]],
                           "booked_since_plan": booked(db, BATCHES["all"], plan["since"]), "card_review": rev}, open(ev, "w"), ensure_ascii=False, indent=1, default=str)
                print("MATCHFAC-BATCH-END", name, round(time.time() - t), "s", flush=True)
            sys.exit(0)
        t = time.time()
        r = run_chapters(chs, bud, "run", dry="--dry" in a)
        print("MATCHFAC-END", json.dumps(r, ensure_ascii=False, default=str)[:3000], round(time.time() - t), "s", flush=True)
