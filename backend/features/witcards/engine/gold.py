"""Phase 61 Pocket C + E: Laws of Motion regenerated as the gold chapter (Gemini 3 Flash drafts, Claude Haiku 5.5 checks).
plan (one call) -> per-section batches (<= 10 cards, that section's NCERT text) -> checker flags + field rewrites -> script rules
(schema v3, depth, 12-word copy, LaTeX compiles, figure rules) -> one re-draft of failing cards, else dropped -> Figure Kit render
(unique keys app-wide; a failing figure becomes a unique code-drawn concept figure) -> vision QA on a rendered sample, each card
judged alone -> ids (10 originals kept, retired pilot ids aliased) -> import, then hide the retired cards (never deleted).
Nothing is imported unless the whole run finished inside the p61 bucket.
    cd /app/backend && python -m features.witcards.engine.gold [--dry]"""
import argparse
import json
import random
import re

from . import figures as F
from . import kit
from .core import FIG_PREFIX, CapReached, Run, db, put_blob
from . import verify as V
from .text2 import DEPTH, KIT_DOC, _json, apply_flags, check, copied_run, draft, ncert_sections, ncert_tags, problems

CH = "jee-phy-11-laws-of-motion"
P = "wc-phy11-lom-"
ALLOC = {"s01": 6, "s02": 6, "s03": 12, "s04": 16, "s05": 12, "s06": 10, "s07": 10, "s08": 20, "s09": 14, "s10": 14}  # = 120
SEC = {f"s{i:02d}": f"4.{i + 1}" for i in range(1, 11)}  # subtopic sNN <-> NCERT section 4.(N+1)
OUT = "/app/memory/product/phase61/gold.json"
SRC = "NCERT Physics XI Part I, Chapter 4 Laws of Motion"
# Phase 62: the rollout (rollout.py) sets these per chapter; the defaults are the gold chapter's
BOOK = "NCERT Physics XI"
EXAMS = ["JEE", "NEET"]
PRE = "p61-gold"
PLAN_HINT = ("Ideas a JEE student needs that sit in a section (pseudo force in an accelerating frame, constraint relations, spring "
             "force, variable mass, wedge / lift / pulley set-ups, banking, vertical circle) belong to their section.")
ID_PREFIX = None
NAMES_EXTRA: dict = {}  # Phase 62 top-up: extra plan keys (e.g. "t21" = 2.1 Introduction) -> their names
SUBTOPIC_OF: dict = {}  # a top-up key -> the real subtopic its cards join
APPEND = False  # Phase 62 top-up: add cards to a live chapter (new ids after the highest, nothing retired, duplicates vs live dropped)
TEMPLATE_FIRST = False  # root (template-first): the plan assigns each idea a Kit template / photo / concept; no re-spec rounds
FIGPLAN: dict = {}  # idea -> "family" | "photo:<thing>" | "concept"
FIGSPEC: dict = {}  # idea -> the capability-judged spec (figure-first: the card's example is written on its numbers)
NO_FIX = False  # Phase 62 rollout: True  # None = the gold chapter's original-id / alias scheme; else new chapters get f"{ID_PREFIX}-v3-NNN"


TF_DESC = {"field": "electric field lines of charges, or B of a straight wire / solenoid / a sample in B", "circuit": "a circuit: series loop, "
           "parallel branches, Wheatstone, potentiometer, meter bridge, with cells, R, L, C, meters", "graph": "any relation y(x) plotted with "
           "the card's own equation and numbers (also bars)", "vectors": "vectors drawn to scale at the card's angles", "optics": "ray diagram for a "
           "lens / mirror / prism, image found by code", "wave": "sine / standing / superposition / wavefront", "modern": "photoelectric KE-ν "
           "and I-V graphs, radioactive decay curve / chain", "circle": "circular motion (Bohr orbit, radius, v)", "mechanics": "free-body diagram",
           "pendulum": "simple pendulum with forces and period"}


def TF_PLAN(k: str = "s01") -> str:
    """Template-first plan (root): every idea is assigned its picture at plan time - a Kit template whose parameters the card's own
    example will fill, a real photo (named thing), or concept (no picture exists)."""
    fams = tuple(dict.fromkeys(tuple(FIG_FAMILIES) + ("graph", "vectors")))
    guide = []
    for f in fams:  # the template NAME and what it draws - never its spec (the drafter fills the spec from the card's example)
        ln = next((x for x in KIT_DOC.split("\n") if f'"family":"{f}"' in x), "")
        what = re.split(r"\}\s*:?\s*", ln.split(f'"family":"{f}"', 1)[-1], maxsplit=1)[-1] if ln else ""
        what = what.strip(" :|")
        plain = what[:110] if what and not re.search(r'[{}"\[\]]', what) else f
        guide.append(f"{f}: {TF_DESC.get(f) or plain}")
    return (f"For EACH idea also choose its figure: the NAME of one Kit template ONLY when that template draws THIS idea's own set-up "
            "(the template must show the idea itself, not a neighbouring one: an N-turn coil is not a magnet-and-coil picture, flux through "
            "an area is not plain vectors), else \"photo:<the real object or apparatus, 2-4 words>\" when a photograph shows the idea, "
            f"else \"concept\" (at most {int((TEXT_CAP or 0.1) * 100)} % of ideas). Templates:\n" + "\n".join(guide) + "\n"
            f'Reply as minified JSON {{"{k}":[{{"idea":"idea in <= 16 words","fig":"<template name>|photo:<thing>|concept"}}, ...], ...}}.')


def _ideas(lst) -> list[str]:
    out = []
    for x in lst or []:
        if isinstance(x, dict) and x.get("idea"):
            out.append(str(x["idea"]))
            f = x.get("fig") or "concept"
            if isinstance(f, dict):  # a planner that wrote a whole spec: its family is the assignment
                f = f.get("family") or "concept"
            m = re.search(r'"?family"?\s*:\s*"?(\w+)', str(f))
            f = m.group(1) if m else str(f).strip()
            FIGPLAN[str(x["idea"])] = f if f in kit.FAMILIES or f.startswith("photo:") else "concept"
        elif isinstance(x, str):
            out.append(x)
    return out


PLAN_GATE_CH = None
PLAN_DROPPED: list = []
PLAN_TYPES: dict = {}  # brief -> NCERT fact type (figure ladder b)
DEPTH_DG: dict = {}  # the chapter's verified kit diagrams + labels (figure ladder a)
FULL_LADDER = False  # owner (iteration 104): JEE fill cards plan on the FULL ladder (kit template > web >= 8 > card face), not the depth one
PRESET: dict = {}  # idea -> highlight spec, set at plan time ($0, no pre-flight)
PLAN_FACTS: dict = {}  # iteration 98: {subtopic key: [uncovered-fact briefs]} for coverage-driven depth


def plan(run, secs: dict, names: dict) -> dict:
    run.tag = f"{PRE}-plan"
    heads = "\n".join(f"{k} = NCERT {SEC[k]} {names[k]}: {n} cards" for k, n in ALLOC.items())
    if PLAN_FACTS:  # root (iteration 98): coverage-driven depth - one card per uncovered-fact brief, nothing else
        heads += ("\n\nWrite exactly ONE card per brief below, in this order; each card teaches exactly the NCERT fact(s) of its brief "
                  "(never other ideas):\n" + "\n".join(f"{k}: " + " || ".join(f"{i + 1}) {b}" for i, b in enumerate(v))
                                                       for k, v in PLAN_FACTS.items() if k in ALLOC))
    body = "\n\n".join(f"[{SEC[k]}] {secs.get(SEC[k], '')[:6000]}" for k in ALLOC)
    prompt = (f"Plan the Wit Cards for {SRC} for {'NEET' if CH.startswith('neet-bio') else 'JEE Main / Advanced and NEET'} students. Exactly this many cards per subtopic:\n{heads}\n\n"
              "Each card is ONE distinct idea a top teacher would teach (law, derivation step, standard case, problem method, common "
              "exam situation, limiting case); together they cover every idea of the section in the NCERT text; no two cards overlap; "
              f"never padding. {PLAN_HINT}\n\n"
              f"NCERT text:\n{body}\n\n"
              + ((__import__("features.witcards.engine.figladder", fromlist=["x"]).prompt(DEPTH_DG)
                  + '\nReply as minified JSON {"s01":[{"idea":"idea in <= 16 words","fig":"<diagram>:<label>|photo:<thing>|cardface"}, ...], ...}.')
                 if PLAN_FACTS and not FULL_LADDER else TF_PLAN() if TEMPLATE_FIRST else 'Reply as minified JSON {"s01":["idea in <= 16 words", ...], ...}.'))
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "You plan revision cards from the NCERT textbook. Reply with JSON only.",
                     prompt, est=0.03, params={"max_tokens": 24000}))  # batch 3: 80 ideas overran 8000 tokens -> truncated JSON, empty plan
    out = {k: _ideas((r or {}).get(k))[: ALLOC[k]] for k in ALLOC}
    if PLAN_FACTS and FULL_LADDER:  # owner (iteration 104): keep the planner's template / photo / concept; capflight + web judge them
        from . import figladder
        PRESET.clear()
        figladder.tally(out, FIGPLAN)
    elif PLAN_FACTS:  # root (iteration 98): the depth figure ladder - highlight (a, $0) > photo for photo-type facts (b) > card face (c)
        from . import figladder
        PRESET.clear()
        PRESET.update(figladder.apply(out, PLAN_FACTS, PLAN_TYPES, DEPTH_DG, FIGPLAN, r or {}))
        print("FIGMIX", json.dumps(figladder.LAST_MIX), flush=True)
    miss = [k for k in ALLOC if not out[k]]
    if miss and len(miss) < len(ALLOC) or (miss and len(ALLOC) > 1):  # a truncated / partial reply: plan the missing subtopics alone
        for k in miss:
            sub = (f"Plan the Wit Cards for {SRC} for {'NEET' if CH.startswith('neet-bio') else 'JEE Main / Advanced and NEET'} students. Exactly {ALLOC[k]} cards for "
                   f"NCERT {SEC[k]} {names[k]}. Each card is ONE distinct idea; together they cover every idea of the section; no "
                   f"overlap; never padding. {PLAN_HINT}\n\nNCERT text:\n[{SEC[k]}] {secs.get(SEC[k], '')[:6000]}\n\n"
                   + (TF_PLAN(k) if TEMPLATE_FIRST else f'Reply as minified JSON {{"{k}":["idea in <= 16 words", ...]}}.'))
            rr = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "You plan revision cards from the NCERT textbook. Reply with JSON only.",
                              sub, est=0.01, params={"max_tokens": 12000}))
            out[k] = _ideas((rr or {}).get(k))[: ALLOC[k]]
    if PLAN_GATE_CH:  # root (iteration 96): depth ideas that restate a live card are dropped BEFORE any drafting money is spent
        from .unique_gate import plan_gate
        for k in out:
            ideas = [x if isinstance(x, dict) else {"title": str(x)} for x in out[k]]
            ideas = [dict(i, title=i.get("title") or i.get("idea") or str(i), gist=i.get("gist") or "") for i in ideas]
            keep, drop = plan_gate(PLAN_GATE_CH, ideas)
            kept = {id(i) for i in keep}
            out[k] = [x for x, i in zip(out[k], ideas) if id(i) in kept]
            PLAN_DROPPED.extend(drop)
    if not any(out.values()):
        raise RuntimeError("planner returned no ideas - stopped before drafting (no spend wasted on an empty plan)")
    return out


def _plain(t: str) -> str:
    """Card text for a diagram box: $...$ / LaTeX become glyphs, no markup."""
    t = re.sub(r"\$([^$]*)\$", r"\1", t or "")
    return "".join(x for x, _ in kit.tidy(t)).replace("\\", "")


def _short(t: str, n: int = 40) -> str:
    """A phrase cut at a word boundary (never mid-word, never '…')."""
    t = re.sub(r"\s+", " ", _plain(t)).strip().rstrip(".;,")
    if len(t) <= n and "…" not in t:
        return t
    return t[: t.rfind(" ", 0, n)].rstrip(" ,;:-")


FUNC = set("""the a an of to in for with and or nor but yet so on at by from that which who whom whose is are was were be been being
as its their his her our your my this these those when if than about above across after against along among around before behind
below between beyond during into onto over through under upon within without via per because while whereas although though unless
until has have had do does did can could will would shall should may might must each every both either neither such some any no
all more most less very not also only how why what where whether""".split())
ADJ_NOOBJ = set("""dominant recessive high low higher lower greater smaller larger different same main major important key total other
several many few new certain various specific relative equal similar typical common possible necessary responsible known called
termed named represent represents produce produces form forms contain contains include includes give gives make makes become
becomes using use uses show shows require requires describe describes determine determines quantifies quantify measure measures
maintain maintains result results depend depends involve involves cause causes allow allows provide provides""".split())
PREP_OPEN = set("in for with at on by during under from to of as within across among between after before through via".split())
VERBISH = set("""is are was were be has have had can will may must gives makes produces occurs depends means equals becomes shows
causes leads increases decreases remains regulates stimulates inhibits reduces helps keeps takes binds carries contains forms
needs uses lies lie stays stay""".split())  # unambiguous verbs only ('control', 'flow' are nouns as often as verbs)
SUBJ = set("the a an this these those its their it they he she we one each".split())


AUXV = set("is are was were be been am has have had do does did can could will would shall should may might must isn't aren't "
             "doesn't don't can't won't".split())
VBASE = set("""absorb accelerate act add affect allow alter apply attract balance bind block break bring build carry cause change
combine compare connect contain control convert correspond cost count cross cut decay decide decrease define depend describe
destroy determine develop differ diffuse divide double drive drop emit enter equal escape exceed exist expand explain express
fall feel fill filter find fit fix flow follow form get give go grow halve happen help hold identify impose include increase
indicate inhibit join keep lead leave lie limit link lose lower make match mean measure meet move multiply need occur offer
open oppose oscillate overlap own pass pay point possess prevent produce protect provide pull pump push raise reach react
reduce reflect refract regulate release remain remove repeat replace represent repel require resist rest result return reverse
rise rotate run satisfy scale secrete see separate set shift show shrink slow solve split spread stay stimulate stop store
stretch subtract supply support surround swap take tell tend touch transfer transform transport travel treat turn undergo
use vary yield work contract relax beat fire bond dissolve evaporate condense boil freeze melt heat cool lift drag slide
roll sink float charge discharge ionise ionize oxidise oxidize donate accept gain shorten lengthen die shine spin vibrate glow
induce generate resonate interfere diffract polarise polarize emerge appear vanish rejoin collide exert""".split())
VIRR = set("made gave given took taken became become rose risen fell fallen held kept left lost found led meant ran saw seen shown "
           "grew grown drove brought built broke split spread set cut put went gone came come got stood began begun".split())


def finite_verb(t: str) -> bool:
    """Iteration 95: does the step contain a finite verb? An auxiliary / modal, an inflected form of a known verb (-s, -es, -ed, -ies,
    irregular past), or a base form right after a pronoun, modal or plural subject. 'To find…' (an infinitive) is not finite."""
    w = [x.lower() for x in re.findall(r"[A-Za-z']+", t)]
    if w and w[0] in VBASE and len(w) >= 2 and not t.strip()[0].isupper() is False:
        return True  # an imperative step ('Divide by √(A² + B²)') is a whole instruction
    for i, x in enumerate(w):
        if (x in AUXV and not (x == "be" and i and w[i - 1] == "to")) or (x in VIRR and (w[i - 1] if i else "") not in ("a", "an", "the", "this", "each", "any", "its", "their", "of")):
            return True  # 'a given volume' is an adjective
        stem = next((x[:-k] for k in (3, 2, 1) if len(x) > k + 2 and x[:-k] in VBASE and x[-k:] in ("ies", "es", "s", "ed", "d")), None)
        if stem is None and x.endswith("ied") and x[:-3] + "y" in VBASE:
            stem = x[:-3] + "y"
        if stem is None and x.endswith("ies") and x[:-3] + "y" in VBASE:
            stem = x[:-3] + "y"
        prev = w[i - 1] if i else ""
        if stem and prev not in ("to", "a", "an", "the", "this", "that", "each", "every", "its", "their", "of", "for", "with", "by"):
            return True  # 'a fixed volume' / 'the reflected ray' are adjectives, not verbs
        if x in VBASE and prev not in ("to", "the", "a", "an", "of", "for", "in", "on", "at", "by", "with", "its", "their") and (
                prev in ("they", "we", "you", "i", "it", "both", "all") or (prev.endswith("s") and prev not in AUXV and len(prev) > 3)):
            return True
    return False


def fragment(t: str) -> bool:
    """Root (iteration 95): a step is a whole clause - it has a finite verb, or '=' / '→'; it never ends on ':', and a clause-fragment
    opener ('For a…', 'To find…', 'independent of…') with no main verb fails."""
    t = t.strip()
    if not t or t.endswith(":") or _dangling(t):
        return True
    opener = re.match(r"(for|to|in|at|with|by|on|from|under|during|independent|outcomes|fails|when|if|as)\b", t, re.I)
    if finite_verb(t):
        return False
    if opener and "," not in t:
        return True  # 'For the hyperbola y²/a² − x²/b² = 1' introduces a clause that never comes
    return not re.search(r"[=→⇒∝<>≤≥≈≠]", t)  # a relation is a whole statement


def _dangling(t: str) -> bool:
    """A box step that is not a complete clause (root, iteration 94): it ends on a possessive ('a function's'), an article /
    preposition / conjunction / auxiliary / determiner, on an adjective or transitive verb with no object ('represent dominant'),
    or it is a bare prepositional phrase with no verb ('For three events', 'In the human respiratory control system').
    $0 stop-lists + a last-token heuristic; formulas and symbol endings are whole."""
    t = t.strip().rstrip(".;,")
    toks = t.split()
    mathy = bool(re.search(r"[=+\-−×/<>≤≥]", t)) or bool(re.search(r"\d\s+to\s+[a-z]$", t))  # 'from 0 to a' - a is a limit
    if len(toks) >= 2 and re.fullmatch(r"[A-Za-z]+", toks[-1]) and toks[-1].lower() in FUNC and not (len(toks[-1]) == 1 and mathy):
        return True  # ends on a function word even inside a formula sentence ('logb a = x is the exponent to')
    if "=" in t or "→" in t or re.search(r"[\]\)⁰¹²³⁴⁵⁶⁷⁸⁹⁻]\s*$", t):
        return False  # a formula ('[L] = [M L² T⁻² A⁻²]') is whole, not a cut clause
    if not toks:
        return False
    if re.match(r"(even though|even if|although|though|whereas|while|because|since|unless|whether|if|when|which|that|followed|following|"
                r"leading|resulting|thereby|whose|whom)\b", t, re.I) and len(toks) >= 3 and "," not in t:
        return True  # a subordinate clause standing alone ('Even though oxygen is vital for survival')
    if re.search(r"[A-Za-z]{2,}['’]s?$", toks[-1]) and len(toks) >= 2:  # "function's" (A' / 'Not A' is a prime or a quote)
        return True  # possessive with nothing after it
    last = re.sub(r"[^\w′'’-]+$", "", toks[-1])
    if not re.fullmatch(r"[A-Za-z]+", last or "x"):
        return False  # it ends on a symbol, number or Greek letter ('Rule of -1', 'α, β, and γ'), not a function word
    words = [w.lower() for w in re.findall(r"[A-Za-z]+", t)]
    if words and words[-1] in FUNC and len(words) >= 2 and not (len(words[-1]) == 1 and mathy):  # 't = a' is a variable
        return True
    if len(words) >= 3 and words[-2] == "only" and words[-3] in ("was", "is", "are", "were", "be"):
        return True  # 'Newlands' Law of Octaves was only valid' - stops before 'up to calcium'
    if len(words) >= 3 and words[-1] in ADJ_NOOBJ and not toks[-1][:1].isupper() and words[-2] not in {"the", "a", "an", "this", "its", "their"} and words[-2] not in {"is", "are", "was", "were", "be", "becomes", "become", "remains",
                                                                          "remain", "stays", "stay", "not", "equally"}:
        return True  # 'represent dominant' (no object); 'rates are equal' is a complete predicate
    if (len(words) >= 3 and words[0] in PREP_OPEN and ":" not in t and "," not in t
            and not any(w in VERBISH or (w.endswith("ed") and len(w) > 4) for w in words[1:])
            and not any(w in SUBJ for w in words[2:])):
        return True  # a bare prepositional phrase: no verb and no second subject after the opening phrase
    return False


def _balanced(t: str) -> bool:
    """Root (iteration 93): a box never shows '(1' cut at a comma - brackets must pair."""
    depth = {"(": 0, "[": 0, "{": 0}
    for ch_ in t:
        if ch_ in "([{":
            depth[ch_] += 1
        elif ch_ in ")]}":
            k = {")": "(", "]": "[", "}": "{"}[ch_]
            depth[k] -= 1
            if depth[k] < 0:
                return False
    if any(depth.values()):
        return False
    bare = re.sub(r"(?<=[A-Za-z])['’](?=[A-Za-z])|(?<=s)['’](?=\s|$)", "", t)  # "blood's", "cells'" are possessives, not quotes
    ok = lambda x: x.count("'") % 2 == 0 and x.count("’") % 2 == 0 and x.count('"') % 2 == 0 and x.count("“") == x.count("”")  # noqa: E731
    return ok(bare) or ok(re.sub(r"(?<=\b[A-Za-z])['’]+", "", bare))  # or the odd one is a prime: A', f'(x)


def _fit(t: str, n: int = 40) -> str:
    """Self-audit (iteration 89): a concept-figure step is a COMPLETE clause that fits, never a sentence cut mid-thought;
    the first clause (split at , ; : — so because when which) of 3..n characters, else '' (the step is left out)."""
    t = re.sub(r"\s+", " ", _plain(t)).strip().rstrip(".;,")
    if len(t) <= n and "…" not in t and _balanced(t):
        return t
    for part in re.split(r"\s*[,;:—]\s*|\s+(?=(?:so|because|when|which|while|but|since)\s)", t):
        part = part.strip().rstrip(".;,")
        if 3 <= len(part) <= n and "…" not in part and len(part.split()) >= 3 and _balanced(part) and not _dangling(part) and not re.match(
                r"(if|when|because|so|which|while|since|but|and|or|despite|however|although|though|thus|hence|therefore|this|these|that|it|"
                r"is|are|was|were|has|have|had|can|will|would|may|must|represents|means|gives|shows|becomes|remains|states|depends|occurs|refers)\b", part, re.I):
            return part  # a main clause, never a dangling "If the masses are moved"
    return ""


SUP = dict(zip("0123456789+-=()abcdefghijklmnoprstuvwxyzABDEGHIJKLMNOPRTUVWβγδθφχ", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁⱽᵂᵝᵞᵟᶿᵠᵡ"))
SUB = dict(zip("0123456789+-=()aehijklmnoprstuvxβγρφχ", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵦᵧᵨᵩᵪ"))


def scripts(t: str) -> str:
    """Iteration 93: plain-text powers / indices in a box become Unicode ('e^x' → 'eˣ', 'θ_β' → 'θᵦ', 'e⁻^(kt)' → 'e⁻ᵏᵗ');
    left untouched when a character has no Unicode script form (the gate then rejects the box rather than show a caret)."""
    def conv(m, table):
        body = m.group(1) or m.group(2)
        return "".join(table[ch] for ch in body) if all(ch in table for ch in body) else m.group(0)
    t = re.sub(r"\^\(([^()]{1,8})\)|\^([A-Za-z0-9βγδθφχ+-])", lambda m: conv(m, SUP), t)
    return re.sub(r"_\{([^{}]{1,6})\}|_([A-Za-z0-9βγρφχ])", lambda m: conv(m, SUB), t)


def _weak99(t: str) -> bool:
    from .textgate99 import _weak  # root (iteration 99): no editor's aside / anaphoric fragment in a figure box
    return _weak(t)


def concept_figure(c: dict) -> dict:
    """The structured fallback (fix pocket rule 4): key quantities / steps of the card, never a copy of its core and never '…':
    the idea, its equation, the condition it needs, and the check. Allowed for genuinely non-visual ideas only (<= 5 % of a chapter)."""
    ttl = re.sub(r"\s+\(([^()]*)\)", lambda m: "" if re.fullmatch(r"[A-Z]{2,6}s?", m.group(1)) or re.search(r"[a-z]{3,}", m.group(1)) else m.group(0),
                 c.get("title") or "")  # iteration 99: only an aside '(ICSI)' / '(in NCERT)' goes; 'k(AB) = (kA)B', 'P(E|F)' are notation and stay
    ttl = scripts(re.sub(r"\s+", " ", _plain(ttl)).strip().rstrip(".;,"))
    head = next((h.strip() for h in [ttl] + re.split(r":| - | – |\(", ttl) if 3 <= len(h.strip()) <= 60 and _balanced(h.strip())), "")
    steps = [head or _fit(ttl, 60)]  # root (iteration 93): the whole title or a whole clause of it, never cut mid-phrase  # "The Simple Pendulum: Definition and Period" -> "The Simple Pendulum"
    if c.get("formula"):
        from .texfix import tex_to_unicode
        f = re.sub(r"\s+", " ", tex_to_unicode("$" + c["formula"] + "$")).strip()  # Unicode, never raw LaTeX (root, iteration 88)
        steps.append(f if len(f) <= 60 and not re.search(r"[₊₋][ₐₑₒₓₔₕₖₗₘₙₚₛₜ]|[\\^_{}]|\bint(?=d[a-zθ](?![a-z])|[a-z]\()|dxint", f) else "")  # iteration 93: 'x₁₊ₓ₂' is a garbled sub-script, never shown  # a formula is shown whole or not at all (never cut mid-expression)
    lim = re.split(r"(?<=[.!?])\s+", _plain(c.get("core") or "").strip())[-1]  # the core's limit / condition sentence, shortened
    if not re.match(r"^(this|these|it|its|such|that|those|they)\b", lim.strip(), re.I):  # iteration 99: an anaphoric sentence is skipped, never cut to 'law explains ...'
        steps.append(_fit(re.sub(r"^(the rule|the law)\s+", "", lim, flags=re.I), 60))
    # root (iteration 93): no "Check: …" editor line in a figure; boxes hold whole, bracket-balanced phrases only
    steps = [x for i, x in enumerate(dict.fromkeys(steps)) if x and 3 <= len(x) <= 60 and not _dangling(x) and "…" not in x and "..." not in x and _balanced(x)
             and not x.lower().startswith("check") and not (i and _weak99(x))][:5]
    g = _fit(c.get("gist") or "", 60)
    if len(steps) < 2 and g and g not in steps and not _dangling(g) and _balanced(g):
        steps.append(g)
    if len(steps) < 2:  # iteration 93: else a whole clause of any core sentence (never a cut one)
        for sent in re.split(r"(?<=[.!?])\s+", _plain(c.get("core") or "").strip()):
            x = _fit(sent, 60)
            if x and x not in steps and 3 <= len(x) <= 60 and not _dangling(x) and _balanced(x) and "…" not in x:
                steps.append(x)
                break
    return {"family": "flow", "steps": steps}  # fewer than 2 whole steps fails the min-elements gate (never padded with an empty box)


RESPEC_EXTRA: dict = {}  # Phase 62: the rollout sets a lower Gemini thinking level for re-specs
RESPEC_SYS = "You write Figure Kit specs for physics revision cards. Reply with minified JSON only."


PLUS = """Two more families drawn fully by code (use them when they fit; the code gets every direction right):
- {"family":"pair","kind":"contact"|"push"|"gravity"|"magnet"|"tension","a":"Block A","b":"Block B","label_a":"F_AB","label_b":"F_BA","note":"short"}
  Newton's third-law pair: label_a is the force ON a BY b, label_b the force ON b BY a.
- {"family":"atwood","m1":"m₁","m2":"m₂","heavier":"m1"|"m2","tension":"T","show_a":true}: an Atwood machine (one pulley, a mass each side)."""


TEMPLATES = """More families drawn fully by code (prefer them when they fit; the code gets every direction and label place right):
- {"family":"walk","forward":"right","label_foot":"f","label_ground":"F_on ground"}: walking / friction on a foot (friction on the foot forward, the foot's push on the ground backward).
- {"family":"conical","angle":30,"tension":"T","weight":"mg","show_a":true}: a conical pendulum (string at θ to the vertical, bob on a horizontal circle).
- {"family":"spring","state":"stretched"|"compressed","mass":"m","label":"F = −kx"}: a block on a spring; the force points back to the natural length.
- {"family":"fluid","kind":"buoyancy"|"drag","buoyant":"F_B","drag":"F_v","weight":"mg"}: a body in a fluid (buoyant force up / drag opposite v).
- {"family":"lami","forces":[{"label":"F₁","angle":30},{"label":"F₂","angle":150},{"label":"F₃","angle":270}]}: three concurrent forces with the angles between them.
- normal reaction: mechanics with a block on a floor or incline, "normal" and "down" forces only.
A text-box flow is allowed ONLY for an idea that cannot be drawn: 2-5 steps, each a key quantity or step <= 40 chars, never a sentence from the card."""


TF_RULE = ("TEMPLATE-FIRST: each idea names its figure. A template idea's \"figure\" is that family's spec, EVERY numeric parameter given and taken from the "
           "card's own example (given values; the code computes the result and draws it; never leave a template default), plus "
           "\"caption\": one line (<= 60 chars) naming this card's exact case (e.g. 'Pure resistor: v and i in phase'). An AC source in a "
           "circuit is element type \"ac\". photo / concept ideas: \"figure\": null.")


def _tf_line(idea: str) -> str:
    f = FIGPLAN.get(idea, "concept")
    if idea in FIGSPEC:
        return ("  [figure: use EXACTLY this spec and write the worked example on its numbers: "
                + json.dumps(FIGSPEC[idea], ensure_ascii=False) + "]")
    return f"  [figure: the {f} template]" if f in kit.FAMILIES else "  [figure: null]"


def align_examples(run, cards: list, log: dict):
    """Root (first-pass gap, chemistry batch 1): drafters ignored the judged spec's numbers, so the per-card judge failed the
    figure ("card example uses −890, diagram −150"). Every template card whose figure numbers are missing from its text gets its
    worked example (and gist / trap when they carry numbers) rewritten ON the figure's values - one cheap batched text call per 8
    cards, guarded by the rewrite gate; verify then re-solves the new example. A card that still disagrees keeps its old text."""
    from . import figgate as FG
    from .text2 import bad_rewrite
    todo = [c for c in cards if isinstance(c.get("figure"), dict) and c["figure"].get("family") in kit.FAMILIES
            and c["figure"].get("family") not in ("flow", "cycle", "tree", "timeline") and FG.number_problems(c, c["figure"])]
    fixed = 0
    for k in range(0, len(todo), 8):
        part = todo[k:k + 8]
        brief = "\n\n".join(f"#{n}\ntitle: {c.get('title')}\ngist: {c.get('gist')}\nexample: {c.get('example')}\ntrap: {c.get('trap')}\n"
                             f"figure spec (the drawn values): {json.dumps(c['figure'], ensure_ascii=False)}" for n, c in enumerate(part))
        r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                         "Each revision card below has a figure drawn from the given spec. Rewrite the card's worked EXAMPLE so that it "
                         "uses exactly the figure's values (same numbers, same species / objects, same answer the figure shows), with "
                         "correct arithmetic, keeping its teaching point and length. Change gist or trap only if they quote numbers that "
                         "contradict the figure. Keep Unicode sub/superscripts, × 10⁻ⁿ exponents and the card's style.\n\n" + brief +
                         '\n\nReply {"cards": [{"n": 0, "example": "...", "gist": "... (only if changed)", "trap": "... (only if changed)"}]}',
                         est=0.004, params={"max_tokens": 8000}))
        for x in (r or {}).get("cards") or []:
            if not (isinstance(x, dict) and isinstance(x.get("n"), int) and 0 <= x["n"] < len(part)):
                continue
            c = part[x["n"]]
            new = dict(c)
            for f in ("example", "gist", "trap"):
                if isinstance(x.get(f), str) and x[f].strip() and not bad_rewrite(c.get(f) or "", x[f]):
                    new[f] = x[f].strip()
            if len(FG.number_problems(new, new["figure"])) < len(FG.number_problems(c, c["figure"])):
                c.update({f: new[f] for f in ("example", "gist", "trap")})
                fixed += 1
    log.setdefault("aligned_examples", {})["fixed"] = fixed
    log["aligned_examples"]["checked"] = len(todo)


def kit_doc_for(fam: str | None) -> str:
    """Lever 3 (shorter re-spec): the Kit header + the old spec's own family only, not the whole Kit documentation."""
    lines = KIT_DOC.split("\n")
    head = "\n".join(lines[:4])
    fam_lines, on = [], False
    for ln in lines[4:]:
        if ln.startswith("- "):
            on = f'"family":"{fam}"' in ln
        if on:
            fam_lines.append(ln)
    return head + ("\n" + "\n".join(fam_lines) if fam_lines else "")


FIG_FAMILIES: tuple = ()  # Phase 62: the chapter's own picture families (rollout), offered to every re-spec
TEXT_FAMILIES = ("flow", "compare", "tree", "venn", "cycle", "timeline", "cardface")
TEXT_CAP = None  # Phase 62 (root): max share of text-structured figures in a chapter (0.05 visual, 0.25 non-visual)


def doc_for(fams) -> str:
    lines = KIT_DOC.split("\n")
    out, on = [], False
    for ln in lines[4:]:
        if ln.startswith("- "):
            on = any(f'"family":"{f}"' in ln for f in fams)
        if on or any(f'"family":"{f}"' in ln for f in fams):  # a family on a continuation line ("  | {...}") is offered too
            out.append(ln)
    return "\n".join(lines[:4] + out)


def respec(run, items: list[tuple[dict, str]], extra: str = "", lean: bool = False) -> list:
    body = "\n".join(f"{i}) {c['title']}: {c.get('gist')}\n   worked example (the figure's numbers come from here): {str(c.get('example') or '')[:420]}\n   old figure: {json.dumps(c.get('figure'), ensure_ascii=False)[:300 if lean else 700]}\n   problem: {why}"
                     for i, (c, why) in enumerate(items))
    doc = (doc_for({(c.get("figure") or {}).get("family") for c, _ in items} | set(FIG_FAMILIES)) if FIG_FAMILIES else
           "\n".join(dict.fromkeys(kit_doc_for((c.get("figure") or {}).get("family")) for c, _ in items))) if lean else KIT_DOC
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", RESPEC_SYS,
                     f"Write a NEW figure spec for each card that fixes its problem and shows the card's own set-up (a real physics picture: bodies, "
                     f"forces, motion, vectors or a graph; never text boxes unless the idea is a procedure). Check every arrow's direction "
                     f"against the physics before you answer (pseudo force opposite to the frame's acceleration; a restoring spring force "
                     f"points toward the natural length; a third-law pair: each force on its own body, toward / away from the other body). "
                     f"Vectors family extra: \"chain\": true draws the vectors head-to-tail (triangle / polygon law).\n{body}\n\n{doc}{extra}\n\n"
                     'Reply {"figures":[spec, ...]} in the same order.', est=0.02, params={"max_tokens": 12000, **RESPEC_EXTRA}))
    return list((r or {}).get("figures") or []) if isinstance(r, dict) else []


# Root's gold review (iteration_86): three wrong cards, corrected by hand and then put through the verify pass like every card
OVERRIDES = {
    "Three Concurrent Forces in Equilibrium": {
        "example": "Rope A pulls a ring East with 30 N and rope B pulls North with 40 N. Their resultant is √(30² + 40²) = 50 N at "
                   "tan⁻¹(40/30) = 53° north of east. For equilibrium rope C must pull with 50 N at 53° south of west. Check: C's "
                   "components are 30 N west and 40 N south, cancelling A and B exactly.",
        "core_last": "Three non-parallel forces can balance only if their lines of action meet at one point and lie in one plane, so "
                     "first check that they are concurrent before you apply the vector sum."},
    "Acceleration of Connected Masses (Atwood Machine)": {
        "trap": "Writing T − m₂g = m₂a for the heavier block: it accelerates downward, so m₂g − T = m₂a. The tension T acts upward "
                "on both blocks."},
    "Banking: Using the Normal force for turning": {
        "example": "A 1000 kg car takes a 100 m radius turn banked at 15° with no friction needed (g = 9.8 m/s²). Vertical: "
                   "N cos 15° = mg, so N = 9800 / 0.966 ≈ 10,150 N. Horizontal: N sin 15° ≈ 10,150 × 0.259 ≈ 2,630 N = mv²/R, so "
                   "v = √(2630 × 100 / 1000) ≈ 16.2 m/s. Check: v = √(Rg tan θ) = √(100 × 9.8 × 0.268) ≈ 16.2 m/s, the same speed."},
}


def apply_overrides(cards: list[dict], log: dict):
    for c in cards:
        o = OVERRIDES.get(c["title"])
        if not o:
            continue
        o = dict(o)
        if "core_last" in o:
            parts = re.split(r"(?<=[.!?])\s+", c["core"].strip())
            o["core"] = " ".join(parts[:-1] + [o.pop("core_last")])
        c.setdefault("_was", {}).update({k: c.get(k) for k in o})
        c.update(o)
        log.setdefault("overrides", []).append({"title": c["title"], "fields": sorted(o)})


def formula_errors(cards: list[dict]) -> dict:
    from ..importer import tex_to_svg
    svgs = tex_to_svg({str(i): c["formula"] for i, c in enumerate(cards) if c.get("formula")})
    out = {}
    for i, v in svgs.items():
        if v.get("error"):
            out[int(i)] = f"LaTeX does not compile: {v['error']}"
        else:
            wx = float((re.search(r'width="([\d.]+)ex"', v["svg"]) or [0, 0])[1])
            if wx > 64:
                out[int(i)] = f"formula too wide ({wx:.0f}ex)"
    return out


def rules(c: dict, notes: str) -> list[str]:
    p = problems(c) + [e for e in kit.card_figure_problems(c) if e not in problems(c)]
    # code gates (root, iteration_87): a real trap, a plain-text title
    if not (c.get("trap") or "").strip() or (c.get("trap") or "").strip().lower() in ("none", "null", "n/a", "-"):
        p.append("trap missing (a real common mistake is required)")
    if re.search(r"[$\\]", c.get("title") or ""):
        p.append("title has LaTeX (plain text with Unicode only, e.g. f_s ≤ μ_s N)")
    w = len((c.get("core") or "").split())
    if not 85 <= w <= 125:
        p.append(f"core {w} words (90-120)")
    # root (iteration 98): examples carry no "Check: ..." line any more (the rule that demanded one is retired)
    if c.get("formula") and ("=" not in c["formula"] and not re.search(r"\\(le|ge|leq|geq|approx|propto)|[<>]", c["formula"])):
        p.append("formula is not an equation")
    bare = re.sub(r"\\(text|mathrm|rm|operatorname)\{[^}]*\}|_\{[^}]*\}|\\[A-Za-z]+", "", c.get("formula") or "")
    if len(re.findall(r"[A-Za-z]{4,}", bare)) >= 2:  # a word formula ("Force = mass times acceleration"), not subscripts
        p.append("formula contains words")
    cp = copied_run(c, notes)
    if cp:
        p.append(f"copied 12+ words from NCERT: {cp}")
    return p


MEASURE = "/app/memory/product/phase61/measure.json"


def main(dry: bool, lean: bool = False, measure: str | None = None, bucket: str = "p61", cap: float | None = None):
    """lean = the three cost levers (text-only check, field-only fix, shorter re-spec); measure = one section, lean, salted (no
    cached answer reused) and never imported: the clean $/card of the production pipeline."""
    run = Run(CH + ("-measure" if measure else "-v3"), cap=cap or (0.45 if measure else 3.6), bucket=bucket)
    run.tag = "p61-grounding"
    secs = ncert_sections(run, CH)
    assert secs, "NCERT text unavailable"
    tags = ncert_tags(secs, BOOK)  # REQ fix 3: the tag is the parsed NCERT section's number + heading, set by code
    from .contentgate import canon_names, retag
    canon = canon_names(CH)  # root (iteration 90): a tag's heading is ITS number's NCERT heading (Waves ran one section low)
    from .contentgate import _sim
    tags = {k: (re.sub(r"\d{1,2}\.\d{1,2}\s+.*$", lambda _m, k=k: f"{k} {canon[k]}", v)
                if k in canon and _sim(v.split(k, 1)[-1], canon[k]) < 0.6 else v) for k, v in tags.items()}  # a wrong heading only
    from ..importer import chapter_index
    names = {t["id"].rsplit("-", 1)[1]: t["name"] for t in chapter_index()[CH]["subtopics"]} | NAMES_EXTRA
    r1 = json.load(open("/app/memory/product/phase61/bakeoff/bakeoff.json"))
    exemplars = [r1["models"]["sonnet"]["cards"][i]["card"] for i in (1, 7, 9)]
    ideas = plan(run, secs, names)
    import hashlib
    # fact-driven depth: the caches below belong to THIS plan only; breadth keeps its legacy names so in-flight checkpoints still resume
    PKEY = ("." + hashlib.sha1(json.dumps(ideas, sort_keys=True, default=str).encode()).hexdigest()[:10]) if PLAN_FACTS else ""
    if TEMPLATE_FIRST:  # root (CTO): capability pre-flight - every template idea drawn for its own case and judged BEFORE drafting
        from . import capflight
        cpath = f"{OUT}{PKEY}.capflight.json"  # a new plan never reuses another plan's pre-flight
        try:
            cres = json.load(open(cpath))
        except (OSError, ValueError):
            run.tag = f"{PRE}-capflight"
            cres = capflight.capability(run, {k: [i for i in v if i not in PRESET] for k, v in ideas.items()}, FIGPLAN, doc_for)
            cres["specs"] = {**(cres.get("specs") or {}), **PRESET}  # highlight variants: the verified spec + callout, no pre-flight spend
            cres["figplan"] = dict(FIGPLAN)
            capflight.save(cpath, cres)
        FIGPLAN.update(cres.get("figplan") or {})
        FIGSPEC.clear()
        FIGSPEC.update(cres.get("specs") or {})
        print("capflight:", json.dumps(cres.get("report")))
    if measure:
        lean, dry = True, False
        ideas = {measure: ideas[measure]}
        run.salt = "p61-measure-1"
    pre = "p61-measure" if measure else PRE
    log = {"plan": ideas, "batches": [], "dropped": [], "flags": 0, "rewrites": 0, "redrafted": 0, "field_fixes": 0, "lean": lean}
    cards: list[dict] = []
    import os
    ck = {k: f"{OUT}{PKEY}.{k}.ckpt.json" for k in ("drafts", "verified")}  # WASTE GUARD (root): a restart never re-pays a finished stage
    stage = "verified" if os.path.exists(ck["verified"]) else ("drafts" if os.path.exists(ck["drafts"]) else None)
    if stage:
        saved = json.load(open(ck[stage]))
        cards, log = saved["cards"], {**log, **saved["log"]}
        print("resumed from checkpoint:", stage, len(cards), "cards", flush=True)
    try:
        for sub, lst in ({} if stage else ideas).items():
            notes = secs.get(SEC[sub], "")
            half = (len(lst) + 1) // 2
            for b, part in enumerate([lst[k:k + 8] for k in range(0, len(lst), 8)]):  # Phase 62: <= 8 ideas a call (17 overflowed the reply)
                brief = [(SEC[sub], i + (_tf_line(i) if TEMPLATE_FIRST else "")) for i in part]
                run.tag = f"{pre}-draft-{sub}-{b}"
                fams = [f for f in (FIGPLAN.get(i, "") for i in part) if f in kit.FAMILIES]
                got = draft(run, "gemini", brief, SRC, f"[{SEC[sub]}] {notes}", DEPTH, exemplars, 24000,
                            kit_doc=(doc_for(tuple(dict.fromkeys(fams))) + "\n" + TF_RULE) if TEMPLATE_FIRST else None)
                if TEMPLATE_FIRST:
                    for k2, c2 in enumerate(got):
                        n2 = c2.get("n") if isinstance(c2.get("n"), int) else k2 + 1
                        if 1 <= n2 <= len(part):
                            c2["_plan_fig"] = FIGPLAN.get(part[n2 - 1], "concept")
                            sp = FIGSPEC.get(part[n2 - 1])
                            if sp:  # the judged spec exactly (same family with other numbers = an unjudged figure: never)
                                c2["figure"] = dict(sp)
                run.tag = f"{pre}-check-{sub}-{b}"
                fl = check(run, "haiku", got, SRC) if got and not lean else []  # lean: no separate check (root): verify + quality governor
                log["flags"] += len(fl)
                log["rewrites"] += apply_flags(got, fl)
                fe = formula_errors(got)
                bad = {i: rules(c, notes) + ([fe[i]] if i in fe else []) for i, c in enumerate(got)}
                bad = {i: p for i, p in bad.items() if p}
                log.setdefault("failed_rules", []).extend(x for p in bad.values() for x in p)
                if lean and NO_FIX:  # root (Phase 62): no field fixes, no re-drafts - a failing card is dropped (the plan is +15 %)
                    for i in list(bad):
                        if all(x in ("formula is not an equation", "formula contains words") for x in bad[i]
                               if V.failing_fields([x]) != {"figure"}):  # schema: the formula is optional - a non-equation is removed
                            got[i]["formula"] = None
                            bad[i] = [x for x in bad[i] if x not in ("formula is not an equation", "formula contains words")]
                        if not bad[i]:
                            pass
                        elif V.failing_fields(bad[i]) == {"figure"}:
                            got[i]["figure"] = None  # a figure-only failure is re-specified in the figure stage
                        else:
                            log["dropped"].append({"title": got[i].get("title"), "why": bad[i]})
                            got[i] = None
                        del bad[i]
                if lean:  # lever 2: a card that failed only field-local rules gets just those fields rewritten
                    for i in list(bad):
                        ff = V.failing_fields(bad[i])
                        if ff is None:
                            continue
                        if ff - {"figure"}:
                            run.tag = f"{pre}-fieldfix-{sub}-{b}"
                            V.fix_fields(run, got[i], bad[i], ff - {"figure"}, notes, DEPTH)
                            log["field_fixes"] += 1
                        if "figure" in ff:
                            got[i]["figure"] = None  # drawn later: concept stand-in -> judged -> re-specified
                        p2 = [x for x in rules(got[i], notes) + list(formula_errors([got[i]]).values()) if V.failing_fields([x]) != {"figure"}]
                        if p2:
                            log["dropped"].append({"title": got[i].get("title"), "why": p2})
                            got[i] = None
                        del bad[i]
                # REQ-1274: fixed once (one re-draft of the failing cards, told what failed), else dropped
                if bad:
                    run.tag = f"{pre}-redraft-{sub}-{b}"
                    fix = [(SEC[sub], f"{got[i].get('title')}: rewrite this card; fix: {'; '.join(p)[:300]}") for i, p in bad.items()]
                    again = draft(run, "gemini", fix, SRC, f"[{SEC[sub]}] {notes}", DEPTH, exemplars, 16000)
                    log["redrafted"] += len(again)
                    run.tag = f"{pre}-recheck-{sub}-{b}"
                    fl2 = check(run, "haiku", again, SRC) if again and not lean else []
                    log["flags"] += len(fl2)
                    log["rewrites"] += apply_flags(again, fl2)
                    fe2 = formula_errors(again)
                    for j, (i, _) in enumerate(bad.items()):
                        c2 = again[j] if j < len(again) else None
                        p2 = (rules(c2, notes) + ([fe2[j]] if j in fe2 else [])) if c2 else ["no re-draft"]
                        only_fig = c2 and bool(p2) and V.failing_fields(p2) == {"figure"}  # every figure gate (incl. geometry) -> redraw, not drop
                        if c2 and (not p2 or only_fig):
                            if only_fig:
                                c2["figure"] = concept_figure(c2)
                                c2["_concept"] = True
                            got[i] = c2
                        else:
                            log["dropped"].append({"title": got[i].get("title"), "why": p2})
                            got[i] = None
                for c in got:
                    if c:
                        c["_sub"], c["_pos"] = sub, f"{sub}-{sum(1 for x in cards if x['_sub'] == sub)}"
                        c["_notes"] = notes
                        cards.append(c)
                log["batches"].append({"sub": sub, "ideas": len(part), "cards": sum(1 for c in got if c)})
                print(sub, b, len(part), "->", sum(1 for c in got if c), "| spent", round(run.spent(), 4), flush=True)
        if not stage:
            json.dump({"cards": cards, "log": log}, open(ck["drafts"], "w"), ensure_ascii=False, default=str)
        if stage == "verified":
            publish(run, cards, log, dry, lean=lean, measure=bool(measure))
            return
        apply_overrides(cards, log)
        for c in cards:
            c["ncert"] = tags[SEC[c["_sub"]]]
        align_examples(run, cards, log)  # the worked example is written on the judged figure's own numbers (before verify)
        # fix 2: the VERIFY pass on every card (re-solve, arbitrate, re-verify, else drop); then the script rules once more
        cards = V.verify_all(run, cards, log, pre, batch=6 if lean else 8, single_retry=not lean)  # 6: no truncated replies
        if lean:  # root's quality governor: Haiku spot-checks 15 %; > 1 real error -> full Haiku check of the chapter
            cards = V.quality_governor(run, cards, log, pre, SRC)
            # code gate: in-chapter near duplicates (code candidates, Haiku confirms; the weaker card is dropped)
            if APPEND:  # a new card that teaches the same idea as a live card is dropped (the live card stays)
                live = list(db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"_id": 0, "title": 1, "gist": 1, "example": 1}))
                both = live + cards
                pairs = [(i, j) for i, j in V.dupe_candidates(both) if (i < len(live)) != (j < len(live))]
                gone = {max(i, j) - len(live) for i, j, _ in V.dupe_judge(run, both, pairs, pre)}
                gone |= {d - len(live) for _, d, _ in V.dupe_judge(run, both, [(i, j) for i, j in V.dupe_candidates(both) if min(i, j) >= len(live)], pre)}
            else:
                gone = {d for _, d, _ in V.dupe_judge(run, cards, V.dupe_candidates(cards), pre)}
            gone |= V.dupe_sure_vs(live, cards) if APPEND else V.dupe_sure(cards)
            log["dupes"] = [cards[i]["title"] for i in sorted(gone)]
            cards = [c for i, c in enumerate(cards) if i not in gone]
        V.add_check_lines(run, [c for c in cards if "example has no Check: line" in rules(c, c["_notes"])], pre)
        keep = []
        for c in cards:
            p2 = [x for x in rules(c, c["_notes"]) + list(formula_errors([c]).values()) if V.failing_fields([x]) != {"figure"}]
            (keep.append(c) if not p2 else log["dropped"].append({"title": c["title"], "why": ["after verify: "] + p2}))
        cards = keep
        for c in cards:
            c["ncert"] = tags[SEC[c["_sub"]]]
        log["retagged"] = retag(run, cards, secs, tags)  # root (iteration 90): a tag whose section text lacks the idea is re-tagged
        json.dump({"cards": cards, "log": log}, open(ck["verified"], "w"), ensure_ascii=False, default=str)
        print("verify:", json.dumps({k: v for k, v in log["verify"].items() if k != "items"}), "| spent", round(run.spent(), 4), flush=True)
        publish(run, cards, log, dry, lean=lean, measure=bool(measure))
    except CapReached as e:
        print("STOPPED:", e, "- nothing imported")
        json.dump(log, open(MEASURE if measure else OUT, "w"), indent=1, ensure_ascii=False, default=str)


def photo_pass(run, cards: list, bad: list, used: set, log: dict):
    """Template-first fallback (root): planned-photo ideas and failed figures get a Commons photo (PD / CC0 / CC BY / CC BY-SA; the
    file title must contain the thing; the vision judge on the top 2 only), unique per card; otherwise the concept figure."""
    want = [(c, str(c.get("_plan_fig", ""))[6:] or None) for c, _ in bad]
    want += [(c, str(c["_plan_fig"])[6:]) for c in cards if str(c.get("_plan_fig", "")).startswith("photo:") and all(c is not b for b, _ in bad)]
    # owner (17 Dec): web images before text boxes — ideas planned "web:" or "concept" (no exact code drawing) try the web lane too
    want += [(c, None) for c in cards if str(c.get("_plan_fig", "")).startswith(("web:", "concept")) and all(c is not b for b, _ in want)]
    pages = {d["figure"].get("source_url") for d in db()["witcards"].find({"figure.source_url": {"$exists": True}}, {"figure.source_url": 1})}
    log["photos"] = []
    from . import webimg as WI
    for c, thing in want:
        got = False
        try:  # (b) the best vision-checked web image for the card's own title / section / keywords
            subj = WI.subject_of(CH)
            x = WI.find(run, subj, f"{c['title']}. {c.get('gist') or ''}", WI.queries(c["title"], str(c.get("ncert") or ""), str(c.get("core") or "")[:200], thing or "", subj))
            raw = x and x["page"] not in pages and (run.fetch(x["big"], binary=True) or run.fetch(x["small"], binary=True))
            if raw:
                k, _ = F.store(CH.split("-", 3)[-1][:12], raw)
                if FIG_PREFIX + k not in used and k not in used:
                    c["_fig"] = {"key": k, "kind": "free", "source": x["source"], "credit": f"{x['author']} · {x['licence']}", "licence": x["licence"],
                                 "author": x["author"], "source_url": x["page"], "family": "photo", "lane": "webimg"}
                    c["figure"], c["_concept"], got = {"family": "photo"}, False, True
                    used.add(FIG_PREFIX + k)
                    pages.add(x["page"])
                    log["photos"].append([c["title"], x["title"][:60], x["source"]])
        except CapReached:
            raise
        except Exception:  # noqa: BLE001 -- a source unreachable: the next lane
            pass
        if thing and not got:
            ks = [w for w in re.sub(r"[^A-Za-z ]", " ", thing).lower().split() if len(w) >= 4]
            try:
                cands = [x for x in F.commons_multi(run, thing, c["title"]) if x["page"] not in pages and any(k[:5] in x["title"].lower() for k in ks)][:2]
                for x in cands:
                    run.tag = f"{PRE}-photo-vision"
                    ok, _ = F.judge(run, f"{c['title']}: {c.get('gist')}", x["small"])
                    raw = ok and (run.fetch(x["big"], binary=True) or run.fetch(x["fallback"], binary=True) or run.fetch(x["small"], binary=True))
                    if raw:
                        k, _ = F.store(CH.split("-", 3)[-1][:12], raw)
                        if FIG_PREFIX + k not in used and k not in used:
                            c["_fig"] = {"key": k, "kind": "free", "source": x["source"], "credit": x["author"], "licence": x["licence"],
                                         "source_url": x["page"], "family": "photo"}
                            c["figure"], c["_concept"], got = {"family": "photo"}, False, True
                            used.add(FIG_PREFIX + k)
                            pages.add(x["page"])
                            log["photos"].append([c["title"], x["title"][:60]])
                            break
            except CapReached:
                raise
            except Exception:  # noqa: BLE001 -- Commons unreachable: the concept figure
                pass
        if not got and ("_fig" not in c or not c.get("_fp")):
            c["_concept"] = True
            if c.get("_fig", {}).get("family") not in TEXT_FAMILIES:
                c.pop("_fig", None)
                _store_fig(c, concept_figure(c), used, False)


_PV: dict = {}


def _verified(c: dict) -> bool:
    """True when the card's figure is, value for value, a spec the capability pre-flight already judged (code gates re-run here)."""
    import json as _j
    import os as _o
    path = OUT + ".capflight.json"
    if path not in _PV:
        sp = (_j.load(open(path)).get("specs") or {}) if _o.path.exists(path) else {}
        norm = lambda d: _j.dumps({k: v for k, v in d.items() if k not in ("caption", "note", "seed")}, sort_keys=True)  # noqa: E731
        _PV[path] = ({norm(v) for v in sp.values()}, norm)
    seen, norm = _PV[path]
    f = c.get("figure") or {}
    return bool(f) and not c.get("_concept") and norm(f) in seen and not kit.card_figure_problems(c)


def _store_fig(c: dict, spec: dict, used: set, dry: bool) -> bool:
    try:
        hits = kit.collisions(kit.layout(spec))  # code gate: no label touches another label, a line, an arrow or a body
        if hits:
            c["_collide"] = hits[:3]
            return False
        webp, w, h = kit.render(spec)
    except Exception:  # noqa: BLE001 -- an undrawable spec falls back to the concept figure
        return False
    key = FIG_PREFIX + "kit/" + __import__("hashlib").sha256(webp).hexdigest()[:16] + ".webp"
    if key in used:
        return False
    if not dry:
        put_blob(key, webp, "image/webp")
    used.add(key)
    c["figure"] = spec
    c["_fig"] = {"key": key.removeprefix(FIG_PREFIX), "kind": "kit", "w": w, "h": h, "family": spec.get("family"),  # family: the API shows it (text-share check)
                 "credit": "Drawn by Wit Cards from the card's figure spec", "spec": spec}  # spec kept: every gate can be re-run on the live figure
    return True


STOP = set("a an the of in on to and for by is are its it as at with from that this when be or into vs".split())


def _cwords(c: dict) -> set:
    return {w for w in re.findall(r"[a-z]+", ((c.get("title") or "") + " " + (c.get("gist") or "")).lower()) if w not in STOP and len(w) > 2}


TITLE_STOP = STOP | set("law laws force forces motion".split())


def near_dupes(cards: list[dict]) -> list[tuple[int, int, float]]:
    """Code gate: pairs of cards in one chapter about the same idea - their titles share >= 2 words that are rare in the
    chapter (in <= 3 titles) and title + gist share >= 25 % of their content words, or title + gist share >= 50 %."""
    import collections
    tw = [{w for w in re.findall(r"[a-z]+", (c.get("title") or "").lower()) if w not in TITLE_STOP and len(w) > 2} for c in cards]
    df = collections.Counter(w for t in tw for w in t)
    ws = [_cwords(c) for c in cards]
    out = []
    for i in range(len(cards)):
        for j in range(i + 1, len(cards)):
            u = ws[i] | ws[j]
            jac = len(ws[i] & ws[j]) / len(u) if u else 0
            rare = len({w for w in tw[i] & tw[j] if df[w] <= 3})
            if (rare >= 2 and jac >= 0.25) or jac >= 0.5:
                out.append((i, j, round(jac, 2)))
    return out


def publish(run, cards, log, dry, lean: bool = False, measure: bool = False):
    from .texfix import clean_card, fix_fake_subscripts, leaks
    seen, keep = set(), []
    for c in cards:  # inline LaTeX in prose -> Unicode by code; a card that still leaks is dropped (code gate, root iteration 88)
        had = "chapter_id" in c
        c.setdefault("chapter_id", CH)  # so clean_card applies the chemistry formula subscripts (root iteration 91)
        clean_card(fix_fake_subscripts(c))
        if not had:
            c.pop("chapter_id", None)
        if len(c.get("trap") or "") > 180:  # batch 3/4: a repaired trap over the importer's 180 lost the card -> whole sentences that fit
            sents = re.split(r"(?<=[.!?])\s+", c["trap"])
            fit = ""
            for x in sents:
                if len((fit + " " + x).strip()) > 180:
                    break
                fit = (fit + " " + x).strip()
            c["trap"] = fit or _short(c["trap"], 178)
        if leaks(c):
            log.setdefault("dropped", []).append({"title": c["title"], "why": leaks(c)[:2]})
            log["latex_dropped"] = log.get("latex_dropped", 0) + 1
    cards[:] = [c for c in cards if not leaks(c)]
    for c in cards:  # one idea, one card: a repeated title is a repeated idea
        t = re.sub(r"[^a-z0-9]", "", c["title"].lower())
        (log.setdefault("dropped_publish", []).append({"title": c["title"], "why": ["duplicate idea (same title)"]}) if t in seen else keep.append(c))
        seen.add(t)
    cards[:] = keep
    from .contentgate import duplicate_fields  # root (iteration 90): a trap / example / insight repeated in the chapter is a repeat
    live = list(db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, **{f: 1 for f in ("trap", "insight", "shortcut", "example", "gist")}})) if APPEND else []
    dup = {d[0] for d in duplicate_fields(live + cards) if not str(d[0]).startswith("wc-")}
    log.setdefault("dropped_publish", []).extend({"title": c["title"], "why": ["duplicate field of another card in the chapter"]} for c in cards if c["title"] in dup)
    cards[:] = [c for c in cards if c["title"] not in dup]
    # figures: Kit render, unique keys app-wide (REQ-1275), concept fallback (REQ-1277)
    used = {d["figure"]["key"] for d in db()["witcards"].find({"hidden": {"$ne": True}, **({} if APPEND else {"chapter_id": {"$ne": CH}}),
                                                                "figure.key": {"$exists": True}}, {"figure.key": 1})}
    used = {FIG_PREFIX + k for k in used}
    for c in cards:
        ok = bool(c.get("figure")) and not kit.validate(c["figure"]) and _store_fig(c, c["figure"], used, dry)
        if not ok:
            c["_concept"] = True
            _store_fig(c, concept_figure(c), used, dry) or _store_fig(c, dict(concept_figure(c), steps=concept_figure(c)["steps"] + [c["title"][:60]]), used, dry)
            if "_fig" not in c:  # batch 3 (oscillations): even the concept figure collided / duplicated -> a unique seeded variant
                _store_fig(c, dict(concept_figure(c), seed=sum(map(ord, c["title"])) % 97, note=_short(c["title"], 46)), used, dry)
    if dry:
        return
    # REQ-1276: every figure judged ALONE with its own card; a rejected one is re-specified once, else the concept figure
    log["vision"] = []
    url = lambda c: f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}"
    bad = []
    for c in cards:
        if "_fig" not in c:  # no drawable figure at all: judged as missing (re-specified below like a rejected one)
            bad.append((c, "needs a diagram of the card's own set-up"))
            continue
        run.tag = ("p61-measure" if measure else "p61-gold") + "-vision"
        if _verified(c):  # lever 2 (root, 18 Dec): the exact spec the preflight judge passed, its numbers in this card -> not judged twice
            ok, why = True, "preflight-verified spec (same family and values; code gates pass)"
        else:
            ok, why = F.judge_kit(run, c, url(c))
        log["vision"].append({"title": c["title"], "key": c["_fig"]["key"], "pass": ok, "why": why, "round": 1})
        c["_fp"] = bool(ok and not c.get("_concept") and c.get("_plan_fig") in kit.FAMILIES and (c.get("figure") or {}).get("family") == c.get("_plan_fig"))
        if not ok:  # a concept (text) figure is re-specified too: every card deserves its own picture
            bad.append((c, why if not c.get("_concept") else "needs a diagram of the card's own set-up, not text boxes; " + why))
    tf = [c for c in cards if c.get("_plan_fig") in kit.FAMILIES]
    log["first_pass"] = {"cards": len(cards), "template_planned": len(tf), "first_pass_ok": sum(1 for c in tf if c.get("_fp")),
                         "rate": round(sum(1 for c in tf if c.get("_fp")) / max(1, len(tf)), 3),
                         "photo_planned": sum(1 for c in cards if str(c.get("_plan_fig", "")).startswith("photo:")),
                         "concept_planned": sum(1 for c in cards if c.get("_plan_fig") == "concept")}
    if TEMPLATE_FIRST:  # root: no re-spec rounds - a failed template / photo idea tries a licensed Commons photo, else the concept figure
        photo_pass(run, cards, bad, used, log)
        bad = []
    if TEXT_CAP is not None and not TEMPLATE_FIRST:  # figure-mix gate (root): text-structured figures above the chapter's cap get a real diagram
        txt = [c for c in cards if (c.get("_concept") or (c.get("figure") or {}).get("family") in TEXT_FAMILIES) and all(c is not b[0] for b in bad)]
        over = len(txt) + sum(1 for c, _ in bad if c.get("_concept")) - int(TEXT_CAP * len(cards))
        want = ", ".join(FIG_FAMILIES) or "a real diagram"
        for c in txt[:max(0, over)]:
            bad.append((c, f"this chapter needs a picture ({want}) of the card's own set-up; text boxes only when no picture exists"))
        log["text_cap"] = {"cap": TEXT_CAP, "text_before": len(txt), "sent_to_respec": max(0, over)}
    for rnd in (2, 3):  # lever: at most two re-specs (with the code-drawn templates), each judged alone again
        if not bad:
            break
        nxt = []
        for k in range(0, len(bad), 10):
            run.tag = ("p61-measure" if measure else "p61-gold") + "-respec"
            part = bad[k:k + 10]
            specs = respec(run, part, "\n" + PLUS + "\n" + TEMPLATES, lean=lean)
            for j, (c, why) in enumerate(part):
                spec = specs[j] if j < len(specs) and isinstance(specs[j], dict) else None
                probs = kit.card_figure_problems(dict(c, figure=spec)) if spec else ["no spec"]
                if not probs and _store_fig(c, spec, used, dry):
                    run.tag = ("p61-measure" if measure else "p61-gold") + "-vision"
                    ok, why2 = F.judge_kit(run, c, url(c))
                    log["vision"].append({"title": c["title"], "key": c["_fig"]["key"], "pass": ok, "why": why2, "round": rnd})
                    if ok:
                        c["_concept"] = spec.get("family") in TEXT_FAMILIES
                        continue
                    nxt.append((c, why2))
                else:
                    nxt.append((c, "; ".join(probs) or why))
        bad = nxt
    log["figure_unresolved"] = [c["title"] for c, _ in bad]
    for c, _ in bad:
        c["_concept"] = True
        _store_fig(c, concept_figure(c), used, dry)
    log["concept_figures"] = sum(1 for c in cards if c.get("_concept"))
    if measure:
        log["cards_out"] = len(cards)
        json.dump(log, open(MEASURE, "w"), indent=1, ensure_ascii=False, default=str)
        print("measure:", len(cards), "cards | spent", round(run.spent(), 4))
        return
    if ID_PREFIX:
        # prefix-wide, not per chapter: Sets and Statistics share 'wc-math11-s' and must never reuse an id
        top = max([int(m.group(1)) for d in db()["witcards"].find({"id": {"$regex": f"^{re.escape(ID_PREFIX)}-v3-"}}, {"id": 1})
                   for m in [re.search(r"-v3-(\d+)$", d["id"])] if m] or [0]) if APPEND else 0
        for n, c in enumerate(cards, top + 1):
            c["_id"], c["_aliases"] = f"{ID_PREFIX}-v3-{n:03d}", []
    else:
        ids_and_aliases(cards, log)
    out, specs = [], {}
    for c in cards:  # root (iteration 91): no card publishes without a figure - the concept figure, else the card is held back
        if not c.get("_fig") and not dry:
            _store_fig(c, concept_figure(c), used, False)
        if not c.get("_fig") and not dry:
            log.setdefault("dropped_publish", []).append({"title": c["title"], "why": ["no figure could be drawn"]})
    cards[:] = [c for c in cards if c.get("_fig") or dry]
    for c in cards:
        doc = {"id": c["_id"], "exams": EXAMS, "chapter_id": CH, "subtopic_id": f"{CH}-{SUBTOPIC_OF.get(c['_sub'], c['_sub'])}",
               **{k: c.get(k) for k in ("title", "gist", "core", "formula", "example", "shortcut", "insight", "trap", "ncert")},
               "figure": c.get("_fig"), "aliases": c.get("_aliases", [])}
        out.append({k: v for k, v in doc.items() if v not in (None, "")})
        specs[c["_id"]] = c.get("figure")
    json.dump({**log, "cards": out, "specs": specs}, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    if dry:
        print("dry run: not imported", len(out))
        return
    from ..importer import import_cards
    # this publish replaces the whole chapter: its current cards (pilot, earlier gold runs) never block a title as a duplicate
    res = import_cards(db(), out, replacing=set() if APPEND else {d["id"] for d in db()["witcards"].find({"chapter_id": CH}, {"id": 1})})
    live = {c["id"] for c in out} - {f["id"] for f in res["failures"]}
    retired = [] if APPEND else [d["id"] for d in db()["witcards"].find({"chapter_id": CH, "id": {"$nin": list(live)}}, {"id": 1})]
    # root 21 Dec: a retired card always carries hidden_reason, and alias_of when the import named the live duplicate
    why = {f["id"]: "; ".join(f["reasons"])[:200] for f in res["failures"]}
    dup = {f["id"]: m.group(1) for f in res["failures"] for r in f["reasons"] if (m := re.search(r"duplicate of existing card (\S+)", r))}
    for cid in retired:
        st = {"hidden": True, "hidden_reason": f"gold publish {CH}: " + (f"import failed ({why[cid]})" if cid in why else "not in the new publish (chapter replaced)")}
        if dup.get(cid) and dup[cid] != cid and dup[cid] in live:  # only a keeper that stays live
            st["alias_of"] = dup[cid]
            db()["witcards"].update_one({"id": dup[cid]}, {"$addToSet": {"aliases": cid}})
        db()["witcards"].update_one({"id": cid}, {"$set": st})  # kept, never deleted
    db()["witcards"].update_many({"id": {"$in": list(live)}}, {"$unset": {"hidden": ""}})  # a card live again is shown again
    log.update({"import": res, "retired": len(retired)})
    json.dump({**log, "cards": out, "specs": specs}, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({"imported": res["imported"], "failures": res["failures"], "retired": len(retired), "spent": round(run.spent(), 4)}))


def _words(t: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", (t or "").lower())}


MAP = "/app/memory/product/phase61/gold_map.json"


def ids_and_aliases(cards: list[dict], log: dict):
    """The 10 original ids go to their closest new cards; every other live pilot id becomes an alias of its closest new card.
    Computed once against the pilot (gold_map.json); a re-run reuses it, and a dropped duplicate's aliases move to its twin."""
    import os
    if os.path.exists(MAP):
        by = json.load(open(MAP))["by_pos"]
        taken = {v["id"] for v in by.values()}
        # each card takes the id + aliases of the first-publish card it matches best (same subtopic, title words); greedy
        pairs = sorted(((len(_words(c["title"]) & _words(v["title"])) + 3 * (c["title"] == v["title"]), ci, pos)
                        for ci, c in enumerate(cards) for pos, v in by.items() if pos.split("-")[0] == c["_sub"]), reverse=True)
        got, used_pos = set(), set()
        for score, ci, pos in pairs:
            if score >= 2 and ci not in got and pos not in used_pos:
                cards[ci]["_id"], cards[ci]["_aliases"], cards[ci]["_pos"] = by[pos]["id"], list(by[pos]["aliases"]), pos
                got.add(ci)
                used_pos.add(pos)
        n = 0
        for c in cards:
            if "_id" not in c:
                n += 1
                while f"{P}v3-{n:03d}" in taken:
                    n += 1
                taken.add(f"{P}v3-{n:03d}")
                c["_id"], c["_pos"] = f"{P}v3-{n:03d}", None
        live = {c["_pos"] for c in cards}
        for pos, v in by.items():  # a card dropped on a re-run: its aliases go to the closest card of its subtopic
            if pos not in live and v["aliases"]:
                sub = pos.split("-")[0]
                best = max([c for c in cards if c["_sub"] == sub] or cards, key=lambda c: len(_words(c["title"]) & _words(v["title"])))
                best.setdefault("_aliases", []).extend(v["aliases"])
        log["original_ids"] = {c["_id"]: c["title"] for c in cards if re.fullmatch(P + r"\d{2}", c["_id"])}
        log["aliases"] = {c["_id"]: c["_aliases"] for c in cards if c.get("_aliases")}
        return
    old = list(db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "core": 1, "subtopic_id": 1}))
    sim = lambda o, c: len(_words(o["title"] + " " + o["core"]) & _words(c["title"] + " " + (c.get("gist") or "") + " " + c["core"])) / (
        1 + len(_words(o["title"] + " " + o["core"]) | _words(c["title"] + " " + c["core"])) ** 0.5) + (0.6 if o["subtopic_id"].endswith(c["_sub"]) else 0)
    originals = [o for o in old if re.fullmatch(P + r"\d{2}", o["id"])]
    free = set(range(len(cards)))
    for o in sorted(originals, key=lambda o: o["id"]):
        best = max(free, key=lambda i: sim(o, cards[i]))
        cards[best]["_id"] = o["id"]
        free.discard(best)
    n = 0
    for i, c in enumerate(cards):
        if "_id" not in c:
            n += 1
            c["_id"] = f"{P}v3-{n:03d}"
    log["original_ids"] = {c["_id"]: c["title"] for c in cards if re.fullmatch(P + r"\d{2}", c["_id"])}
    for o in old:
        if re.fullmatch(P + r"\d{2}", o["id"]):
            continue
        best = max(cards, key=lambda c: sim(o, c))
        best.setdefault("_aliases", []).append(o["id"])
    log["aliases"] = {c["_id"]: c["_aliases"] for c in cards if c.get("_aliases")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--lean", action="store_true")
    ap.add_argument("--measure", default=None, help="one subtopic (e.g. s05): lean, salted, not imported")
    a = ap.parse_args()
    main(a.dry, a.lean, a.measure)
