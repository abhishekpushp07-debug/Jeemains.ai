"""Phase 93 (Match W4): content factory v2 (cheaper) - JEE Chemistry, then JEE Maths. Design: phase93/requirement.md.
live cards -> $0 tileability screen + near-duplicate clusters (skips logged with a reason, REQ-9301) -> $0 drafts from the card's own
formula / chip / short lines, the writer (Flash) only for cards without usable short fields (REQ-9302) -> every Physics-era $0 gate +
the subject notation canon -> traps -> TIERED verifier (REQ-9303..9305): Flash answers q0-q3 for every fact; risky facts (a "no" / unsure,
numbers, ratios, signs, orders, traps + corrections, reactions / named reactions, identities / conditions / domains) go to Pro; on the
canary Pro re-checks a random 25% of Flash accepts and an agreement < 97% sends the whole subject to Pro -> ambiguity -> schema v1 ->
importer + countgate (REQ-9307). Every call is cached by content key: a rerun of a finished chapter is $0 and changes nothing.
    python -m features.match.factory2 screen SUBJ CH[,CH..]|BATCH          ($0: eligible vs skipped, with reasons)
    python -m features.match.factory2 run SUBJ CH[,CH..]|BATCH --budget USD [--dry] [--mode canary|tiered|all_pro]
    python -m features.match.factory2 rebuild SUBJ CH --budget 0           (JRN-9307: $0 declared; stored sets must not change)
    python -m features.match.factory2 report SUBJ CH|BATCH ; sheet SUBJ CH
Lane: the supervised wc_matchfac reads the plan {"factory": "v2", "subject", "batches", "budget", "since"} (factory.py delegates here)."""
import collections
import hashlib
import json
import os
import re
import sys
import time

from features.match import factory as v1
from features.match import importer, lint, tilefit
from features.match.pilot import FLASH, PRO, PRO_PARAMS, _json, card_text, norm
from features.match.store import SETS, now, sync_db
from features.witcards.engine.approvals import check
from features.witcards.engine.core import CapReached, Run
from features.witcards.engine.textgate99 import chip_bad

OUT = "/app/memory/product/phase93"
CKPT = f"{OUT}/fac"
TARGET_MUST, TARGET_PLAN = 0.004, 0.003
PER_ELIGIBLE = float(os.environ.get("MATCHFAC2_PER_ELIGIBLE", "0.005"))  # estimate guard, tiered verifier (target 0.004 + margin)
PER_ELIGIBLE_PRO = 0.009  # root 21 Dec option (c): Chemistry all-Pro; chapter 1 measured $0.0065 tiered -> about $0.009 with every fact on Pro
WRITE_CARDS, FLASH_SETS, PRO_FACTS, DUP_JACCARD, CALIB_SHARE, CALIB_MIN = 12, 14, 48, 0.5, 4, 0.97
FLASH_V_PARAMS = {"max_tokens": 16000, "extra_body": {"thinking_config": {"thinking_level": "medium"}}}
# root-gated cost levers (plan file; off = the canary's measured design): writer_lean = no optional peek, short level reasons, minimal
# writer thinking; pro_thinking = Pro's thinking level for escalated facts (None = the model default, high).
OPTS = {"writer_lean": False, "pro_thinking": None, "circle": False}  # circle: root 21 Dec phase 94b anchor circle-fit (soft), post-canary batches


def writer_params() -> dict | None:
    return {"max_tokens": 12000, "extra_body": {"thinking_config": {"thinking_level": "minimal"}}} if OPTS["writer_lean"] else None


def pro_params() -> dict | None:
    return {"max_tokens": 32000, "extra_body": {"thinking_config": {"thinking_level": OPTS["pro_thinking"]}}} if OPTS["pro_thinking"] else PRO_PARAMS

SUBJ = {"chem": {"subject": "Chemistry", "bucket": "match-jee-chem", "cap": 44.03, "prefix": "jee-chem-",
                 "canary": ["jee-chem-11-thermodynamics", "jee-chem-12-coordination-compounds", "jee-chem-12-haloalkanes-and-haloarenes"]},
        "math": {"subject": "Mathematics", "bucket": "match-jee-math", "cap": 25.0, "prefix": "jee-math-",
                 "canary": ["jee-math-11-sequences-and-series", "jee-math-12-integrals", "jee-math-11-straight-lines"]}}


def _caps() -> None:
    """subject caps follow the engine's bucket ledger (incl. a booked subject carry, core.match_carries)"""
    from features.witcards.engine import core as wc
    for v in SUBJ.values():
        v["cap"] = wc.BUCKETS[v["bucket"]]


_caps()


def chapters(db, subj: str) -> list:
    return sorted(db["witcards"].distinct("chapter_id", {"chapter_id": {"$regex": "^" + SUBJ[subj]["prefix"]}, "hidden": {"$ne": True}}))


def batches(db, subj: str) -> dict:
    """canary (3 chapters: one physical / inorganic / organic for Chemistry), then class 11, class 12 in two halves, then repair."""
    cs, can = chapters(db, subj), SUBJ[subj]["canary"]
    rest = [c for c in cs if c not in can]
    c11, c12 = [c for c in rest if "-11-" in c], [c for c in rest if "-12-" in c]
    h = (len(c12) + 1) // 2
    return {"canary": can, f"{subj}11": c11, f"{subj}12a": c12[:h], f"{subj}12b": c12[h:], "all": cs, "repair": cs}


# ---------------------------------------------------------------------------------------------------------------- $0 screen
SKIP_RX = [("worked_example", re.compile(r"\bexample\s*\d|\bworked\b|\bsolved?\b|\bnumericals?\b|\bproblem\b|\bcase study\b|\bfrom -?\d|\bcalculat(e|ing|ion of)\b|\bevaluat(e|ing|ion of)\b", re.I)),
           ("long_derivation", re.compile(r"\bproofs?\b|\bderiv(ation|ing|e)\b|\bprov(e|ing)\b", re.I)),
           ("procedure_only", re.compile(r"^(steps?|how to|procedure|method|algorithm|strategy|technique|recipe)\b", re.I)),
           ("history_trivia", re.compile(r"\b1[5-9]\d\d\b|\b20[0-2]\d\b|\bhistor|\bnobel\b|\bthesis\b|\bbiograph|\binaugural\b|\bpioneer|\banecdote", re.I))]
LEAD = re.compile(r"^(?:and|but|so|thus|hence|therefore|while|whereas|because|which|that|also|then|here|i\.e\.,?|e\.g\.,?)\s+", re.I)
PRONOUN = re.compile(r"^(?:it|this|they|these|those|its|their|such|he|she|we|you|one|both|each|either|neither|there)\b|\b(?:it|them|this|that|these|those|so|too)$|\blike\b", re.I)


def formula_clean(f: str, subject: str) -> str:
    """The card's formula as a tile candidate ($0): converter leftovers repaired, subject canon, notation; '' when unusable."""
    if not f or lint.matrix_layout(f):
        return ""
    t = lint.notation(lint.subject_fix(f, subject))[0]
    if lint.tex_residue(t) or "_" in t.replace("__", "") or lint.anchor_flags(t) or not tilefit.fits(t):
        return ""
    return t


def _chip(c: dict) -> str:
    return str(((c.get("figure") or {}).get("spec") or {}).get("chip") or "").strip()


def score(c: dict, subject: str) -> dict:
    t = card_text(c)
    f = formula_clean(t["formula"], subject)
    ch = _chip(c)
    return {"formula": bool(f), "chip": bool(ch) and not chip_bad(ch), "gist": 0 < len(t["gist"]) <= 160, "trap": bool(t["trap"].strip()),
            "asked_in": bool(c.get("asked_in")), "short_title": len(c.get("title") or "") <= 44}


def screen(cards: list, subject: str) -> tuple[list, list]:
    """REQ-9301 ($0): -> (eligible cards, [{card, title, reason}]). Worked examples, long derivations, procedure-only cards, history
    trivia, matrix layouts (Maths) and cards with no tileable field are skipped; near-duplicate concepts (token Jaccard >= 0.5) are
    clustered and only the best card of each cluster is drafted."""
    keep, skipped, sc = [], [], {}
    for c in cards:
        title, raw_f = c.get("title") or "", str(c.get("formula") or "")
        s = sc[c["id"]] = score(c, subject)
        why = next((k for k, rx in SKIP_RX if rx.search(title) and not (k == "procedure_only" and s["formula"])), "")
        if not why and subject == "Mathematics" and lint.matrix_layout(raw_f) and not s["formula"]:
            why = "matrix_layout"
        if not why and not (s["formula"] or s["chip"] or s["gist"] or s["trap"] or s["asked_in"]):
            why = "no_tileable_field"
        if why:
            skipped.append({"card": c["id"], "title": title, "reason": why})
        else:
            keep.append(c)
    rank = lambda c: (-sum(sc[c["id"]].values()), -bool(sc[c["id"]]["formula"]), c["id"])  # noqa: E731
    toks = {c["id"]: v1._toks(c) for c in keep}
    out, left = [], sorted(keep, key=rank)
    while left:
        best = left.pop(0)
        out.append(best)
        tb = toks[best["id"]]
        for c in list(left):
            t = toks[c["id"]]
            if t and tb and len(t & tb) / len(t | tb) >= DUP_JACCARD:
                left.remove(c)
                skipped.append({"card": c["id"], "title": c.get("title") or "", "reason": "near_duplicate", "of": best["id"]})
    return sorted(out, key=lambda c: c["id"]), skipped


# ---------------------------------------------------------------------------------------------------------------- $0 drafts
def _sentences(c: dict) -> list:
    t = card_text(c)
    return [s.strip() for fld in ("gist", "shortcut", "core") for s in re.split(r"(?<=[.!?])\s+", t[fld]) if s.strip()]


def _quote(sentence: str, frag: str) -> str:
    """A verbatim quote (<= 25 words) of the card sentence around the fragment."""
    w = sentence.split()
    if len(w) <= 25:
        return sentence.rstrip(".")
    k = max(0, norm(sentence).find(norm(frag[:12])))
    pre = len(sentence[:k].split())
    return " ".join(w[max(0, pre - 6):max(0, pre - 6) + 25])


def _frag_ok(t: str, anchor: str) -> bool:
    return (8 <= len(t) <= 34 and not PRONOUN.search(t) and lint.akey(t) != lint.akey(anchor) and not lint.fact_flags(t)
            and tilefit.fits(t) and len(t.split()) >= 2)


def struct_draft(c: dict, subject: str) -> dict | None:
    """REQ-9302: a set from the card's own verified short fields at $0 (anchor = formula or short title; facts = chip, extra formula
    relations, short clauses of gist / shortcut / trap / core). None when fewer than 3 facts survive the gates (-> writer)."""
    t = card_text(c)
    f = formula_clean(t["formula"], subject)
    title = lint.notation(lint.subject_fix(re.split(r":\s", c.get("title") or "")[0], subject))[0]
    anchor = f if f and re.search(r"[=∝<>≤≥→⇌⇔⇒≈]", f) else title if len(title) <= 40 and tilefit.fits(title) and not lint.anchor_flags(title) else ""
    if not anchor:
        return None
    src = " ".join(card_text(c).values())
    facts, seen = [], {lint.akey(anchor)}
    lv0 = 30 if "-12-" in c["chapter_id"] else 20
    bump = 10 if c.get("asked_in") else 0

    def add(text, quote, typ, lv, why):
        k = lint.akey(text)
        if k in seen or not _frag_ok(text, anchor) or norm(quote) not in norm(src) or len(quote.split()) < 5:
            return
        if any(n not in src for n in v1.NUM.findall(text)):
            return
        seen.add(k)
        facts.append({"text": text, "peek": quote[:120], "type": typ, "source_quote": quote, "source_card_id": c["id"], "level": min(95, lv + bump),
                      "level_reason": why + (" (asked in an exam)" if bump else ""), "_from": "struct"})
    ch = _chip(c)
    if ch and not chip_bad(ch):
        txt = lint.notation(lint.subject_fix(ch, subject))[0]
        sent = next((s for s in _sentences(c) if norm(ch) in norm(s)), "")
        if sent:
            add(txt, _quote(sent, ch), "value" if re.search(r"\d", txt) else "other", lv0 + 5, "the card's key value")
    if f and anchor == f and t["formula"]:  # a second relation of the same formula field
        for part in re.split(r"[;,]\s+|\s+and\s+", lint.subject_fix(t["formula"], subject))[1:]:
            p = formula_clean(part, subject)
            sent = next((s for s in _sentences(c) if any(tok in s for tok in re.findall(r"[A-Za-z]{3,}", part)[:1])), "")
            if p and sent:
                add(p, _quote(sent, p), "other", lv0 + 10, "a related relation of the same formula")
    for s in _sentences(c):
        for cl in re.split(r";\s+|\s+[—–]\s+|,\s+(?:while|whereas|but|so)\s+|:\s+", s.rstrip(".")):
            cl = LEAD.sub("", cl.strip()).rstrip(".")
            txt = lint.notation(lint.subject_fix(cl[:1].upper() + cl[1:], subject))[0] if cl else ""
            if txt:
                cond = bool(re.match(r"(?:if|when|for|at|in|on|only|unless|below|above)\b", cl, re.I))
                add(txt, _quote(s, cl), "condition" if cond else "consequence", lv0 + (15 if cond else 5), "a condition stated on the card" if cond else "a short statement on the card")
        if len(facts) >= 6:
            break
    if len(facts) < 3:
        return None
    kind = "formula" if anchor == f else "concept"
    return {"cluster": [c], "set": {"anchor": {"text": anchor, "why": (t["gist"].split(". ")[0])[:140]}, "level": lv0 + bump, "kind": kind,
                                     "level_reason": "from the card's own fields" + (" (asked in an exam)" if bump else ""), "fact_pool": facts[:6]}}


# ---------------------------------------------------------------------------------------------------------------- writer rules
NOTATION = {"Chemistry": """
CHEMISTRY NOTATION: Unicode subscripts and charges - H₂SO₄, Fe³⁺, SO₄²⁻, [Co(NH₃)₆]³⁺; arrows → and ⇌; state symbols (aq) (s) (l) (g);
standard state "°" (ΔrH°, E°cell); oxidation states as Roman numerals (Fe(III)); IUPAC names. Equilibrium constants are written plain:
Kc, Kp, Ka, Kb, Kw, Ksp; enthalpies ΔrH°, ΔfH°, ΔcH°. NO structural drawings: condensed formulas (CH₃CH₂OH) or names only.
A reaction tile names reagent -> product: "RX + KCN → RCN", "Lucas test: 3° alcohol, instant". Named reactions keep their name.""",
            "Mathematics": """
MATHS NOTATION: ∫ ∑ lim √ π, sin⁻¹ x, |x|, ⇒ ⇔, ≤ ≥ ≠; a denominator with more than one symbol is bracketed: 1/(2a), (a+b)/(2);
exponents ² ³ ⁿ ⁻¹ or "^" for any other (e^x, a^m). Domain and condition facts state the condition: "x ≠ 0", "|r| < 1", "a > 0, a ≠ 1".
NO matrices or multi-line layouts in a tile; a determinant only as a named fact ("|A| = 0: A is singular").
A fact must NOT be a pure algebraic rearrangement or substitution of its anchor (it is skipped as teaching nothing)."""}
_EX = {"Chemistry": ('BAD (label): "Ligand types", "Enthalpy units".  GOOD: "Δn = 0: Kp = Kc", "[Ni(CN)₄]²⁻: square planar", "3° RX: SN1 fastest".'),
       "Mathematics": ('BAD (label): "Integration rules", "Domain".  GOOD: "Domain: x > 0", "Converges for |r| < 1", "∫ sec²x dx = tan x + C".')}


def writer_rules(subject: str) -> str:
    r = (v1.FAC_RULES.replace("Cards come in CLUSTERS of 1-4 related cards. For EACH CLUSTER make at most ONE set (one concept, one anchor).",
                              "Each CLUSTER holds one card. For EACH CLUSTER make at most ONE set (one concept, one anchor).")
         .replace("Prefer 3-6 facts per set when the cluster's cards hold them", "Write 3-6 facts per set (never more than 6)")
         .replace('BAD (label): "Force in dyne", "Energy in erg", "Larger unit, smaller n", "Base ∪ Derived units".\n  GOOD: "1 dyne = 10⁻⁵ N", "1 erg = 10⁻⁷ J", "Larger unit → smaller n", "h fixes the kilogram".', _EX[subject]))
    r = r.replace('Return JSON: {"sets": [{"cluster": "<cluster id>", "set": {...} | null}]}',
                  'Return EXACTLY ONE entry per cluster, in order (c0, c1, ...): {"cluster": "cN", "set": {...}} or {"cluster": "cN", "set": null, "skip": "<= 6 words: why"}.\n'
                  "Most cards can carry a set: skip only when the card has no recognisable anchor or fewer than 2 true, grounded, tile-sized facts.\n"
                  'Return JSON: {"sets": [...]}')
    if OPTS["writer_lean"]:
        r = (r.replace(" peek: the full statement (<= 120 characters);", "")
             .replace("level_reason (one short line, REQUIRED)", "level_reason (REQUIRED, <= 6 words)")
             .replace("level_reason (REQUIRED, one short line: why a student meets this set at that level)", "level_reason (REQUIRED, <= 6 words)"))
    if OPTS["circle"]:
        r += ("\nANCHOR SHAPE: an anchor is drawn inside a CIRCLE one tile wide: at most 3 short lines, about 9 characters on the outer"
              " lines and 11 in the middle (e.g. \"SN1 reaction\", \"Kp = Kc(RT)^Δn\", \"Hund's rule\"). Prefer the shortest faithful form;"
              " never abbreviate or truncate a word to get there.")
    return r.replace("JEE students", f"JEE {subject} students") + NOTATION[subject]


V2_VERIFY = """You are a strict JEE {subject} expert. For each set, judge the anchor and EVERY fact tile against its SOURCE CARD.
For each FACT answer about the TILE TEXT itself (its meaning, not merely that a quote exists):
 q0 "correct": is it CORRECT as standard NCERT/JEE {subject}, independent of the card wording? (NO if true only of the card sentence
    but misleading in general, e.g. a missing or needless condition, a wrong sign, order or product.)
 q1 "entailed": is its meaning stated in or strictly entailed by its quote / the source card?
 q2 "this_anchor": is it true of THIS anchor and NOT better placed under another anchor in OTHER ANCHORS (name it in "better" if so)?
 q3 "teaches": read BESIDE ITS ANCHOR, does it teach a student something - a statement with its needed condition? Compact
    anchor-relative formats DO teach ({ex}). NO for a heading or label, a method tip, a missing condition, or a pure algebraic
    restatement / rearrangement / substitution step of the anchor.
Be strict and literal: a tile passes only if all four are clearly yes.{unsure}
For the ANCHOR answer "anchor_recognisable": a recognisable formula, law, reaction, concept or named structure (not a worked calculation)."""
V2_EX = {"Chemistry": 'under "Kp = Kc(RT)^Δn", "Δn = 0: Kp = Kc" teaches; under "SN1 reaction", "3° RX reacts fastest" teaches',
         "Mathematics": 'under "∫ sec x dx", "= log|sec x + tan x| + C" teaches; under "Geometric series sum", "Converges for |r| < 1" teaches'}
FLASH_TAIL = """
FIRST-PASS ANSWERS: answer each of the four questions "yes", "no" or "unsure" (never guess: "unsure" sends the tile to a senior
checker, so use it whenever you are not certain). Return JSON: {"verdicts": [{"set": "<id>", "anchor_recognisable": "yes|no|unsure",
"facts": [{"i": <index>, "correct": "yes|no|unsure", "entailed": "...", "this_anchor": "...", "better": "<anchor or null>",
"teaches": "...", "why": "<= 12 words"}]}]}"""
PRO_TAIL = """
Only some facts of each set are shown (their index i is kept). For each fact with a TRAP (a look-alike anchor it is confused with)
answer "false_of_lookalike" - is the tile FALSE / not true of that look-alike anchor? - and "correction_ok" - is the correction line
correct and grounded? q0 applies to trap facts and corrections too.
QUESTIONS (if given): for each trimmed stem answer stem_ok - does the trimmed stem still have exactly the given answer, with no other option fitting?
Return JSON: {"verdicts": [{"set": "<id>", "anchor_recognisable": bool, "facts": [{"i": <index>, "correct": bool, "entailed": bool,
"this_anchor": bool, "better": "<anchor or null>", "teaches": bool, "why": "<= 12 words"}], "trap_ok": [{"i": <index>,
"false_of_lookalike": bool, "correction_ok": bool}]}], "questions": [{"q": "<id>", "stem_ok": bool}]}"""

# ---------------------------------------------------------------------------------------------------------------- escalation ($0)
RISK = {"number": re.compile(r"\d|[½¼¾⅓⅔]|10[⁰-⁹⁻]|[⁰-⁹](?![⁺⁻])"),
        "ratio": re.compile(r"∝|\d\s?:\s?\d|(?<=[\w)²³⁰-⁹₀-₉°])\s?/\s?(?=[\w(√Δ])|\bratio\b|\btimes\b|\bper\b", re.I),  # not the "Label:" colon
        "sign": re.compile(r"(?:^|[\s=(])[−+±]\s?[\dΔA-Za-zα-ω]|\bnegative\b|\bpositive\b|\bsign\b|[<>]\s?0\b|\b(?:endo|exo)thermic\b|\bgain|\bloss|\breleas|\babsorb", re.I),  # "+ΔH", "endothermic": a sign claim
        "order": re.compile(r"[<>≤≥]|\border\b|\btrend\b|\bincreas|\bdecreas|\b(?:high|low|great|small|larg|strong|weak|fast|slow)er\b|\bmore than\b|\bless than\b|\bmost\b|\bleast\b", re.I)}
SUBJECT_RISK = {"Chemistry": {"reaction": re.compile(r"[→⇌]|\breagent|\byields?\b|\bgives?\b|\bproducts?\b|\bforms?\b|\breaction\b|\breduc|\boxidi|\bsynthes|\btest\b|\brearrang", re.I),
                              "named_reaction": re.compile(r"\b[A-Z][a-z]+(?:[-–][A-Z][a-z]+)*(?:'s|’s)?\s(?:reaction|rearrangement|synthesis|test|reagent|condensation|coupling|reduction|oxidation|process|rule|halogenation)\b")},
                "Mathematics": {"identity": re.compile(r"[=≡⇔]"),
                                "limit_special": re.compile(r"\blim\b|→|∞|\btends?\b|\bapproach|\b(?:sin|cos|tan|log|ln)\s?\(?(?:0|1|π|e)\b|π/\d|\b0!|\bspecial value", re.I),  # root 21 Dec: limits + special values
                                "condition_domain": re.compile(r"[≠∈∉⊂⊆]|\|[a-zx]\|\s?[<>≤≥]|\bdomain\b|\brange\b|\bdefined\b|\bexists?\b|\bif\b|\bwhen\b|\bfor all\b|\bonly\b|\bconverg|\bcontinu|\bdifferentiab|\bcondition", re.I)}}


def risks(text: str, subject: str, trap: bool) -> list:
    t = text.replace("\u00ad", "")
    out = [k for k, rx in {**RISK, **SUBJECT_RISK.get(subject, {})}.items() if rx.search(t)]
    return out + (["trap"] if trap else [])


def _sampled(sid: str, text: str) -> bool:
    return int(hashlib.sha1(f"{sid}|{text}".encode()).hexdigest(), 16) % CALIB_SHARE == 0  # deterministic 25% of Flash accepts


def _src(c: dict, quotes: list) -> dict:
    """The source card for a verifier: title, formula, gist, core, trap + any other field that holds a quote (example / insight /
    shortcut only when quoted) - the same evidence, fewer tokens."""
    t = card_text(c)
    keep = ("title", "formula", "gist", "core", "trap")
    return {"card_id": c["id"], **{k: v for k, v in t.items() if v and (k in keep or any(norm(q) in norm(v) for q in quotes))}}


def _body(it: dict, idx: list | None = None, traps: bool = False) -> dict:
    qs = [f["source_quote"] for f in it["set"]["fact_pool"]]
    return {"set": it["cluster"][0]["id"], "source_cards": [_src(c, qs) for c in it["cluster"]], "anchor": it["set"]["anchor"]["text"],
            "facts": [{"i": i, "text": f["text"], "quote": f["source_quote"],
                       **({"trap_lookalike_anchor": f["_trap"]["anchor"], "trap_correction": f["_trap"]["correction"]} if traps and f.get("_trap") else {})}
                      for i, f in enumerate(it["set"]["fact_pool"]) if idx is None or i in idx]}


Q = ("correct", "entailed", "this_anchor", "teaches")


def _yes(v) -> bool:
    return v is True or str(v).strip().lower() in ("yes", "true")


def verify_tiered(run: Run, items: list, others: list, subject: str, mode: str, stats: dict, questions: list | None = None) -> list:
    """REQ-9303..9305. mode: canary (tiered + 25% Pro calibration of Flash accepts), tiered, all_pro (every fact to Pro)."""
    rules = V2_VERIFY.format(subject=subject, ex=V2_EX[subject], unsure="")
    oth = "\n\nOTHER ANCHORS: " + json.dumps(others, ensure_ascii=False)
    flash: dict = {}  # (set, i) -> verdict
    anchor_ok: dict = {}
    if mode != "all_pro":
        for k in range(0, len(items), FLASH_SETS):
            chunk = items[k:k + FLASH_SETS]
            r = _json(run.ai("text", *FLASH, "Reply with JSON only.", rules + FLASH_TAIL + oth + "\n\nSETS:\n" + json.dumps([_body(it) for it in chunk], ensure_ascii=False),
                             est=0.02, params=FLASH_V_PARAMS))
            for v in (r or {}).get("verdicts") or []:
                anchor_ok[v.get("set")] = _yes(v.get("anchor_recognisable"))
                for x in v.get("facts") or []:
                    flash[(v.get("set"), x.get("i"))] = {**x, **{q: _yes(x.get(q)) for q in Q}, "unsure": any(str(x.get(q)).lower() == "unsure" for q in Q)}
    # escalation
    to_pro: dict = collections.defaultdict(list)
    for it in items:
        sid = it["cluster"][0]["id"]
        for i, f in enumerate(it["set"]["fact_pool"]):
            stats["facts_checked"] += 1
            if mode == "all_pro":
                f["_tier"] = ("pro", ["all_pro"])
                to_pro[sid].append(i)
                stats["escalated"] += 1
                stats["escalate_why"]["all_pro"] += 1
                continue
            x = flash.get((sid, i)) or {}
            why = risks(f["text"], subject, bool(f.get("_trap")))
            if not all(bool(x.get(q)) for q in Q) or not anchor_ok.get(sid):
                why = ["flash_unsure" if x.get("unsure") else "flash_no"] + why
            if why:
                f["_tier"] = ("pro", why)
                to_pro[sid].append(i)
                stats["escalated"] += 1
                for w in why:
                    stats["escalate_why"][w] += 1
            elif mode == "canary" and _sampled(sid, f["text"]):
                f["_tier"] = ("flash+calib", [])
                to_pro[sid].append(i)
                stats["calib_sampled"] += 1
            else:
                f["_tier"] = ("flash", [])
    # Pro: only the escalated / sampled facts, PRO_FACTS per call (+ the trimmed Rapid Fire stems on the first call)
    pro: dict = {}
    pro_anchor: dict = {}
    order = [it for it in items if to_pro.get(it["cluster"][0]["id"])]
    chunks, cur, n = [], [], 0
    for it in order:
        m = len(to_pro[it["cluster"][0]["id"]])
        if cur and n + m > PRO_FACTS:
            chunks.append(cur)
            cur, n = [], 0
        cur.append(it)
        n += m
    if cur or questions:
        chunks.append(cur)
    prules = V2_VERIFY.format(subject=subject, ex=V2_EX[subject], unsure=" If unsure, answer false.") + PRO_TAIL
    for k, chunk in enumerate(chunks):
        qs = questions if k == 0 and questions else None
        if not chunk and not qs:
            continue
        try:
            r = _json(run.ai("text", *PRO, "Reply with JSON only.", prules + oth + "\n\nSETS:\n" + json.dumps([_body(it, to_pro[it["cluster"][0]["id"]], True) for it in chunk], ensure_ascii=False)
                             + ("\n\nQUESTIONS:\n" + json.dumps([{kk: q[kk] for kk in ("q", "stem", "full", "options", "answer")} for q in qs], ensure_ascii=False) if qs else ""),
                             est=0.06, params=pro_params()))
        except CapReached:
            if not OPTS.get("harvest"):
                raise
            stats["harvest_missed_chunks"] = stats.get("harvest_missed_chunks", 0) + 1  # $0 harvest: a cache miss is skipped, never paid
            continue
        stats["pro_calls"] += 1
        for v in (r or {}).get("questions") or []:
            for q in qs or []:
                if q["q"] == v.get("q"):
                    q["stem_ok"] = bool(v.get("stem_ok"))
        for v in (r or {}).get("verdicts") or []:
            pro_anchor[v.get("set")] = bool(v.get("anchor_recognisable"))
            tv = {t.get("i"): t for t in v.get("trap_ok") or []}
            for x in v.get("facts") or []:
                pro[(v.get("set"), x.get("i"))] = dict(x, _trap=tv.get(x.get("i")) or {})
                stats["pro_verdicts"].append({"set": v.get("set"), "i": x.get("i"), "ok": all(bool(x.get(q)) for q in Q), "q": {q: bool(x.get(q)) for q in Q}})
    kept = []
    for it in items:
        sid = it["cluster"][0]["id"]
        if not (pro_anchor.get(sid) if sid in pro_anchor else anchor_ok.get(sid)):
            stats["reject"]["verifier_anchor"] += 1
            stats["verifier_why"].append(f"ANCHOR {it['set']['anchor']['text']}: not recognisable")
            continue
        pool = []
        for i, f in enumerate(it["set"]["fact_pool"]):
            tier, why = f.pop("_tier")
            x = pro.get((sid, i)) if tier != "flash" else flash.get((sid, i))
            x = x or {}
            q = {kk: bool(x.get(kk)) for kk in Q}
            if tier == "flash+calib":  # calibration: Pro's verdict on a Flash accept (any reject wins); counted only when Pro saw the fact
                agree = all(q.values())
                stats["calib_evaluated"] += 1
                stats["calib_agree"] += agree
                if not agree:
                    stats["calib_disagree"].append({"set": sid, "fact": f["text"], "pro": q, "why": x.get("why") or ""})
            failed = [kk for kk, ok in q.items() if not ok]
            if failed == ["this_anchor"] and x.get("better"):  # root 21 Dec repair: a fact that is right but belongs under another anchor
                stats.setdefault("reanchor", []).append({"from_anchor": it["set"]["anchor"]["text"], "fact": f["text"], "quote": f.get("source_quote"),
                                                         "source_card_id": f.get("source_card_id"), "level": f.get("level"), "better": str(x["better"])[:160]})
            if failed:
                for kk in failed:
                    stats["reject"]["verifier_" + kk] += 1
                stats["verifier_why"].append(f"{f['text']} [{'/'.join(failed)}] ({tier}): {x.get('why') or ''}")
                if not q["correct"]:
                    stats["card_review"].append({"card": f.get("source_card_id"), "fact": f["text"], "quote": f.get("source_quote"), "why": x.get("why") or "", "tier": tier})
                continue
            by = PRO[1] if tier != "flash" else FLASH[1]
            f["verify"] = {"ok": True, "by": f"factory-v2:{by}", "q": q, "tier": tier, **({"escalated": why} if why else {}), "why": (x.get("why") or "")[:80]}
            if f.get("_trap"):
                t = x.get("_trap") or {}
                if tier != "flash" and t.get("false_of_lookalike") and t.get("correction_ok"):
                    f["_trap"]["verified"] = True
                    stats["traps_verified"] += 1
                else:
                    f.pop("_trap")
                    stats["traps_dropped_by_verifier"] += 1
            stats["accepted_by_" + tier.split("+")[0]] += 1
            pool.append(f)
        if len(pool) < 2:
            stats["reject"]["under_2_after_verify"] += 1
            continue
        it["set"]["fact_pool"] = pool
        kept.append(it)
    return kept


# ---------------------------------------------------------------------------------------------------------------- build
def booked(db, bucket: str, chs: list, since: str) -> float:
    return round(sum(x.get("usd", 0) for x in db["wc_spend"].find({"bucket": bucket, "chapter": {"$in": [f"matchfac:{c}" for c in chs]}, "at": {"$gte": since}}, {"usd": 1})), 4)


def new_stats(ch: str) -> dict:
    C = collections.Counter
    return {"chapter": ch, "skipped_by_model": 0, "traps": 0, "traps_verified": 0, "traps_unresolved": 0, "traps_dropped_by_verifier": 0, "budget_skipped_batches": 0,
            "verifier_why": [], "lint_examples": [], "lint": C(), "reject": C(), "trap_sources": C(), "card_review": [], "notation": C(),
            "facts_checked": 0, "escalated": 0, "escalate_why": C(), "calib_sampled": 0, "calib_evaluated": 0, "calib_agree": 0, "calib_disagree": [], "pro_calls": 0,
            "accepted_by_flash": 0, "accepted_by_pro": 0, "struct_sets": 0, "writer_cards": 0, "writer_skips": [], "pro_verdicts": [], "circle_tightened": 0, "circle_misfit": 0}


def build(db, subj: str, ch: str, budget: float, mode: str, repair: bool = False) -> dict:
    S = SUBJ[subj]
    subject = S["subject"]
    run = Run(f"matchfac:{ch}", booked(db, S["bucket"], [ch], "") + budget, S["bucket"])
    stats = new_stats(ch)
    u0 = Run.spent_bucket(S["bucket"])
    live = v1.live_cards(db, ch)
    pilot = v1.used_cards(db, ch)  # REQ-9313: the pilot Chemical Bonding sets keep their cards
    eligible, skipped = screen([c for c in live if c["id"] not in pilot], subject)
    if repair:  # coverage repair: only eligible cards no published set cites yet, add-only
        cited = {c for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"source_card_ids": 1}) for c in x.get("source_card_ids") or []}
        eligible = [c for c in eligible if c["id"] not in cited]
    stats.update(live_cards=len(live), pilot_cards=len(pilot), eligible=len(eligible), skipped=len(skipped),
                 skip_reasons=dict(collections.Counter(s["reason"] for s in skipped)))
    drafted, writer = [], []
    for c in eligible:
        d = struct_draft(c, subject)
        if d:
            stats["struct_sets"] += 1
            drafted.append(d)
        else:
            writer.append(c)
    stats["writer_cards"] = len(writer)
    rules = writer_rules(subject) + (v1.REPAIR_NOTE if repair else "")
    for k in range(0, len(writer), WRITE_CARDS):
        try:
            drafted += v1.draft(run, ch, [[c] for c in writer[k:k + WRITE_CARDS]], stats, rules=rules, subject=subject, params=writer_params())
        except CapReached:
            stats["budget_skipped_batches"] += 1
    for d in drafted:  # every Physics-era gate on the structured drafts too (the writer's go through draft())
        d["set"]["fact_pool"] = [f for f in d["set"]["fact_pool"] if not lint.fact_flags(f["text"])]
    drafted = [d for d in drafted if len(d["set"]["fact_pool"]) >= 2]
    stats["drafted_sets"] = len(drafted)
    canon = lint.chapter_canon([d["set"]["anchor"]["text"] for d in drafted] + [f["text"] for d in drafted for f in d["set"]["fact_pool"]]
                               + [t for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"anchor.text": 1, "fact_pool.text": 1})
                                  for t in [x["anchor"]["text"]] + [f["text"] for f in x["fact_pool"]]])
    for d in drafted:
        for tile in [d["set"]["anchor"]] + d["set"]["fact_pool"]:
            c2 = lint.notation(lint.subject_fix(canon(tile["text"]), subject))[0]
            stats["notation"]["canon"] += c2 != tile["text"]
            tile["text"] = c2
        d["set"]["fact_pool"] = [f for f in d["set"]["fact_pool"] if tilefit.fits(f["text"]) and not lint.fact_flags(f["text"])]
    drafted = [d for d in drafted if len(d["set"]["fact_pool"]) >= 2 and tilefit.fits(d["set"]["anchor"]["text"]) and not lint.anchor_flags(d["set"]["anchor"]["text"])]
    if OPTS["circle"]:  # phase 94b soft preference: a $0 notation-only tightening when that alone fits the circle; else kept (square)
        for d in drafted:
            a = d["set"]["anchor"]["text"]
            if not tilefit.circle_fits(a):
                n = lint.circle_tighten(a)
                if n != a and tilefit.circle_fits(n) and tilefit.fits(n):
                    d["set"]["anchor"]["text"] = n
                    stats["circle_tightened"] += 1
                else:
                    stats["circle_misfit"] += 1
    try:
        v1.name_traps(run, drafted, stats)
    except CapReached:
        stats["budget_skipped_batches"] += 1
    v1.resolve_traps(db, ch, drafted, stats)
    qcand = [] if repair else v1.qa_candidates(db, ch)
    others = sorted({d["set"]["anchor"]["text"] for d in drafted} | {x["anchor"]["text"] for x in db[SETS].find(
        {"chapter_id": ch, "status": "published", "owner": {"$nin": [] if repair else ["mf", "mq"]}}, {"anchor.text": 1})})  # cache safety: never this factory's own stored sets
    try:
        kept = verify_tiered(run, drafted, others, subject, mode, stats, [q for q in qcand if q["trimmed"]])
    except CapReached:  # REQ-9212: nothing unverified is ever stored
        stats["budget_skipped_batches"] += 1
        stats["reject"]["unverified_budget"] += len(drafted)
        kept = []
    seen: dict = {}
    if repair:
        for x in db[SETS].find({"chapter_id": ch, "status": "published"}, {"set_id": 1, "fact_pool.text": 1}):
            for f in x["fact_pool"]:
                seen.setdefault(lint.fkey(f["text"]), x["set_id"])
    sets = [x for x in (v1.to_v1(ch, it, stats, seen, subject=subject) for it in kept) if x]
    v1.link_traps(sets, stats)
    for x in sets:
        for f in x["fact_pool"]:
            f.pop("_trap", None)
            f.pop("_from", None)
    qa = v1.qa_sets(db, ch, stats, qcand, subject=subject) if not repair else []
    for x in qa:  # subject canon on the tiles; the quotes stay verbatim
        x["anchor"]["text"] = lint.notation(lint.subject_fix(x["anchor"]["text"], subject))[0]
        for f in x["fact_pool"]:
            f["text"] = lint.notation(lint.subject_fix(f["text"], subject))[0]
    qa = [x for x in qa if lint.QBLANK(x["anchor"]["text"]) and tilefit.fits(x["anchor"]["text"]) and all(tilefit.fits(f["text"]) for f in x["fact_pool"])]
    stats.update(accepted_sets=len(sets), qa=len(qa), spent=round(Run.spent_bucket(S["bucket"]) - u0, 4), ai_calls=run.ai_calls, cached_ai=run.cached_ai)
    return {"stats": stats, "sets": sets, "qa": qa, "skipped": skipped, "eligible_ids": [c["id"] for c in eligible]}


def _jsonable(st: dict) -> dict:
    return {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in st.items()}


def run_chapters(subj: str, chs: list, budget: float, name: str, mode: str, dry: bool = False, since: str | None = None, repair: bool = False) -> dict:
    S = SUBJ[subj]
    db = sync_db()
    check(f"{S['bucket']}-{name}", S["bucket"], S["cap"])
    elig = {ch: len(screen([c for c in v1.live_cards(db, ch) if c["id"] not in v1.used_cards(db, ch)], S["subject"])[0]) for ch in chs}
    est = round(sum(elig.values()) * (PER_ELIGIBLE_PRO if mode == "all_pro" else PER_ELIGIBLE) * (0.5 if repair else 1), 4)
    if since:  # the plan's declared budget is CUMULATIVE over the subject: a restart never re-declares it
        spent = booked(db, S["bucket"], chapters(db, subj), since)
        if spent >= budget:
            raise SystemExit(f"REFUSED: plan budget ${budget:.4f} already booked (${spent:.4f} since {since}) - nothing spent")
        budget = round(budget - spent, 4)
        est = min(est, budget)
    if budget + 1e-9 < est:
        raise SystemExit(f"REFUSED: declared budget ${budget:.4f} is below the estimate ${est:.4f} ({elig}) - nothing spent")
    os.makedirs(CKPT, exist_ok=True)
    out, left = {}, budget
    suffix = ".repair" if repair else ""
    for ch in chs:
        cp = f"{CKPT}/{ch}{suffix}.json"
        if since and not dry and os.path.exists(cp) and json.load(open(cp)).get("at", "") >= since and json.load(open(cp)).get("mode") == mode:
            print("MATCHFAC2-RESUME-SKIP", ch, flush=True)
            continue
        r = build(db, subj, ch, left, mode, repair=repair)
        left -= r["stats"]["spent"]
        rep = {"status": "dry"}
        if not dry:
            rep = importer.import_batch(r["sets"], "mf", db=db) if r["sets"] else {"status": "empty"}
            if r["qa"]:
                rep["qa"] = importer.import_batch(r["qa"], "mq", db=db)
            if not repair:  # a rebuild of the chapter: this factory's older sets that the new pass did not produce retire (pilot sets never)
                ids = [x["set_id"] for x in r["sets"] + r["qa"]]
                rep["retired_stale"] = db[SETS].update_many({"chapter_id": ch, "status": "published", "owner": {"$in": ["mf", "mq"]}, "set_id": {"$nin": ids}},
                                                            {"$set": {"status": "retired", "retire_reason": f"factory v2 rebuild ({mode}) {now()[:16]}"}}).modified_count
                if rep["retired_stale"]:
                    from features.match.store import refresh_chapter
                    refresh_chapter(db, ch)
        st = _jsonable(r["stats"])
        json.dump({"at": now(), "chapter": ch, "subject": subj, "mode": mode, "dry": dry, "stats": st, "sets": r["sets"], "qa": r["qa"], "skipped": r["skipped"],
                   "eligible_ids": r["eligible_ids"], "import": rep}, open(cp, "w"), ensure_ascii=False, indent=1, default=str)
        out[ch] = {k: st.get(k) for k in ("live_cards", "eligible", "skipped", "struct_sets", "writer_cards", "drafted_sets", "accepted_sets", "qa", "traps",
                                           "facts_checked", "escalated", "calib_sampled", "calib_agree", "spent", "ai_calls", "cached_ai")}
        out[ch]["imported"] = rep.get("imported"), len(rep.get("rejected") or [])
        print("MATCHFAC2-CHAPTER", ch, json.dumps(out[ch], ensure_ascii=False, default=str), flush=True)
        from features.witcards.engine.watchdog import held_exit
        held_exit()
    return {"estimate": est, "eligible": elig, "chapters": out, "bucket_spent": round(Run.spent_bucket(S["bucket"]), 4)}


# ---------------------------------------------------------------------------------------------------------------- reports ($0)
def chapter_report(db, ch: str) -> dict:
    """REQ-9310: eligible, coverage of eligible + of all, sets per band, ceiling, traps, Q<->A, spend, $/eligible, escalation, agreement."""
    from features.match.engine import level_window
    sets = list(db[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
    live = {c["id"] for c in v1.live_cards(db, ch)}
    cited = {c for x in sets for c in x.get("source_card_ids") or []} & live
    row = db["match_v1_chapters"].find_one({"chapter_id": ch}, {"_id": 0}) or {}
    cks = [json.load(open(p)) for p in (f"{CKPT}/{ch}.json", f"{CKPT}/{ch}.repair.json") if os.path.exists(p)]
    st = cks[0]["stats"] if cks else {}
    elig = set(cks[0]["eligible_ids"]) if cks else set()
    spent = round(sum(x.get("usd", 0) for x in db["wc_spend"].find({"chapter": f"matchfac:{ch}", "bucket": {"$in": [s["bucket"] for s in SUBJ.values()]}}, {"usd": 1})), 4)
    deal = {L: len(level_window(sets, L)["sets"]) for L in (20, 50, 85)}
    fc = sum(c["stats"].get("facts_checked", 0) for c in cks)
    sampled = sum(c["stats"].get("calib_sampled", 0) for c in cks)
    return {"chapter": ch, "live_cards": len(live), "eligible": len(elig), "skipped": st.get("skipped"), "skip_reasons": st.get("skip_reasons"),
            "cited_cards": len(cited), "coverage_eligible": round(len(cited & elig) / max(1, len(elig)), 3), "coverage_all": round(len(cited) / max(1, len(live)), 3),
            "sets": len(sets), "card_sets": sum(x["kind"] != "question" for x in sets), "qa": sum(x["kind"] == "question" for x in sets),
            "bands": dict(collections.Counter(v1._band(x["level"]) for x in sets)), "content_ceiling": row.get("content_ceiling"),
            "deal_L20_full_cap3": deal[20] >= 3, "deal_L50_full_cap4": deal[50] >= 4, "window_sets": deal,
            "traps": sum(1 for x in sets for f in x["fact_pool"] if f.get("trap")), "spent": spent, "usd_per_eligible": round(spent / max(1, len(elig)), 5),
            "usd_per_set": round(spent / max(1, len(sets)), 4), "struct_sets": st.get("struct_sets"), "writer_cards": st.get("writer_cards"),
            "facts_checked": fc, "escalation_pct": round(100 * sum(c["stats"].get("escalated", 0) for c in cks) / max(1, fc), 1),
            "calib_sampled": sampled, "calib_agree": sum(c["stats"].get("calib_agree", 0) for c in cks),
            "accepted_by_flash": st.get("accepted_by_flash"), "accepted_by_pro": st.get("accepted_by_pro"), "rejects": st.get("reject")}


def sheet(db, ch: str, n: int = 20) -> str:
    sets = sorted(db[SETS].find({"chapter_id": ch, "status": "published", "owner": "mf"}, {"_id": 0}), key=lambda x: (x["level"], x["set_id"]))
    pick = list({x["set_id"]: x for x in ([sets[round(i * (len(sets) - 1) / max(1, n - 1))] for i in range(min(n, len(sets)))] if sets else [])}.values())
    L = [f"# Sample sheet · {ch} · {len(pick)} of {len(sets)} factory sets (v2)", ""]
    for i, x in enumerate(pick, 1):
        sch = "ok" if not list(importer._VALIDATOR.iter_errors(x)) else "SCHEMA FAIL"
        af = lint.anchor_flags(x["anchor"]["text"]) + ([] if tilefit.fits(x["anchor"]["text"]) else ["no_fit"])
        L += [f"## {i}. {x['anchor']['text']}  ·  L{x['level']} ({x['kind']})  ·  `{x['set_id']}`", f"- level reason: {x['level_reason']}", f"- why: {x['anchor']['why']}",
              f"- lint/fit: {', '.join(af) or 'clean'} · schema: {sch} · sources: {', '.join(x['source_card_ids'])}", "",
              "| # | tile | L | quote (verbatim) | card | q0 / q1 / q2 / q3 | tier (escalated because) | lint/fit | trap |", "|---|---|---|---|---|---|---|---|---|"]
        for j, f in enumerate(x["fact_pool"], 1):
            v = f.get("verify") or {}
            q = v.get("q") or {}
            fl = lint.fact_flags(f["text"]) + ([] if tilefit.fits(f["text"]) else ["no_fit"])
            tr = f"→ {f['trap']['anchor_set_id']}: {f['trap']['correction']}" if f.get("trap") else ""
            L.append(f"| {j} | {f['text'].replace(chr(173), '').replace('|', chr(92) + '|')} | {f['level']} | {f['source_quote'].replace('|', chr(92) + '|')} | {f.get('source_card_id', '')} | "
                     f"{' / '.join('yes' if q.get(k) else 'no' for k in Q)} | {v.get('tier', '')} {('(' + ', '.join(v['escalated']) + ')') if v.get('escalated') else ''} | {', '.join(fl) or 'clean'} | {tr} |")
        L.append("")
    return "\n".join(L)


def calib_path(subj: str) -> str:
    return f"{OUT}/calib_{subj}.json"


def calibration(subj: str, chs: list) -> dict:
    cks = [json.load(open(f"{CKPT}/{ch}.json")) for ch in chs if os.path.exists(f"{CKPT}/{ch}.json")]
    n = sum(c["stats"].get("calib_evaluated", c["stats"].get("calib_sampled", 0)) for c in cks)  # a sample in a set whose anchor failed is not a verdict
    k = sum(c["stats"].get("calib_agree", 0) for c in cks)
    r = k / n if n else 0.0
    return {"subject": subj, "at": now(), "chapters": chs, "sampled": n, "agree": k, "agreement": round(r, 4), "threshold": CALIB_MIN,
            "all_pro": r < CALIB_MIN, "disagreements": [d for c in cks for d in c["stats"].get("calib_disagree", [])]}


def probe_pro(subj: str, ch: str, level: str, budget: float) -> dict:
    """Root-gated measurement: the same chapter's escalated facts verified by Pro at `level` thinking vs the cached default (high)
    verdicts. Writer + Flash + high Pro come from the cache ($0); only the `level` Pro calls are paid. Nothing is stored."""
    db = sync_db()
    keep = dict(OPTS)
    OPTS.update(writer_lean=False, pro_thinking=None)
    hi = build(db, subj, ch, budget, "canary")["stats"]  # cached where the escalation set is unchanged; it is the chapter's real high pass either way
    OPTS["pro_thinking"] = level
    lo = build(db, subj, ch, max(0.0, budget - hi["spent"]), "canary")["stats"]
    OPTS.update(keep)
    A = {(v["set"], v["i"]): v for v in hi["pro_verdicts"]}
    B = {(v["set"], v["i"]): v for v in lo["pro_verdicts"]}
    both = sorted(set(A) & set(B), key=str)
    dis = [{"set": k[0], "i": k[1], "high": A[k]["q"], level: B[k]["q"]} for k in both if A[k]["ok"] != B[k]["ok"]]
    return {"chapter": ch, "level": level, "facts": len(both), "agree": len(both) - len(dis), "agreement": round((len(both) - len(dis)) / max(1, len(both)), 4),
            "high_rejects_level_accepts": sum(1 for d in dis if not all(d["high"].values())), "level_rejects_high_accepts": sum(1 for d in dis if all(d["high"].values())),
            "spent_high": hi["spent"], "spent_level": lo["spent"], "disagreements": dis, "hi_cached": hi["cached_ai"], "hi_paid_calls": hi["ai_calls"]}


def pending_q0(budget: float) -> dict:
    """root 21 Dec: $0-drafted rewrites (garbled / truncated tiles) Pro-verified (q0-q3) in the next paid batch, applied only on a pass.
    One Pro call; charged to match-jee-chem (the $4.03 Physics carried there). An anchor rewrite republishes its retired set."""
    from features.match.store import refresh_chapter
    db = sync_db()
    d = json.load(open(f"{OUT}/pending_q0.json"))
    run = Run("matchfac:pending-q0", booked(db, "match-jee-chem", ["pending-q0"], "") + budget, "match-jee-chem")
    bodies, sets = [], {}
    for it in d["items"]:
        x = sets.get(it["set_id"]) or db[SETS].find_one({"set_id": it["set_id"]}, {"_id": 0})
        sets[it["set_id"]] = x
        if it["target"] == "anchor":
            x["anchor"]["text"] = it["to"]
        else:
            for f in x["fact_pool"]:
                if f["fact_id"] == it["target"]:
                    f["text"] = it["to"]
    for sid, x in sets.items():
        cards = list(db["witcards"].find({"id": {"$in": x["source_card_ids"]}}, {"_id": 0}))
        bodies.append({"set": sid, "source_cards": [_src(c, [f["source_quote"] for f in x["fact_pool"]]) for c in cards], "anchor": x["anchor"]["text"],
                       "facts": [{"i": i, "text": f["text"], "quote": f["source_quote"]} for i, f in enumerate(x["fact_pool"])]})
    rules = V2_VERIFY.format(subject="Physics / Chemistry (each set's own subject)", ex='under "F⃗ = m a⃗", "a ∝ F at fixed m" teaches', unsure=" If unsure, answer false.") + PRO_TAIL
    r = _json(run.ai("text", *PRO, "Reply with JSON only.", rules + "\n\nSETS:\n" + json.dumps(bodies, ensure_ascii=False), est=0.03, params=PRO_PARAMS)) or {}
    out = []
    for v in r.get("verdicts") or []:
        x = sets.get(v.get("set"))
        if not x:
            continue
        q = {x2.get("i"): {k: bool(x2.get(k)) for k in Q} for x2 in v.get("facts") or []}
        why = {x2.get("i"): x2.get("why") for x2 in v.get("facts") or []}
        keep = [dict(f, verify={**(f.get("verify") or {}), "ok": True, "by": f"pending-q0:{PRO[1]}", "q": q[i]}) for i, f in enumerate(x["fact_pool"]) if all((q.get(i) or {}).values()) and q.get(i)]
        dropped = [(f["text"], q.get(i), why.get(i)) for i, f in enumerate(x["fact_pool"]) if not (q.get(i) and all(q[i].values()))]
        ok = bool(v.get("anchor_recognisable")) and len(keep) >= 2
        if ok:
            x["fact_pool"] = keep
            x["status"] = "published"
            x.pop("retire_reason", None)
            importer.import_batch([x], x["set_id"].split("-", 1)[0], db=db, reason="root 21 Dec: garbled/truncated tile rewrite, Pro q0-q3 verified")
        else:
            db[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"status": "retired", "retire_reason": f"pending q0 {now()[:10]}: rewrite failed Pro ({dropped})"}})
        refresh_chapter(db, x["chapter_id"])
        out.append({"set_id": x["set_id"], "anchor": x["anchor"]["text"], "anchor_ok": bool(v.get("anchor_recognisable")), "published": ok, "dropped": dropped})
    return {"spent": round(run.spent(), 4), "results": out, "ai_calls": run.ai_calls, "cached_ai": run.cached_ai}


CIRCLE_W = """You shorten Match ANCHOR tiles. Each anchor is drawn inside a CIRCLE one tile wide: at most 3 short lines of about 9, 11
and 9 characters (Geist Bold, >= 12 px). For each item give ONE shorter anchor that names EXACTLY the same concept, law, reaction or
formula - so every listed fact still belongs to it - using the card's own wording or standard notation. NEVER abbreviate or truncate
a word, never drop a needed condition, never invent. Formulas may use an equivalent standard form (e.g. B = μ₀2m/(4πr³)).
If no faithful shorter anchor exists, answer null. Return JSON: {"items": [{"id": "<id>", "anchor": "<new anchor>" | null}]}"""
CIRCLE_V = """You are a strict JEE expert. Each item proposes a SHORTER anchor to replace an existing Match anchor. Answer for each:
"equivalent": does NEW name exactly the same concept / law / reaction / formula as OLD, so every listed FACT still belongs to it?
"correct" (q0): is NEW correct as standard NCERT/JEE notation and content? "recognisable": would a JEE student recognise NEW?
Be strict: if unsure, answer false. Return JSON: {"items": [{"id": "<id>", "equivalent": bool, "correct": bool, "recognisable": bool, "why": "<= 10 words"}]}"""


CIRCLE_GLYPHS = "₀₁₂₃₄₅₆₇₈₉ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ\u20d7\u0302"


def circle_artefacts(old: str, new: str) -> str:
    """root 21 Dec circle-rewrite QA ($0): '' or the reason a shorter anchor is refused - a subscript / arrow lost, a charge added, a
    spaced "/", an ASCII minus, an abbreviation dot or a word that is in no card ("Freqs", "indep", "Eequat")."""
    if [c for c in set(old) if c in CIRCLE_GLYPHS and c not in new]:
        return "glyph_lost"
    if any(c in new and c not in old for c in "⁻⁺"):
        return "charge_added"
    if re.search(r"/\s|\s/", new):
        return "spaced_slash"
    if re.search(r"(?<![A-Za-z])-(?=[A-Za-z0-9])", new) and not re.search(r"[A-Za-z]-[A-Za-z]", new):
        return "ascii_minus"
    if "." in re.sub(r"\d\.\d", "", new):
        return "abbreviation"
    W = lint._all_words()
    if any(w.lower() not in W and w.lower() not in old.lower() and not lint._chem(w) and not w[:1].isupper() for w in re.findall(r"[A-Za-z]{3,}", new)):
        return "non_word"
    if any(w.lower() not in W and w.lower() not in old.lower() and not lint._chem(w) and len(w) <= 5 for w in re.findall(r"[A-Za-z]{3,}", new)):
        return "non_word"
    return ""


def circle_rewrite(budget: float, dry: bool = False) -> dict:
    """root 21 Dec (approved <= 238 anchors, ~$0.70, match-jee-chem): anchors that still miss the circle get ONE shorter faithful
    anchor from the writer (Flash) or null; $0 gates (lint, circle + tile fit); Pro checks equivalence + q0 + recognisable. An
    equivalent anchor keeps its facts' q2 verdicts, so the facts are not re-verified. Applied through the importer."""
    db = sync_db()
    run = Run("matchfac:circle-rewrite", booked(db, "match-jee-chem", ["circle-rewrite"], "") + budget, "match-jee-chem")
    items = []
    for x in db[SETS].find({"status": "published", "kind": {"$ne": "question"}}, {"_id": 0}):
        if tilefit.circle_fits(x["anchor"]["text"]):
            continue
        c = db["witcards"].find_one({"id": x["source_card_ids"][0]}, {"_id": 0})
        t = card_text(c) if c else {}
        items.append({"x": x, "id": x["set_id"], "subject": x["subject"], "old": x["anchor"]["text"].replace("\u00ad", ""),
                      "card": {k: t.get(k, "") for k in ("title", "formula", "gist")}, "facts": [f["text"].replace("\u00ad", "") for f in x["fact_pool"]]})
    prop = {}
    for k in range(0, len(items), 20):
        ch = items[k:k + 20]
        r = _json(run.ai("text", *FLASH, "Reply with JSON only.", CIRCLE_W + "\n\nITEMS:\n" + json.dumps([{kk: it[kk] for kk in ("id", "old", "card", "facts")} for it in ch], ensure_ascii=False),
                         est=0.02, params=v1.FLASH_PARAMS)) or {}
        for v in r.get("items") or []:
            if v.get("anchor"):
                prop[v.get("id")] = str(v["anchor"])
    cand, gated = [], collections.Counter()
    for it in items:
        n = prop.get(it["id"])
        if not n:
            gated["writer_null"] += 1
            continue
        if "\n" in n and re.search(r"[-⁻\u00ad]\s*\n", n):
            gated["hyphen_split"] += 1
            continue
        n = lint.sign_minus(re.sub(r"\s+", " ", n).strip())  # the app wraps; never a writer's line break
        bad = circle_artefacts(it["old"], n)
        if bad:
            gated[bad] += 1
            continue
        n = lint.notation(lint.subject_fix(n, it["subject"]) if it["subject"] != "Physics" else lint.unglue(n))[0]
        n = tilefit.soft_hyphenate(n)
        if lint.akey(n) == lint.akey(it["old"]) or lint.anchor_flags(n) or not tilefit.fits(n) or not tilefit.circle_fits(n) or len(n.replace("\u00ad", "")) >= len(it["old"]):
            gated["gate"] += 1
            continue
        cand.append(dict(it, new=n))
    verdict = {}
    for k in range(0, len(cand), 40):
        ch = cand[k:k + 40]
        r = _json(run.ai("text", *PRO, "Reply with JSON only.", CIRCLE_V + "\n\nITEMS:\n" + json.dumps([{"id": c["id"], "old": c["old"], "new": c["new"].replace("\u00ad", ""), "card": c["card"], "facts": c["facts"]} for c in ch], ensure_ascii=False),
                         est=0.06, params=PRO_PARAMS)) or {}
        for v in r.get("items") or []:
            verdict[v.get("id")] = v
    done, rejected, by_owner = [], [], {}
    for c in cand:
        v = verdict.get(c["id"]) or {}
        if v.get("equivalent") and v.get("correct") and v.get("recognisable"):
            c["x"]["anchor"]["text"] = c["new"]
            by_owner.setdefault(c["id"].split("-", 1)[0], []).append(c["x"])
            done.append({"set_id": c["id"], "from": c["old"], "to": c["new"].replace("\u00ad", "")})
        else:
            rejected.append({"set_id": c["id"], "from": c["old"], "to": c["new"].replace("\u00ad", ""), "pro": {k: v.get(k) for k in ("equivalent", "correct", "recognisable")}, "why": v.get("why")})
    rep = {"misfits": len(items), "proposed": len(prop), "gated": dict(gated), "pro_checked": len(cand), "rewritten": len(done), "pro_rejected": len(rejected),
           "done": done, "rejected": rejected, "spent": round(run.spent(), 4), "ai_calls": run.ai_calls, "cached_ai": run.cached_ai}
    if not dry and by_owner:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="root 21 Dec circle-anchor rewrite (Flash shorter anchor, Pro equivalent + q0)").items() if k in ("imported", "rejected", "status")}
                         for o, xs in by_owner.items()}
    return rep


def carry(step: dict) -> dict:
    """root 21 Dec: when a subject's work ends, its unspent cap carries to the next subject - one ledger line, booked once per since."""
    from features.witcards.engine import approvals, core as wc
    led = wc.match_carries()
    if any(c.get("since") == step["since"] for c in led):
        return {"skipped": "already booked", "carries": led}
    fr, to = step["carry"]["from"], step["carry"]["to"]
    amt = round(wc.BUCKETS[fr] - Run.spent_bucket(fr), 4)
    if amt <= 0:
        return {"skipped": f"nothing left in {fr}"}
    c = {"from": fr, "to": to, "amount": amt, "since": step["since"], "at": now(), "note": step.get("note", "")}
    json.dump(led + [c], open(wc.MATCH_CARRIES, "w"), indent=1)
    wc.BUCKETS[fr] = round(wc.BUCKETS[fr] - amt, 4)
    wc.BUCKETS[to] = round(wc.BUCKETS[to] + amt, 4)
    approvals.APPROVALS[fr + "-*"]["cap"] = round(approvals.APPROVALS[fr + "-*"]["cap"] - amt, 4)
    approvals.APPROVALS[to + "-*"]["cap"] = round(approvals.APPROVALS[to + "-*"]["cap"] + amt, 4)
    _caps()
    print("MATCHFAC2-CARRY", json.dumps(c), flush=True)
    return c


def lane(plan) -> None:
    """A plan, or a list of plans run in order (root 21 Dec: Chemistry repair -> carry -> Maths canary_pro -> Maths scale)."""
    if isinstance(plan, list):
        for p in plan:
            if p.get("carry"):
                carry(p)
            else:
                lane_one(p)
        return
    lane_one(plan)


def lane_one(plan: dict) -> None:
    """Supervised wc_matchfac (REQ-9308): holds, preview flag (supervisor-only), disk guard (watchdog), checkpoint resume, one
    cumulative plan budget, evidence at the end of each batch. Non-canary batches need the canary's calibration file."""
    subj = plan["subject"]
    OPTS.update({k: plan[k] for k in OPTS if k in plan})
    db = sync_db()
    B = batches(db, subj)
    for pre in plan.get("pre") or []:  # one-time measurements before the batches, e.g. "probe_pro:medium:jee-chem-11-thermodynamics:0.20"
        done = f"{OUT}/pre_{pre.replace(':', '_')}.json"
        if os.path.exists(done) and json.load(open(done)).get("since") == plan["since"]:
            continue
        check(f"{SUBJ[subj]['bucket']}-probe", SUBJ[subj]["bucket"], SUBJ[subj]["cap"])
        if pre.startswith("pending_q0:"):
            rr = pending_q0(float(pre.split(":")[1]))
        else:
            kind, level, ch, bud = pre.split(":")
            rr = probe_pro(subj, ch, level, float(bud))
        json.dump(dict(rr, since=plan["since"]), open(done, "w"), ensure_ascii=False, indent=1)
        print("MATCHFAC2-PRE", pre, json.dumps({k: v for k, v in rr.items() if k != "disagreements"}), flush=True)
    for name in plan["batches"]:
        ev = f"{OUT}/w4_{subj}_batch_{name}.json"
        if os.path.exists(ev) and json.load(open(ev)).get("since") == plan["since"]:
            continue
        if name == "circle_rewrite":  # root 21 Dec: at a batch boundary, its own approved cap (plan "circle_budget")
            check(f"{SUBJ[subj]['bucket']}-circle", SUBJ[subj]["bucket"], SUBJ[subj]["cap"])
            rr = circle_rewrite(float(plan.get("circle_budget", 0.8)))
            json.dump(dict(rr, since=plan["since"], at=now()), open(ev, "w"), ensure_ascii=False, indent=1, default=str)
            print("MATCHFAC2-CIRCLE", json.dumps({k: v for k, v in rr.items() if k not in ("done", "rejected")}), flush=True)
            continue
        if name == "canary_pro_recheck":  # root 21 Dec (Maths): every published canary fact re-verified by Pro; fails retire, sets under minimum drop
            from features.match import repair2
            check(f"{SUBJ[subj]['bucket']}-canary-pro", SUBJ[subj]["bucket"], SUBJ[subj]["cap"])
            items = [{"set_id": x["set_id"]} for x in db[SETS].find({"status": "published", "chapter_id": {"$in": B["canary"]}, "set_id": {"$regex": "^m[fq]-"}}, {"_id": 0, "set_id": 1})]
            rr = repair2.recheck(items, float(plan["budget"]), "root 21 Dec Maths canary_pro: Pro q0-q3 of every canary fact", SUBJ[subj]["subject"], SUBJ[subj]["bucket"], "canary-pro")
            for ch in B["canary"]:
                open(f"{OUT}/sample_{ch}.md", "w").write(sheet(db, ch))
            json.dump(dict(rr, since=plan["since"], at=now()), open(ev, "w"), ensure_ascii=False, indent=1, default=str)
            print("MATCHFAC2-REPAIR", name, json.dumps({k: v for k, v in rr.items() if k not in ("results",)}, default=str)[:600], flush=True)
            continue
        if name in ("reanchor", "recheck", "circle_rewrite_repair"):  # root 21 Dec repair steps: one cumulative plan budget with the coverage repair
            from features.match import repair2
            extra = ["reanchor", "recheck", "circle-rewrite"]
            left = round(float(plan["budget"]) - booked(db, SUBJ[subj]["bucket"], chapters(db, subj) + extra, plan["since"]), 4)
            left = min(left, float((plan.get("step_budget") or {}).get(name, left)))
            if left <= 0.01:
                print("MATCHFAC2-REPAIR-STOP", name, "plan budget used", flush=True)
                json.dump({"since": plan["since"], "at": now(), "skipped": "plan budget used"}, open(ev, "w"))
                continue
            if name == "reanchor":
                rr = repair2.reanchor(subj, (plan.get("order") or {}).get("repair") or B["repair"], left, plan["since"])
            elif name == "recheck":
                items = list(plan.get("recheck_items") or []) + [{"set_id": h["set_id"], "target": h["fact_id"]} for h in repair2.quantity_scan(db)]
                rr = repair2.recheck(items, left, "root 21 Dec Chemistry repair: recheck (quantity-type q2 hits + named items)")
            else:
                rr = circle_rewrite(min(left, float(plan.get("circle_budget", 0.8))))
            json.dump(dict(rr, since=plan["since"], at=now()), open(ev, "w"), ensure_ascii=False, indent=1, default=str)
            print("MATCHFAC2-REPAIR", name, json.dumps({k: v for k, v in rr.items() if k not in ("done", "failed", "results", "rejected")}, default=str)[:600], flush=True)
            continue
        cal = json.load(open(calib_path(subj))) if os.path.exists(calib_path(subj)) else None
        if name == "canary":
            mode = plan.get("mode") or "canary"  # root 21 Dec: Chemistry canary all_pro (option c); Maths calibrates its own
        elif not cal:
            raise SystemExit(f"REFUSED: {subj} batch {name} before the canary calibration - nothing spent")
        else:
            mode = "all_pro" if cal["all_pro"] else "tiered"
        if name == "canary_pro":  # calibration failed: the canary's Flash-only accepts are re-verified by Pro before scaling
            chs, mode = B["canary"], "all_pro"
        else:
            chs = (plan.get("order") or {}).get(name) or B[name]
        t = time.time()
        r = run_chapters(subj, chs, min(float(plan["budget"]), float((plan.get("step_budget") or {}).get(name, plan["budget"]))), name, mode, since=plan["since"], repair=name == "repair")
        db = sync_db()
        if name == "canary" and mode == "canary":
            json.dump(calibration(subj, chs), open(calib_path(subj), "w"), ensure_ascii=False, indent=1)
        for ch in chs:
            open(f"{OUT}/sample_{ch}.md", "w").write(sheet(db, ch))
        rev = [x for ch in chs if os.path.exists(f"{CKPT}/{ch}.json") for x in json.load(open(f"{CKPT}/{ch}.json"))["stats"].get("card_review", [])]
        json.dump({"since": plan["since"], "at": now(), "subject": subj, "batch": name, "mode": mode, "run": r, "report": [chapter_report(db, ch) for ch in chs],
                   "booked_since_plan": booked(db, SUBJ[subj]["bucket"], chapters(db, subj), plan["since"]), "card_review": rev,
                   "calibration": json.load(open(calib_path(subj))) if os.path.exists(calib_path(subj)) else None},
                  open(ev, "w"), ensure_ascii=False, indent=1, default=str)
        open(f"{OUT}/w4_{subj}_{name}_evidence.md", "w").write(evidence_md(subj, name))  # the orchestrator's evidence file, written at the batch end
        print("MATCHFAC2-BATCH-END", subj, name, round(time.time() - t), "s", flush=True)


def evidence_md(subj: str, name: str) -> str:
    """The orchestrator's evidence batch (JRN-9301): eligible vs skipped with reasons, $/eligible card, escalation, agreement, per chapter."""
    ev = json.load(open(f"{OUT}/w4_{subj}_batch_{name}.json"))
    rep, cal = ev["report"], ev.get("calibration") or {}
    el = sum(r["eligible"] for r in rep)
    sp = sum(r["spent"] for r in rep)
    fc = sum(r["facts_checked"] for r in rep)
    esc = sum(round(r["escalation_pct"] * r["facts_checked"] / 100) for r in rep)
    reasons = collections.Counter()
    for r in rep:
        reasons.update(r.get("skip_reasons") or {})
    L = [f"# W4 evidence · {SUBJ[subj]['subject']} · batch {name} · mode {ev['mode']}", "",
         f"- live cards {sum(r['live_cards'] for r in rep)} · eligible {el} · skipped {sum(r['skipped'] or 0 for r in rep)} ({dict(reasons)})",
         f"- spend ${sp:.4f} · **${sp / max(1, el):.5f} per eligible card** (Must ≤ ${TARGET_MUST}, Plan ≤ ${TARGET_PLAN}) · ${sp / max(1, sum(r['sets'] for r in rep)):.4f} per set",
         f"- facts verified {fc} · escalated to Pro {esc} ({100 * esc / max(1, fc):.1f}%) · booked since plan ${ev['booked_since_plan']:.4f}",
         (f"- calibration: Pro re-checked {cal.get('sampled')} Flash accepts, agreed on {cal.get('agree')} = **{100 * cal.get('agreement', 0):.1f}%** "
          f"(threshold {100 * CALIB_MIN:.0f}%) -> {'ALL facts to Pro' if cal.get('all_pro') else 'tiered verifier stays'}") if cal else "- calibration: n/a",
         f"- card_review (q0 no): {len(ev.get('card_review') or [])}", "",
         "| chapter | live | eligible | struct $0 sets | writer cards | sets (card / Q↔A) | cov. eligible | cov. all | bands | ceiling | L20 / L50 full | traps | $ | $/eligible | esc. % | calib agree |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rep:
        L.append(f"| {r['chapter']} | {r['live_cards']} | {r['eligible']} | {r['struct_sets']} | {r['writer_cards']} | {r['card_sets']} / {r['qa']} | {100 * r['coverage_eligible']:.0f}% | "
                 f"{100 * r['coverage_all']:.0f}% | {r['bands']} | {r['content_ceiling']} | {'yes' if r['deal_L20_full_cap3'] else 'NO'} / {'yes' if r['deal_L50_full_cap4'] else 'NO'} | "
                 f"{r['traps']} | {r['spent']:.4f} | {r['usd_per_eligible']:.5f} | {r['escalation_pct']} | {r['calib_agree']}/{r['calib_sampled']} |")
    if cal.get("disagreements"):
        L += ["", "## Flash accepts Pro rejected (calibration)", ""] + [f"- `{d['set']}` {d['fact']} - Pro {d['pro']}: {d['why']}" for d in cal["disagreements"]]
    return "\n".join(L)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    a = sys.argv[1:]
    subj = a[1]
    db0 = sync_db()
    chs = batches(db0, subj).get(a[2], a[2].split(",")) if len(a) > 2 else []
    bud = float(a[a.index("--budget") + 1]) if "--budget" in a else 0.0
    if a[0] == "screen":
        res = {}
        for ch in chs:
            live = v1.live_cards(db0, ch)
            el, sk = screen([c for c in live if c["id"] not in v1.used_cards(db0, ch)], SUBJ[subj]["subject"])
            res[ch] = {"live": len(live), "eligible": len(el), "struct_drafts": sum(1 for c in el if struct_draft(c, SUBJ[subj]["subject"])),
                       "skipped": dict(collections.Counter(s["reason"] for s in sk))}
        print(json.dumps(res, indent=1))
    elif a[0] == "report":
        print(json.dumps([chapter_report(db0, ch) for ch in chs], ensure_ascii=False, indent=1))
    elif a[0] == "sheet":
        for ch in chs:
            open(f"{OUT}/sample_{ch}.md", "w").write(sheet(db0, ch))
    elif a[0] == "rebuild":  # JRN-9307: $0 declared - every call must come from the cache, and the stored sets must not change
        for ch in chs:
            ck = json.load(open(f"{CKPT}/{ch}.json"))
            r = build(db0, subj, ch, 0.0, ck["mode"])
            same = json.dumps(sorted(r["sets"], key=lambda x: x["set_id"]), sort_keys=True, default=str) == json.dumps(sorted(ck["sets"], key=lambda x: x["set_id"]), sort_keys=True, default=str)
            stored = {x["set_id"] for x in db0[SETS].find({"chapter_id": ch, "status": "published", "owner": "mf"}, {"set_id": 1})}
            print(json.dumps({"chapter": ch, "spent": r["stats"]["spent"], "ai_calls": r["stats"]["ai_calls"], "cached_ai": r["stats"]["cached_ai"],
                              "sets_identical_to_checkpoint": same, "stored_unchanged": stored >= {x["set_id"] for x in r["sets"]}}))
    elif a[0] == "run":
        mode = a[a.index("--mode") + 1] if "--mode" in a else "canary"
        print(json.dumps(run_chapters(subj, chs, bud, "run", mode, dry="--dry" in a), ensure_ascii=False, default=str)[:3000])
