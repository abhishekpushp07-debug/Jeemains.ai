"""Phase 61 fix pocket: the VERIFY pass (every card, every chapter) and the field-only fix (cost lever).

verify: Gemini 3 Flash re-solves each worked example from its given data only (never reading the card's working or answer),
compares every number / unit / direction, and flags self-contradictions, direction words that disagree with an angle, and
stated conditions that change the physics. A disagreement goes to Claude Haiku 5.5 for arbitration with a targeted rewrite,
then the card is verified again; a card that still disagrees is dropped.
fix_fields: a card that failed only field-local script rules gets just those fields rewritten (not a whole re-draft)."""
import json
import re

from .text2 import MODELS, _json

GEM = ("gemini", "gemini-3-flash-preview")
# Gemini 3 thinking cost (root): the extra request params tried on the first rollout chapter by calibrate_thinking.py; the
# cheapest one that still flags every card of phase61/verify_sensitivity.json is written to THINKING_FILE and used from then on.
THINKING_FILE = "/app/memory/product/phase61/thinking.json"


NOTE = ("A card whose section reads 'JEE syllabus (beyond NCERT)' teaches a JEE topic the rationalised NCERT book (2023) no longer "
        "has, by design: never flag that section label.\n")  # Phase 62 (c)
EFFORT = None  # Phase 62: a verify thinking level set by the rollout ("low" | "medium"); None = THINKING_FILE


def gem_params(base: dict) -> dict:
    import os
    if EFFORT:
        return {**base, "extra_body": {"thinking_config": {"thinking_level": EFFORT}}}
    if os.path.exists(THINKING_FILE):
        return {**base, **(json.load(open(THINKING_FILE)).get("params") or {})}
    return base
FIELDS = ("title", "gist", "core", "formula", "example", "shortcut", "insight", "trap")
SUBJ = "physics"  # subject.set_subject rebinds it
NARROW = False  # root (Phase 62): verify only gist + formula + worked example (+ figure arrows, section); arbitrate numeric/physics only
SERIOUS = re.compile(r"^\s*(numeric|physics|fact)\b", re.I)


def serious(issues) -> bool:
    return any(SERIOUS.match(str(x)) or not re.match(r"^\s*\w+:", str(x)) for x in issues or [])
VERIFY_SYS = "You are an independent physics examiner who re-solves every problem from scratch. Reply with minified JSON only. Recompute every DERIVED quantity explicitly from what the card gives - geometry included (a circumference or diameter gives the radius, then the area A = πr²; never take a length as an area or radius) - before accepting any number."
ARB_SYS = ("You are a senior JEE physics examiner arbitrating between a revision card and an independent examiner. Solve every "
           "disputed point yourself. Reply with minified JSON only.")
RULES = ("core 90-120 words ending with a limit / failure / exam-condition sentence; the example ends with a one-line 'Check:' "
         "(unit or sanity check); the formula is a LaTeX equation; every number in the card agrees with every other; direction "
         "words agree with angles (an angle of 53° north of east is written so, never 'north-east'); no self-contradiction; never "
         "blank or remove the trap (it names a real common mistake); the title is plain text with Unicode, never LaTeX")


def arrows(spec) -> list[str]:
    """The figure's arrows in words ("on A: down a"), so the verifier can hold them against the example."""
    if not isinstance(spec, dict):
        return []
    out = [f"on {f.get('on')}: {f.get('dir')} {f.get('label')}" for f in spec.get("forces") or [] if isinstance(f, dict)]
    if spec.get("family") == "pair":
        out.append(f"pair {spec.get('kind')}: {spec.get('a')} | {spec.get('b')}")
    return out[:10] or [spec.get("family", "")]


def _body(cards: list[dict], notes: dict | None = None) -> str:
    keys = ("title", "gist", "formula", "example") if NARROW else FIELDS
    return json.dumps([{"i": i, **{k: c.get(k) for k in keys if c.get(k)}, **({"section": c["ncert"]} if c.get("ncert") else {}),
                        **({"figure": arrows(c.get("figure"))} if c.get("figure") else {}),
                        **({"dispute": notes[i]} if notes and notes.get(i) else {})}
                       for i, c in enumerate(cards)], ensure_ascii=False, separators=(",", ":"))


DISPUTE = 'A card with a "dispute" field: a second examiner disputes your earlier issue; re-solve it carefully before you decide.\n'


def verify(run, cards: list[dict], note: str = "", notes: dict | None = None) -> list[dict]:
    """One verdict per card: {"i", "agree": bool | None, "mine", "issues": [...]}; None = no verdict returned."""
    prompt = ("For EACH card below:\n(1) Take ONLY the given data of its worked example. Do not read its working or answer first: solve it "
              "yourself from scratch, then compare every number, unit and direction in the card's example with your solution.\n(2) Read "
              "the whole card and flag: any self-contradiction (e.g. 'opposite directions (upward for both)'); a direction word that "
              "disagrees with an angle (53° north of east is NOT 'north-east'); a stated condition, limit or failure case that is wrong, "
              "misleading or changes the physics; example numbers that are not consistent with each other or with the core; any "
              "physics error in any field; a figure arrow whose direction or sign disagrees with the example (which body, up/down, "
              "left/right, the sign of a velocity or acceleration); a free-body figure without the weight mg (unless the card "
              "says gravity is absent); an idea that does not belong to its NCERT \"section\"; a magnitude that is physically impossible against its reference value (root iteration 89: |U| at a height can never exceed |U| at the surface, GMm/R = mgR; a speed above c, an efficiency above 100 %, a strain above the breaking strain) - recompute the reference value and compare.\nUse g as the card uses it and NCERT sign conventions; rounding differences under 2% agree.\n"
              f"{note}{NOTE}{DISPUTE if notes else ''}"
              f"Cards:\n{_body(cards, notes)}\n\n"
              + ('Reply {"cards":[{"i":0,"agree":true,"issues":[]}]} listing EVERY card - the verdict JSON only: never echo your '
                 'working or the card back; "agree" is false if ANY issue exists; each issue <= 20 words, names its field, states '
                 'your value, and starts with its kind: "numeric:", "physics:", "fact:" or "other:".' if NARROW else
                 'Reply {"cards":[{"i":0,"agree":true,"mine":"your final answer, <= 20 words","issues":[]}]} listing EVERY card; '
                 '"agree" is false if ANY issue exists; each issue <= 25 words, names its field and starts with its kind: '
                 '"numeric:", "physics:", "fact:" or "other:".'))
    r = _json(run.ai("text", *GEM, VERIFY_SYS, prompt, est=0.02, params=gem_params({"max_tokens": 16000})))
    got = {d.get("i"): d for d in (r.get("cards") or []) if isinstance(d, dict)} if isinstance(r, dict) else {}
    return [got.get(i) or {"i": i, "agree": None, "mine": "", "issues": []} for i in range(len(cards))]


NO_THINK = {"extra_body": {"thinking": {"type": "disabled"}}}  # Haiku 5.5 thinks by default: 620 vs 84 output tokens, same verdict
ARB_BATCH, ARB_TOKENS = 3, 2000  # root (Phase 62, a): short JSON verdicts; a reply cut at max_tokens is retried card by card


def arbitrate(run, items: list[tuple[dict, dict]]) -> list[dict]:
    """Haiku arbitrates a batch of disputed cards (one call per <= 5 cards; Claude returns nothing at max_tokens, so batches stay small)."""
    body = json.dumps([{"i": i, "card": {k: c.get(k) for k in FIELDS + ("ncert",) if c.get(k)}, "examiner_answer": v.get("mine") or "-",
                        "examiner_issues": v.get("issues") or []} for i, (c, v) in enumerate(items)], ensure_ascii=False, separators=(",", ":"))
    prompt = (f"Disputed cards:\n{body}\n\nFor each card decide who is right on each issue. card_wrong is true ONLY for a numeric, "
              "physics or fact error in the card (a wrong number, unit, sign, direction, law, condition or NCERT section); style "
              "and length are not errors. If the card is wrong, rewrite ONLY the fields that need it (whole field values) keeping these rules: "
              f"{RULES}. Reply {{\"cards\":[{{\"i\":0,\"work\":\"your key computation, <= 40 words\",\"card_wrong\":true|false,\"why\":\"<= 20 words\",\"rewrites\":{{\"field\":\"new value\"}}}}]}} "
              "listing every card. JSON only: no working, no text before or after it; rewrites only when card_wrong is true.")
    r = _json(run.ai("text", *MODELS["haiku"], ARB_SYS, prompt, est=0.01, params={"max_tokens": ARB_TOKENS, **NO_THINK}))
    got = {d.get("i"): d for d in (r.get("cards") or []) if isinstance(d, dict)} if isinstance(r, dict) else {}
    return [got.get(i) or {"card_wrong": None, "why": "no arbitration reply", "rewrites": {}} for i in range(len(items))]


def verify_all(run, cards: list[dict], log: dict, tag: str, batch: int = 8, single_retry: bool = True) -> list[dict]:
    """Verify -> arbitrate -> re-verify; returns the cards that survive. Logged per card in log["verify"]."""
    vlog = log.setdefault("verify", {"checked": 0, "agreed": 0, "disputed": 0, "card_wrong": 0, "verifier_wrong": 0, "changed": 0,
                                     "dropped": 0, "unverified": 0, "items": []})
    verdicts = []
    for k in range(0, len(cards), batch):
        run.tag = f"{tag}-verify"
        verdicts += verify(run, cards[k:k + batch])
    miss = [i for i, v in enumerate(verdicts) if v.get("agree") is None]
    if miss and not single_retry:  # lever: the cards the verifier skipped are verified again together (one call, not one each)
        run.tag = f"{tag}-verify"
        for i, v in zip(miss, verify(run, [cards[i] for i in miss])):
            verdicts[i] = v
    for i, v in enumerate(verdicts):  # (gold chapter only: still skipped -> verified on its own; lean: dropped as unverified)
        if v.get("agree") is None and single_retry:
            run.tag = f"{tag}-verify"
            verdicts[i] = verify(run, [cards[i]])[0]
    keep, disputed = [], []
    for c, v in zip(cards, verdicts):
        vlog["checked"] += 1
        if (v.get("agree") is True and not v.get("issues")) or (NARROW and v.get("agree") is False and not serious(v.get("issues"))):
            vlog["agreed"] += 1  # (narrow mode: style-only issues are not arbitrated)
            keep.append(c)
        elif v.get("agree") is None:
            vlog["unverified"] += 1
            vlog["dropped"] += 1
            vlog["items"].append({"title": c["title"], "verdict": "no verdict after two tries: dropped"})
            log.setdefault("dropped", []).append({"title": c["title"], "why": ["verify: no verdict"]})
        else:
            disputed.append((c, v))
    vlog["disputed"] = len(disputed)
    items, notes = [], {}
    for k in range(0, len(disputed), ARB_BATCH):  # arbitration, batched
        run.tag = f"{tag}-arbitrate"
        part = disputed[k:k + ARB_BATCH]
        got = arbitrate(run, part)
        if len(part) > 1:  # a batch cut at max_tokens: each card it lost is arbitrated on its own once
            got = [arbitrate(run, [cv])[0] if a.get("card_wrong") is None else a for cv, a in zip(part, got)]
        for (c, v), a in zip(part, got):
            if a.get("card_wrong") is None:  # still no verdict: never counted as "verifier wrong" - the card is dropped
                vlog["unresolved"] = vlog.get("unresolved", 0) + 1
                vlog["dropped"] += 1
                vlog["items"].append({"title": c["title"], "issues": v.get("issues"), "verdict": "no arbitration verdict: dropped"})
                log.setdefault("dropped", []).append({"title": c["title"], "why": ["verify: no arbitration verdict"]})
                continue
            item = {"title": c["title"], "issues": v.get("issues"), "mine": v.get("mine"), "card_wrong": a.get("card_wrong"), "why": a.get("why")}
            from .text2 import bad_rewrite
            rw = {f: t for f, t in (a.get("rewrites") or {}).items() if f in FIELDS and isinstance(t, str) and t.strip() and not bad_rewrite(c.get(f), t)}
            if a.get("card_wrong") and rw:
                vlog["card_wrong"] += 1
                c.setdefault("_was", {}).update({f: c.get(f) for f in rw})
                c.update(rw)
                item["changed"] = sorted(rw)
            else:
                vlog["verifier_wrong"] += 1
                notes[id(c)] = a.get("why") or "the card is right as written"
            items.append((c, item))
    for k in range(0, len(items), 8):  # re-verify, batched; still disagreeing -> dropped
        run.tag = f"{tag}-reverify"
        part = items[k:k + 8]
        v2s = verify(run, [c for c, _ in part], notes={j: notes[id(c)] for j, (c, _) in enumerate(part) if id(c) in notes})
        for (c, item), v2 in zip(part, v2s):
            item["reverify"] = {"agree": v2.get("agree"), "issues": v2.get("issues")}
            if v2.get("agree") is True and not v2.get("issues"):
                keep.append(c)
                vlog["changed"] += 1 if item.get("changed") else 0
            else:
                vlog["dropped"] += 1
                item["dropped"] = True
                log.setdefault("dropped", []).append({"title": c["title"], "why": ["verify: still disagrees after arbitration"] + list(v2.get("issues") or [])})
            vlog["items"].append(item)
    order = {id(c): i for i, c in enumerate(cards)}
    return sorted(keep, key=lambda c: order[id(c)])


FIELD_OF = [(r"^title", "title"), (r"^trap", "trap"), (r"^core|copied", "core"), (r"example|check", "example"), (r"formula|latex", "formula"), (r"^gist", "gist"),
            (r"insight", "insight"), (r"shortcut", "shortcut"), (r"trap", "trap")]


def failing_fields(probs: list[str]) -> set | None:
    """The fields a list of script-rule problems points at ("figure" for a figure rule); None if one needs a whole re-draft."""
    out = set()
    for p in probs:
        q = p.lower()
        if q.startswith(("figure", "free-body", "recoil", "third-law", "missing figure", "unknown family", "bad curve", "curve ",
                         "point (", "vernier", "screw_gauge", "magnitude ", "error_bars", "label (")):  # + the Phase 62 figure gates
            out.add("figure")
            continue
        f = next((f for rx, f in FIELD_OF if re.search(rx, q)), None)
        if not f:
            return None
        out.add(f)
    return out


def fix_fields(run, card: dict, probs: list[str], fields: set, notes: str, depth: str) -> bool:
    prompt = (f"Card: {json.dumps({k: card.get(k) for k in FIELDS if card.get(k)}, ensure_ascii=False)}\n\nNCERT text: {notes[:4000]}\n\n"
              f"Rewrite ONLY these fields: {', '.join(sorted(fields))}, so that these problems are fixed: {'; '.join(probs)[:400]}.\n"
              f"Rules: {depth}\n{RULES}\nReply {{\"field\": \"new value\"}} with only those fields.")
    r = _json(run.ai("text", *GEM, f"You fix single fields of {SUBJ} revision cards. Reply with minified JSON only.", prompt, est=0.004,
                     params=gem_params({"max_tokens": 6000})))
    if not isinstance(r, dict):
        return False
    rw = {f: t for f, t in r.items() if f in fields and isinstance(t, str) and t.strip()}
    card.update(rw)
    return bool(rw)


SPOT_SHARE = 0.15


def quality_governor(run, cards: list[dict], log: dict, tag: str, source: str) -> list[dict]:
    """Root's quality governor (no separate full Haiku check): Haiku spot-checks a random 15 % of the chapter's cards (text only).
    More than one card with a real error in the sample -> the full Haiku check runs on the whole chapter. Flags are applied
    as targeted field rewrites either way; the caller re-runs the script rules."""
    import random
    from .text2 import apply_flags, check
    rnd = random.Random(tag + str(len(cards)))
    k = max(1, round(len(cards) * SPOT_SHARE))
    sample = rnd.sample(range(len(cards)), min(k, len(cards)))
    qlog = log.setdefault("quality", {"sample": len(sample), "sample_flagged_cards": 0, "full_check": False, "flags": 0})
    flags = []
    for j in range(0, len(sample), 8):
        run.tag = f"{tag}-spotcheck"
        part = [cards[i] for i in sample[j:j + 8]]
        for f in check(run, "haiku", part, source, text_only=True):
            if isinstance(f.get("card"), int) and 0 <= f["card"] < len(part):
                flags.append(dict(f, card=sample[j + f["card"]]))
    real = re.compile(r"wrong|incorrect|error|should be|not equal|miscalcul|sign|unit|contradict|false|inconsistent|mistak|invalid", re.I)
    flagged = {f["card"] for f in flags if real.search(str(f.get("issue") or f.get("why") or ""))}  # numeric / physics / fact only
    qlog["sample_flagged_cards"] = len(flagged)
    if len(flagged) > 1:
        qlog["full_check"] = True
        flags = []
        for j in range(0, len(cards), 8):
            run.tag = f"{tag}-fullcheck"
            part = cards[j:j + 8]
            flags += [dict(f, card=j + f["card"]) for f in check(run, "haiku", part, source, text_only=True)
                      if isinstance(f.get("card"), int) and 0 <= f["card"] < len(part)]
    qlog["flags"] = len(flags)
    apply_flags(cards, flags)
    return cards


DUPE_J, DUPE_SURE = 0.28, 0.6  # Phase 62 (root, iteration 88): tighter; >= 0.6 title+gist overlap is a duplicate by code


def add_check_lines(run, cards: list[dict], tag: str) -> int:
    """Phase 62: a verify / check rewrite of the example sometimes loses its closing "Check:" line, and the card then failed the
    post-verify gate. One cheap batched call (Gemini, minimal thinking) writes the missing line for those cards only."""
    if not cards:
        return 0
    run.tag = f"{tag}-checkline"
    body = json.dumps([{"i": i, "example": c.get("example"), "formula": c.get("formula")} for i, c in enumerate(cards)], ensure_ascii=False)
    prompt = (f"Worked examples:\n{body}\n\nFor each, write ONE closing line that starts with 'Check:' and verifies the final answer "
              "(units, substitution back, or a limiting case), <= 25 words, plain Unicode (no LaTeX). Reply {\"checks\":[{\"i\":0,\"check\":\"Check: ...\"}]} only.")
    r = _json(run.ai("text", *GEM, f"You check worked {SUBJ} examples. Reply JSON only.", prompt, est=0.004,
                     params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "minimal"}}}))
    n = 0
    for x in (r or {}).get("checks", []) if isinstance(r, dict) else []:
        i, t = x.get("i"), str(x.get("check") or "").strip()
        if isinstance(i, int) and 0 <= i < len(cards) and t.startswith("Check:"):
            cards[i]["example"] = (cards[i].get("example") or "").rstrip() + "\n" + t
            n += 1
    return n


def dupe_sure(cards: list[dict]) -> set[int]:
    """Indexes to drop without a model call: of two cards whose title + gist words overlap >= DUPE_SURE, the one with the shorter core."""
    stop = set("a an the of in on to and for by is are its it as at with from that this when be or into vs must".split())
    words = lambda c: {w for w in re.findall(r"[a-z]+", ((c.get("title") or "") + " " + (c.get("gist") or "")).lower()) if w not in stop and len(w) > 2}
    cw = [words(c) for c in cards]
    gone = set()
    for i in range(len(cards)):
        for j in range(i + 1, len(cards)):
            u = cw[i] | cw[j]
            ti, tj = cards[i].get("title") or "", cards[j].get("title") or ""
            eq = lambda t: re.sub(r"\s", "", t.split(":", 1)[-1]) if "=" in t else None
            if eq(ti) and eq(tj) and eq(ti) != eq(tj):  # two different named equations are two ideas
                continue
            if i not in gone and j not in gone and u and len(cw[i] & cw[j]) / len(u) >= DUPE_SURE:
                gone.add(j if len((cards[j].get("core") or "").split()) <= len((cards[i].get("core") or "").split()) else i)
    return gone


def dupe_sure_vs(live: list[dict], cards: list[dict]) -> set[int]:
    """New cards (indexes into cards) that duplicate a live card, or each other, by code."""
    out = set(dupe_sure(cards))
    for j, c in enumerate(cards):
        if j not in out and any(dupe_sure([x, c]) for x in live):  # any overlap with a live card drops the NEW card
            out.add(j)
    return out


def dupe_candidates(cards: list[dict]) -> list[tuple[int, int]]:
    """Pairs whose titles share >= 2 words rare in the chapter (in <= 3 titles), or whose title + gist share >= 35 %."""
    import collections
    stop = set("a an the of in on to and for by is are its it as at with from that this when be or into vs law laws force forces motion".split())
    words = lambda t: {w for w in re.findall(r"[a-z]+", (t or "").lower()) if w not in stop and len(w) > 2}
    tw = [words(c.get("title")) for c in cards]
    cw = [words((c.get("title") or "") + " " + (c.get("gist") or "")) for c in cards]
    df = collections.Counter(w for t in tw for w in t)
    out = []
    for i in range(len(cards)):
        for j in range(i + 1, len(cards)):
            u = cw[i] | cw[j]
            if len({w for w in tw[i] & tw[j] if df[w] <= 3}) >= 2 or (u and len(cw[i] & cw[j]) / len(u) >= DUPE_J):
                out.append((i, j))
    return out


def dupe_judge(run, cards: list[dict], pairs: list[tuple[int, int]], tag: str) -> list[tuple[int, int, int]]:
    """Code gate, in-chapter near duplicates: Haiku reads each candidate pair (title, gist, example) and says whether both cards
    teach the same idea; returns (keep, drop, pair index) for the confirmed ones (keep = the better card, by Haiku)."""
    out = []
    for k in range(0, len(pairs), 12):
        part = pairs[k:k + 12]
        body = json.dumps([{"pair": n, "A": {f: cards[i].get(f) for f in ("title", "gist", "example")},
                            "B": {f: cards[j].get(f) for f in ("title", "gist", "example")}} for n, (i, j) in enumerate(part)], ensure_ascii=False, separators=(",", ":"))
        run.tag = f"{tag}-dupes"
        r = _json(run.ai("text", *MODELS["haiku"], "You find duplicate revision cards. Reply with minified JSON only.",
                         f"Candidate pairs from one chapter:\n{body}\n\nA pair is a duplicate only if both cards teach the same idea with "
                         'the same kind of example (a reader would learn nothing new from the second). Reply {"pairs":[{"pair":0,"duplicate":true|false,'
                         '"keep":"A"|"B"}]} listing every pair.', est=0.004, params={"max_tokens": 1500}))  # with thinking: without it Haiku merged distinct equations
        for d in (r.get("pairs") or []) if isinstance(r, dict) else []:
            n = d.get("pair")
            if d.get("duplicate") is True and isinstance(n, int) and 0 <= n < len(part):
                i, j = part[n]
                out.append((i, j, k + n) if d.get("keep") != "B" else (j, i, k + n))
    return out
