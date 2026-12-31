"""Phase 134b: the NEET Match writer (portal OFF). Root's prompts: memory/product/phase134b/writer_prompt.md.
Owner change (29 Dec): "Tum banao 40 dollar ke emergent api se neet ka match" - writer + checkers call the EMERGENT LLM key directly
(emergentintegrations LlmChat with Claude: claude-sonnet-5-5 / claude-haiku-5-5, the names the witcards engine already uses successfully
on Emergent), no Anthropic attempt; its own ledger bucket neet-match-emergent (tokens x price, hard cap $40 checked before every call,
collection p134b_spend), on top of the $100 launch parent;
status file work/status.json. Per chapter, checkpointed in work/ch/<chapter>.json:
  write (Sonnet, <= 40 cards per call, the chapter's full anchor list) -> map to set_schema_v1 (mf-neetw-<card> on neet-<chapter>)
  -> $0 guards (P134 guard2 tile/anchor rules, invisible chars, verbatim source_quote in the card, giveaway, names-another-anchor)
  -> checker (Haiku; Sonnet on every flag/unsure + a 15 % probe of passes; probe misses > 5 % -> Sonnet checks every pass)
  -> import (existing importer/packer, RULES_v2) as published, the rest quarantined with reasons (never deleted).
The checker is calibrated (writer_prompt.md section 3) before it judges any real set: run `calibrate` first; `run` refuses otherwise.
CLI (cd /app/backend): python -m features.match.neet134b status|calibrate|run [chapter ...]|revert|reapply|coverage"""
import asyncio
import json
import os
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from content_build.quality import db
from features.llm import provider
from features.match import factory as v1, importer, lint
from features.match import factory2 as f2
from features.match.neet134 import CW_STOP, INVIS, _tok, anchor_fault, cards, chapters, ncert_only, short_term, tile_fault
from features.match.store import CHAPTERS, SETS, refresh_chapter, syllabus_chapters

WORK = Path("/app/memory/product/phase134b/work")
REL, OWNER, BUCKET, CAP = "p134b-neet-writer", "mf", "neet-match-emergent-r3", 40.0
# Phase 136 (owner: "Neet ka match banao 40 dollar me"): round 3 runs on the Emergent LLM key DIRECT (emergentintegrations LlmChat,
# round 1's path). No OpenAI, no Anthropic, no provider chain: neet134b's OpenAI path (openai_call) stays unused. New bucket, $40 hard
# stop; the round-1 bucket (neet-match-emergent, $39.29) and the round-2 bucket (neet-match-openai, $6.06) stay as booked.
# Change 2 (30 Dec, owner: "Start neet match with open AI"): round 2 calls OpenAI directly (provider.openai_text, exact model ids),
# never another paid provider; any OpenAI failure pauses the run cleanly (resume per chapter). Round 1's Emergent bucket stays booked.
R1_BUCKET = "neet-match-emergent"


def _fits(t: str, chars: int) -> bool:
    """root's game-board hard limits: the pixel fit AND at most `chars` visible characters (soft hyphens do not count)"""
    return f2.tilefit.fits(t) and len(t.replace("\u00ad", "")) <= chars


# Owner order (30 Dec, "gpt sol 6.2 se sara kaam krao"): writer, first-pass AND strict checker are all GPT-6.2 Sol.
SONNET, HAIKU, OPUS = "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"  # Emergent names (witcards engine uses the first two)
WRITER_MODEL = os.environ.get("P136_WRITER", SONNET)  # pilot: Sonnet 5.5 vs Opus 5.5; then the winner (status.json "writer")
# USD per million tokens: input, output (reasoning tokens bill as output), cached input. Sol per the owner order (<= 272K input);
# the gpt-5.5 / gpt-5.4-mini rows stay so the round-2 calls made before the switch keep their booked price (same $40 total cap).
PRICE = {"gpt-6.2-sol": (2.0, 10.0, 0.10), "gpt-5.5": (5.0, 30.0, 0.50), "gpt-5.4-mini": (0.75, 4.50, 0.075)}
# Anthropic list prices (USD / M input, output, cache read): Sonnet 5.5 3 / 15, Haiku 5.5 1 / 5 (= witcards core.PRICE), Opus 5.5 4 / 20.
PRICE.update({SONNET: (3.0, 15.0, 0.30), HAIKU: (1.0, 5.0, 0.10), OPUS: (4.0, 20.0, 0.20)})
SPEND, SIDE = "p134b_spend", "match_neet_p134b_log"
CHUNK, PROBE, PROBE_MISS_MAX = 40, 0.15, 0.05
# root (29 Dec, decision b): the approved P134b bar - caught >= 95 %, two-fit >= 9/10, goods flagged <= 40 % (strict Sonnet flags on
# borderline two-fit are correct behaviour). writer_prompt.md section 3's original bar was 90 % / 9/10 / 5 %.
BAR = {"caught": 95.0, "good_flagged": 40.0}
MIN_LIVE, AIM_LIVE, CH_CAP = 9, 12, 2.5  # round minimum, aim, and the most one chapter may spend before it is "Coming soon" (round 2: GPT-5.5 costs ~1.8x Sonnet)
RESCUE_OK = {"standalone", "no_giveaway"}  # checker-only flags a rescue may fix; never correct / grounded / only_here
RESCUE_GUARD = ("tile too long", "giveaway", "starts with a verb", "no subject noun", "fact flags")
RESERVE = 0.75  # kept back from the slices: the release re-check / last calls never cross the hard cap
WRITE_N = 6  # cards per writer call: Sonnet writes ~1,100 output tokens per card (measured), so 40 cards would truncate at 12k
PROMPTS = (Path("/app/memory/product/phase134b/writer_prompt.md")).read_text()
WRITER = PROMPTS.split("## 1. WRITER")[1].split("```")[1].strip()
# the game engine's hard limits, stated to the writer so it writes to the P134 $0 guards instead of losing ~80 % of its tiles to them
# (measured 29 Dec: 28 of 34 tiles dropped for "too long" / "label tile"). The guards themselves are unchanged.
WRITER_LIMITS = """

HARD LIMITS OF THE GAME BOARD (a tile that breaks one is thrown away by the engine):
- Every tile is at most 28 characters including spaces (a phone tile is 2 short lines). Count them. Prefer 15-26.
- Every tile contains one of these verbs: is, are, has, have, forms, produces, gives, needs, requires, contains, causes,
  increases, decreases, prevents, provides, makes, shows, remains, depends, converts, follows, lies, results, adds, cannot,
  never, only, no, not; OR a symbol / number (=, :, →, %, a digit, °C, Greek letter). Other verbs do not count.
  "Site: inner membrane", "Produces 2 ATP per glucose", "Has no cell wall" are fine; "Lifelong growth in plants" is not.
- Every tile has at least 3 real words (formula tiles: at least 1).
- The anchor is at most 24 characters.
- Write 3-4 tiles per set (not 6): fewer, sharper tiles.
- Set "trap" to null (the board does not use it yet), and keep level_reason to 3 words."""
WRITER_LIMITS += """

ROUND-1 LESSONS (root's review rejected these; never write them):
- No non-NCERT trivia: pH of foods or saliva, lab safety ("use only in fume hoods"), blood alcohol, molar masses, Nobel years,
  etymology, half-lives of new elements, brand or industrial details. Every tile must be a fact the NCERT chapter itself teaches.
- No generic or worked-exercise anchors: not "Holistic health", "Medical assistance", "Social influencers", "Metabolites for
  Welfare", not "R = 15 cm mirror" or a numbered exercise. An anchor is one specific NCERT term, law, structure or process.
- A tile must be self-contained next to its anchor (no "Holds only for relaxed eye"), and FALSE for every other anchor of the chapter,
  above all its SIBLINGS listed below (anchors sharing a head term or concept). If a fact is true of a sibling too, do not write it."""
CHECKER = PROMPTS.split("## 2. CHECKER")[1].split("```")[1].strip()
# calibration try 1 (29 Dec): the strict tier answered "unsure: short fragment" for every short tile (root's section 3 counts short
# tiles like "Autosomes = 22 pairs" as GOOD). This note defines "standalone" as the board shows it: anchor + tile, read together.
CHECKER_NOTE = """

HOW TO READ "standalone": on the board the tile sits next to its ANCHOR, so read "ANCHOR - tile" together. Short tiles are the
normal format and are fine: "Needs active meristems" beside "Open form of growth", "Autosomes = 22 pairs", "Root tip cells → root cap"
are standalone = yes. Answer standalone = no only for a dangling clause (starts with is/are/which/that/where, no subject), an
analogy, a heading, or a pronoun with no referent. Never answer "unsure" just because a tile is short; answer "unsure" only when
you genuinely cannot tell whether the statement is true, grounded or unique.
Label-style tiles are normal too: "Level: tissue; diploblastic", "Value = m × specific heat", "Path: equilibrium states" are complete
beside their anchor. no_giveaway = no whenever the tile contains the anchor's own name or its key word (e.g. anchor "Mollusca",
tile "Mollusca: gills in mantle cavity")."""
# GPT-6.2 Sol calibration, prompt try 1 (30 Dec): Sol flagged 52 % of good tiles, mostly for sharing a common word with the anchor,
# for "NCERT does not say it explicitly" although the verified card does, and for simplifications that are still true.
CHECKER_NOTE += """
WHAT COUNTS (read carefully):
- no_giveaway = no only when the tile contains the anchor's NAME or its distinctive term (Mollusca, Tollens, Porifera, Bakanae). A
  shared general word is NOT a giveaway: "RNA", "gene", "T", "heat", "magnetic", "target", "acid" may appear in tile and anchor.
- grounded: judge against the SOURCE CARD; each card is a verified NCERT card. If the card states the fact, grounded = yes, even
  if you remember NCERT phrasing it differently. Never answer unsure only because NCERT's own words are not quoted.
- only_here = no only when the tile, AS WRITTEN, is clearly true of another listed anchor. A tile that is true but leaves out a
  condition or simplifies is still correct = yes and only_here = yes, unless the omission makes it false."""


async def emergent_text(model: str, system: str, messages: list, max_tokens: int, *, with_usage: bool = True, temperature=None):
    """one direct Emergent LlmChat call (Claude on the Universal Key); no Anthropic attempt"""
    import os
    import time

    from emergentintegrations.llm.chat import LlmChat, UserMessage
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"p134b-{time.time_ns()}", system_message=system).with_model("anthropic", model)
    params = {"max_tokens": max_tokens}  # the Emergent Claude 5.5 names only accept the default temperature (1)
    if model == HAIKU:  # Haiku 5.5 thinks by default: ~4x the output tokens and truncated JSON at our max_tokens (measured 29 Dec)
        params["extra_body"] = {"thinking": {"type": "disabled"}}
    r = await chat.with_params(**params).send_message_with_tools(UserMessage(text=messages[-1]["content"] if isinstance(messages[-1]["content"], str)
                                                                             else "".join(b.get("text", "") for b in messages[-1]["content"])))
    return (r.content or "", r.usage) if with_usage else (r.content or "")


async def openai_call(model: str, system: str, messages: list, max_tokens: int, *, with_usage: bool = True, temperature=None):
    """one direct OpenAI call (round 2); no other provider, no fallback"""
    return await provider.openai_text(model, system, messages, max_tokens, with_usage=with_usage, model_id=model)


call = emergent_text  # round 3 (Phase 136); tests swap this for a mocked client
# writer_prompt.md rule 1 (root): never "anything starting with is/are/has/was/can/which/that/where", nor the P134 pronoun/connective
# fragments. Unlike P134's $0 cutter, a capitalised verb-led tile about the anchor ("Produces 2 ATP net per glucose") is allowed.
ROOT_LEAD = re.compile(r"^(is|are|was|were|be|been|has|have|had|can|could|may|might|which|that|where|who|whom|whose|what|when|while|whereas|"
                       r"it|its|they|them|their|this|these|those|there|here|like|unlike|and|or|but|so|because|since|as|than|then|also|only|"
                       r"the first|the second|the same|the other|the rest|first|second|third|conversely|however|thus|hence|therefore|"
                       r"instead|similarly|likewise|both|either|neither|not|no|some|many|most|all|each|another|other|such|i\.e|e\.g)\b", re.I)


class Paused(Exception):
    """the run stops cleanly: key missing / out of credit / cap reached. Work so far is checkpointed."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def spent() -> float:
    return round(float(sum(r["usd"] for r in db()[SPEND].find({"bucket": BUCKET}, {"usd": 1}))), 4)


def status(**kw) -> dict:
    WORK.mkdir(parents=True, exist_ok=True)
    p = WORK / "status.json"
    st = json.loads(p.read_text()) if p.exists() else {"state": "idle"}
    st.update(kw)
    done = sorted(f.stem for f in (WORK / "ch3").glob("*.json") if json.loads(f.read_text()).get("stage") == "done") if (WORK / "ch3").exists() else []
    r1 = round(float(sum(r["usd"] for r in db()[SPEND].find({"bucket": R1_BUCKET}, {"usd": 1}))), 4)
    r2 = round(float(sum(r["usd"] for r in db()[SPEND].find({"bucket": "neet-match-openai"}, {"usd": 1}))), 4)
    lv = db()[SETS].count_documents({"chapter_id": {"$regex": "^neet-"}, "status": "published"})
    st.update(spent=spent(), cap=CAP, bucket=BUCKET, round=3, writer=WRITER_MODEL, chapters_done=len(done), chapters_total=len(chapters()),
              emergent_r3_usd=spent(), round1_emergent_usd=r1, round2_openai_usd=r2, openai_usd_this_round=0.0, anthropic_usd=0.0, live_sets=lv, updated_at=now())
    st["line"] = (f"{st['state']}: ${st['spent']:.2f} / ${CAP:.0f} Emergent (round 3, writer {WRITER_MODEL}), chapters {st['chapters_done']}/"
                  f"{st['chapters_total']}, live NEET sets {lv}, playable {st.get('playable', '?')}")
    p.write_text(json.dumps(st, indent=1))
    return st


def ask(model: str, prompt: str, max_tokens: int, tag: str) -> str:
    """one direct Emergent call, booked in bucket neet-match-emergent-r3 (tokens x list price); the cap is checked before every call.
    Timeouts / connection / 5xx / rate limits get 3 retries. A budget / balance error pauses with "Universal Key balance low" and
    books $0; anything else that keeps failing pauses cleanly (never another provider)."""
    if not os.environ.get("EMERGENT_LLM_KEY"):
        status(state="paused", reason="EMERGENT_LLM_KEY not set")
        raise Paused("Emergent key missing")
    pin, pout, _pc = PRICE[model]
    est = (len(prompt) / 3.5 * pin + (max_tokens + 512) * pout) / 1e6
    if spent() + est > CAP:
        status(state="paused", reason=f"cap ${CAP:.0f} reached")
        raise Paused("cap reached")
    for attempt in range(4):
        try:
            text, u = asyncio.run(call(model, "Reply with JSON only.", [provider.user_message(prompt)], max_tokens, with_usage=True))
            break
        except Exception as e:  # noqa: BLE001 - classify, never fall back
            name, msg = type(e).__name__, provider.sanitize(str(e)).lower()
            if any(k in msg for k in ("budget", "balance", "credit", "billing", "insufficient", "quota", "402")):
                status(state="paused", reason="Universal Key balance low")
                raise Paused("Universal Key balance low") from None
            if "authentication" in msg or "invalid api key" in msg or "401" in msg:
                status(state="paused", reason="Emergent key invalid")
                raise Paused("Emergent key invalid") from None
            if attempt == 3:
                status(state="paused", reason=f"Emergent call failed ({name})")
                raise Paused(f"Emergent call failed ({name})") from None
            asyncio.run(asyncio.sleep(10 * (attempt + 1)))
    tin, tout = int(getattr(u, "input_tokens", 0) or 0), int(getattr(u, "output_tokens", 0) or 0)
    cached = min(tin, int(getattr(u, "cache_read_input_tokens", 0) or 0))
    usd = ((tin - cached) * pin + cached * _pc + tout * pout) / 1e6 or est  # no usage reported -> book the estimate
    db()[SPEND].insert_one({"bucket": BUCKET, "model": model, "tag": tag, "in": tin, "cached_in": cached, "out": tout, "usd": usd, "at": now()})
    return text


def _json(t: str) -> dict:
    m = re.search(r"\{.*\}", t or "", re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except ValueError:
        return {}


FIELDS = ("title", "core", "gist", "shortcut", "insight", "formula")


def card_json(c: dict) -> dict:
    return {"card_id": c["id"], **{k: c.get(k) for k in FIELDS if c.get(k)}}


def card_text(c: dict) -> str:
    return "\n".join(str(c.get(k) or "") for k in FIELDS + ("example", "trap"))


# ---------------------------------------------------------------- write + map + $0 guards
def siblings(ch: str) -> list:
    """the chapter's reviewed sibling anchor pairs (match_conflicts, sources p134b:sibling), as anchor texts"""
    d = db()
    pairs = list(d["match_conflicts"].find({"chapter_id": ch, "active": True, "sources": "p134b:sibling"}, {"a": 1, "b": 1}))
    names = {x["set_id"]: x["anchor"]["text"] for x in d[SETS].find({"set_id": {"$in": [i for p in pairs for i in (p["a"], p["b"])]}}, {"set_id": 1, "anchor.text": 1})}
    return sorted([names[p["a"]], names[p["b"]]] for p in pairs if p["a"] in names and p["b"] in names)


def write_chunk(ch: str, subject: str, title: str, cls: str, chunk: list, anchors: list) -> dict:
    p = (WRITER.replace("{subject}", subject).replace("{chapter}", title).replace("{class}", cls) + WRITER_LIMITS
         + "\n\nANCHORS ALREADY LIVE OR WRITTEN IN THIS CHAPTER (do not reuse them or near-synonyms; tiles must be false for them too):\n"
         + json.dumps(anchors, ensure_ascii=False)
         + "\n\nSIBLING ANCHOR PAIRS IN THIS CHAPTER (never dealt together; a new anchor that shares a head term or concept with one of the"
           " anchors above is a sibling too, and every tile must be false for it):\n" + json.dumps(siblings(ch), ensure_ascii=False)
         + "\n\nCARDS:\n" + json.dumps([card_json(c) for c in chunk], ensure_ascii=False))
    t = ask(WRITER_MODEL, p, min(16000, 1800 * len(chunk) + 800), f"write:{ch}")
    out = _json(t)
    if not out.get("sets") and '"sets"' in (t or ""):  # cut off at max_tokens: keep every complete set before the cut
        body = t[t.index('"sets"'):]
        cut = body.rfind('},{"anchor"')
        if cut < 0:
            cut = body.rfind('}, {"anchor"')
        if cut > 0:
            out = _json("{" + body[:cut + 1] + "]}")
            out["salvaged"] = True
    return out


LEVEL = {"easy": 0, "medium": 20, "hard": 40}


def to_sets(ch: str, subject: str, raw: dict, cm: dict, taken: dict, quarantine: list) -> list:
    """writer JSON -> set_schema_v1 docs via the factory's to_v1 (ambiguity across anchors), after the $0 guards"""
    out, st = [], f2_stats()
    for s in raw.get("sets") or []:
        c = cm.get(str(s.get("card_id")))
        a = INVIS.sub("", str(s.get("anchor") or "")).strip()
        why_a = "card not in this chapter's verified NEET cards" if not c else anchor_fault(a, "") or ("anchor flags" if lint.anchor_flags(a) else "") \
            or ("" if _fits(a, 24) else "anchor too long for a tile")
        if why_a:
            quarantine.append({"card_id": s.get("card_id"), "anchor": a, "why": "guard anchor: " + why_a})
            continue
        base = 30 if "-12-" in ch else 20
        lv = base + LEVEL.get(str(s.get("level")), 20)
        src, facts = card_text(c), []
        for f in s.get("facts") or []:
            t = INVIS.sub("", str(f.get("tile") or "")).strip()
            q = str(f.get("source_quote") or "")
            ak = set(lint.akey(a).split())
            why = (_tf(t, subject) or ("source_quote not verbatim in the card" if not q or q not in src else "")
                   or ("giveaway: repeats the anchor's words" if ak and ak & {w for w in lint.akey(t).split() if len(w) > 3} else "")
                   or ("fact flags" if lint.fact_flags(t) else "") or ("" if _fits(t, 28) else "tile too long"))
            if why:
                quarantine.append({"card_id": c["id"], "anchor": a, "tile": t, "q": q, "why": "guard tile: " + why})
                continue
            facts.append({"text": lint.notation(lint.subject_fix(t, subject))[0], "peek": q[:120], "type": "other", "source_quote": q,
                          "source_card_id": c["id"], "level": lv, "level_reason": str(s.get("level_reason") or s.get("level") or "")[:60],
                          "verify": {"ok": False, "by": "pending"}, "_trap": f.get("trap")})
        if len(facts) < 2:
            quarantine.append({"card_id": c["id"], "anchor": a, "why": "guard: under 2 facts"})
            continue
        draft = {"cluster": [c], "set": {"anchor": {"text": a, "why": str(s.get("learned_line") or "")[:140]}, "level": lv,
                                         "kind": "concept", "level_reason": str(s.get("level_reason") or "")[:60], "fact_pool": facts}}
        y = v1.to_v1(ch, draft, st, taken, subject=subject)
        if not y:
            quarantine.append({"card_id": c["id"], "anchor": a, "why": "to_v1: ambiguous with another anchor of the chapter"})
            continue
        sid = "mf-neetw-" + c["id"]
        y.update(set_id=sid, exams=["NEET"])
        for i, fx in enumerate(y["fact_pool"]):
            fx["fact_id"] = f"{sid}.f{i + 1}"
            fx.pop("_trap", None)
        y["learned_line"] = str(s.get("learned_line") or "").strip()[:160] or v1.learned_line(y)
        out.append(y)
    return out


def f2_stats():
    from collections import Counter, defaultdict
    return defaultdict(Counter, {"reject": Counter(), "notation": Counter(), "trap_sources": Counter()})


def names_other_anchor(sets: list, live_anchors: list) -> None:
    """P134 $0 two-fit guard: a fact whose content words name another anchor of the chapter is dropped (marked)"""
    for x in sets:
        others = [_tok(a) for a in live_anchors if a != x["anchor"]["text"]]
        x["fact_pool"] = [f for f in x["fact_pool"] if not any(o & _tok(f["text"]) for o in others)]


# ---------------------------------------------------------------- checker
def check_prompt(subject: str, sets: list, anchors: list, cm: dict) -> str:
    body = [{"set": x["set_id"], "anchor": x["anchor"]["text"], "facts": [{"i": i, "tile": f["text"], "source_quote": f.get("source_quote", "")}
             for i, f in enumerate(x["fact_pool"])], "source_card": card_json(cm[x["source_card_ids"][0]]) if x.get("source_card_ids") and x["source_card_ids"][0] in cm else {}}
            for x in sets]
    return (CHECKER.replace("{subject}", subject) + CHECKER_NOTE + "\n\nOTHER ANCHORS IN THE CHAPTER:\n" + json.dumps(anchors, ensure_ascii=False)
            + "\n\nSETS:\n" + json.dumps(body, ensure_ascii=False))


KEYS = ("correct", "grounded", "only_here", "standalone", "no_giveaway")


def judge(model: str, subject: str, sets: list, anchors: list, cm: dict, tag: str) -> dict:
    """{set_id: {"anchor": yes|no|unsure, "facts": {i: "pass"|"fail"|"unsure", ...}, "why": {...}}} (missing -> unsure)"""
    raw = _json(ask(model, check_prompt(subject, sets, anchors, cm), 400 + 260 * sum(len(x["fact_pool"]) for x in sets), tag))
    out = {}
    for v in raw.get("verdicts") or []:
        if not isinstance(v, dict):
            continue
        fs, why, bad = {}, {}, {}
        for f in v.get("facts") or []:
            if not isinstance(f, dict) or not isinstance(f.get("i"), int):
                continue
            ans = [str(f.get(k, "unsure")).lower() for k in KEYS]
            fs[f["i"]] = "fail" if "no" in ans else "pass" if all(a == "yes" for a in ans) else "unsure"
            bad[f["i"]] = [k for k, a in zip(KEYS, ans) if a != "yes"]
            why[f["i"]] = str(f.get("why") or "")[:80] + (f" (also fits {f['also_fits']})" if f.get("also_fits") not in (None, "", "null") else "")
        out[str(v.get("set"))] = {"anchor": str(v.get("anchor_ok", "unsure")).lower(), "facts": fs, "why": why, "bad": bad}
    return out


def tiered(subject: str, sets: list, anchors: list, cm: dict, ch: str, rng: random.Random, probe: dict, batch: int = 6) -> dict:
    """Haiku on all; Sonnet on every flag/unsure + 15 % of passes (all passes once the probe miss rate > 5 %). -> fact verdicts"""
    final = {}
    for j in range(0, len(sets), batch):
        part = sets[j:j + batch]
        h = judge(HAIKU, subject, part, anchors, cm, f"haiku:{ch}")
        need = []
        for x in part:
            v = h.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}})
            hv = {i: v["facts"].get(i, "unsure") for i in range(len(x["fact_pool"]))}
            esc = probe["escalated"] or v["anchor"] != "yes" or any(r != "pass" for r in hv.values()) or rng.random() < PROBE
            final[x["set_id"]] = {"anchor": v["anchor"], "facts": hv, "why": v["why"], "bad": v.get("bad", {}), "by": HAIKU}
            if esc:
                need.append(x)
        if need:
            s = judge(SONNET, subject, need, anchors, cm, f"sonnet:{ch}")
            for x in need:
                hv = final[x["set_id"]]
                sv = s.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}})
                sf = {i: sv["facts"].get(i, "unsure") for i in range(len(x["fact_pool"]))}
                for i, r in hv["facts"].items():
                    if r == "pass" and hv["anchor"] == "yes":
                        probe["n"] += 1
                        probe["miss"] += sf[i] != "pass"
                final[x["set_id"]] = {"anchor": sv["anchor"], "facts": sf, "why": sv["why"], "bad": sv.get("bad", {}), "by": SONNET}
        if probe["n"] >= 40 and probe["miss"] / probe["n"] > PROBE_MISS_MAX and not probe["escalated"]:
            probe["escalated"] = True
    return final


# ---------------------------------------------------------------- calibration (writer_prompt.md section 3)
def _good_seeds(rng: random.Random, n: int = 110) -> list:
    """known-good tiles: a verbatim sentence of a verified NEET card under the card's own clear anchor term (short_term of the title),
    passing every $0 guard (tile fit, lead word, content words, no anchor word). P134's live tiles are mostly mnemonic shorthand
    ("Masking = Relaxation"), which the strict checker rightly fails, so they are not used as "good". 2-4 per chapter, so siblings exist."""
    d, out = db(), []
    chs = sorted(chapters())
    rng.shuffle(chs)
    for ch in chs:
        got = []
        cs = cards(d, ch)
        rng.shuffle(cs)
        for c in cs:
            a = short_term(c.get("title") or "")
            if not a or anchor_fault(a, "") or any(a == g["set"]["anchor"]["text"] for g in got):
                continue
            ak = {w[:5] for w in re.findall(r"[a-z]{4,}", a.lower())}
            for fld in ("gist", "core"):
                for sent in re.split(r"(?<=[.;])\s+", str(c.get(fld) or "")):
                    t = sent.strip().rstrip(".;").strip()
                    if not (5 <= len(t.split()) <= 16) or tile_fault(t, ROOT_LEAD) or not _fits(t, 28) or lint.fact_flags(t) \
                            or ak & {w[:5] for w in re.findall(r"[a-z]{4,}", t.lower())} or INVIS.search(t) \
                            or len([w for w in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", t) if w.lower() not in CW_STOP]) < 4:
                        continue
                    got.append({"set": {"set_id": "", "chapter_id": ch, "anchor": {"text": a}, "source_card_ids": [c["id"]]},
                                "fact": {"text": t, "source_quote": t}})
                    break
                else:
                    continue
                break
            if len(got) == 4:
                break
        if len(got) >= 2:
            out += got
        if len(out) >= n:
            break
    return out


def _writer_candidates(rng: random.Random, n_ch: int = 12, n_cards: int = 8) -> list:
    """good candidates = real writer output (Sonnet, the section-1 prompt) on a small breadth sample of 6 chapters (2 per NEET subject
    group), after every $0 guard: the tiles Haiku will actually judge. Cards used here are not excluded from the run."""
    cache = WORK / "seed_candidates.json"
    if cache.exists():
        return json.loads(cache.read_text())
    d, out = db(), []
    by_sub: dict = {}
    for ch, sub in sorted(chapters().items()):
        by_sub.setdefault(sub, []).append(ch)
    pick = []
    for sub in sorted(by_sub):
        xs = by_sub[sub][:]
        rng.shuffle(xs)
        pick += [(ch, sub) for ch in xs[:max(1, -(-n_ch // len(by_sub)))]]
    for ch, sub in pick[:n_ch]:
        cs = breadth_order(cards(d, ch), n_cards)[:n_cards]
        cm = {c["id"]: c for c in cs}
        meta = syllabus_chapters()[ch]
        raw = write_chunk(ch, sub, meta.get("title") or ch, "12" if "-12-" in ch else "11", cs, [])
        for x in to_sets(ch, sub, raw, cm, {}, []):
            for f in x["fact_pool"]:
                out.append({"set": {"set_id": "", "chapter_id": ch, "anchor": {"text": x["anchor"]["text"]}, "source_card_ids": [f["source_card_id"]]},
                            "fact": {"text": f["text"], "source_quote": f.get("source_quote", "")}})
    WORK.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def _screened_goods(rng: random.Random) -> list:
    """the good candidates that Sonnet (the strict tier) passes on every question against their chapter's seed anchors; cached in
    work/seed_goods.json so every calibration try judges the same items (screening ~ $0.3 once)."""
    p = WORK / "seed_goods.json"
    if p.exists():
        return json.loads(p.read_text())
    cand, d = _writer_candidates(rng), db()
    cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [g["set"]["source_card_ids"][0] for g in cand]}}, {"_id": 0})}
    anchors_of: dict = {}
    for g in cand:
        anchors_of.setdefault(g["set"]["chapter_id"], set()).add(g["set"]["anchor"]["text"])
    keep = []
    for j in range(0, len(cand), 8):
        part = cand[j:j + 8]
        sets = [dict(g["set"], set_id=f"g{j + n}", fact_pool=[g["fact"]]) for n, g in enumerate(part)]
        v = judge(SONNET, "NEET", sets, sorted({a for g in part for a in anchors_of[g["set"]["chapter_id"]]}), cm, "calibrate:screen")
        keep += [g for n, g in enumerate(part) if v.get(f"g{j + n}", {}).get("anchor") == "yes" and v[f"g{j + n}"]["facts"].get(0) == "pass"]
    WORK.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
    return keep


def _seed_bank(rng: random.Random) -> list:
    """writer_prompt.md section 3: 50 known-good tiles + 50 seeded faults (5 kinds x 10), each a one-fact set judged against the
    seed anchors of its chapter. Faults are made from OTHER good seeds than the 50 used as good. Good = a verbatim card sentence
    under the card's anchor that passed every $0 guard AND Sonnet's strict check (so the bar measures Haiku against the strict tier)."""
    goods = _screened_goods(rng)
    by0: dict = {}
    for g in goods:
        by0.setdefault(g["set"]["chapter_id"], []).append(g)
    goods = [g for g in goods if len(by0[g["set"]["chapter_id"]]) >= 2]
    by: dict = {}
    for g in goods:
        by.setdefault(g["set"]["chapter_id"], []).append(g)
    pick = goods[:]
    rng.shuffle(pick)
    good, rest = pick[:50], pick[50:]
    items = [{"kind": "good", "set": g["set"], "fact": g["fact"]} for g in good]
    frag = ["is like a light bulb", "has the same carbon count", "where it is and how it is governed", "are 'different' families",
            "the process remains adiabatic", "which happens in the dark", "can be seen under a microscope", "that forms the outer layer",
            "has two of them", "is found in most cells"]
    swap = [("increases", "decreases"), ("decreases", "increases"), ("higher", "lower"), ("lower", "higher"), ("inner", "outer"),
            ("outer", "inner"), ("more", "less"), ("positive", "negative"), ("negative", "positive"), ("maximum", "minimum"),
            ("absent", "present"), ("present", "absent"), ("large", "small"), ("small", "large"), ("plants", "animals"), ("animals", "plants")]
    for kind in ["fragment", "two_fit", "wrong_value", "ungrounded", "giveaway"]:
        made = 0
        for g in rest + good:
            if made == 10:
                break
            x, f, t = g["set"], g["fact"], None
            if kind == "fragment":
                t = frag[made]
            elif kind == "two_fit":
                o = next((y for y in by[x["chapter_id"]] if y["set"]["anchor"]["text"] != x["anchor"]["text"]), None)
                if o:
                    items.append({"kind": kind, "set": x, "fact": dict(o["fact"])})
                    made += 1
                continue
            elif kind == "wrong_value":
                m = re.search(r"\d+(?:\.\d+)?", f["text"])
                if m:
                    t = f["text"][:m.start()] + str(int(float(m.group(0)) * 2 + 1)) + f["text"][m.end():]
                else:
                    sw = next(((p, q) for p, q in swap if re.search(rf"\b{p}\b", f["text"], re.I)), None)
                    t = re.sub(rf"\b{sw[0]}\b", sw[1], f["text"], count=1, flags=re.I) if sw else None
            elif kind == "ungrounded":
                o = rng.choice([y for y in goods if y["set"]["chapter_id"] != x["chapter_id"]])
                items.append({"kind": kind, "set": x, "fact": dict(f, text=o["fact"]["text"])})
                made += 1
                continue
            elif kind == "giveaway":
                t = f"{x['anchor']['text']}: {f['text']}"
            if t and t != f["text"]:
                items.append({"kind": kind, "set": x, "fact": dict(f, text=t)})
                made += 1
    return items


def calibrate(model: str = HAIKU, rs: int = 1345) -> dict:
    """writer_prompt.md section 3 bars (>= 90 % caught, two-fit >= 9/10, good flagged <= 5 %), measured three ways on the same
    100 items: the first-pass checker alone (Haiku), the tiered checker exactly as `run` uses it (Haiku, then Sonnet on every
    flag/unsure + a 15 % probe of passes; Sonnet's verdict is final), and the pipeline (the P134 $0 guards first - an item they
    drop never reaches a checker - then the tiered checker). `pass` = the tiered pipeline meets every bar."""
    rng, d = random.Random(rs), db()
    items = _seed_bank(rng)
    cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": list({i["set"]["source_card_ids"][0] for i in items})}}, {"_id": 0})}
    anchors_of: dict = {}
    for i in items:
        anchors_of.setdefault(i["set"]["chapter_id"], set()).add(i["set"]["anchor"]["text"])

    def verdicts(m: str, idx: list) -> dict:
        out = {}
        for j in range(0, len(idx), 6):
            part = idx[j:j + 6]
            sets = [dict(items[k]["set"], set_id=f"cal{k}", fact_pool=[items[k]["fact"]]) for k in part]
            anchors = sorted({a for k in part for a in anchors_of.get(items[k]["set"]["chapter_id"], ())})
            v = judge(m, "NEET", sets, anchors, cm, f"calibrate:{m}")
            for k in part:
                vv = v.get(f"cal{k}", {"anchor": "unsure", "facts": {}, "why": {}})
                out[k] = ("pass" if vv["facts"].get(0) == "pass" and vv["anchor"] == "yes" else vv["facts"].get(0, "unsure") if vv["anchor"] == "yes" else "fail",
                          vv.get("why", {}).get(0, ""))
        return out
    first = verdicts(model, list(range(len(items))))
    prng = random.Random(rs + 1)
    esc = [k for k in range(len(items)) if first[k][0] != "pass" or prng.random() < PROBE]
    strict = verdicts(SONNET, esc)
    tiered_v = {k: strict[k] if k in strict else first[k] for k in range(len(items))}
    guard = {}
    for k, i in enumerate(items):
        t, a = i["fact"]["text"], i["set"]["anchor"]["text"]
        ak = set(lint.akey(a).split())
        guard[k] = tile_fault(t, ROOT_LEAD) or ("giveaway" if ak & {w for w in lint.akey(t).split() if len(w) > 3} else "") \
            or ("fact flags" if lint.fact_flags(t) else "") or ("" if _fits(t, 28) else "tile too long")

    def score(ver: dict, with_guard: bool) -> dict:
        r = {"good": 0, "good_flagged": 0, "caught": {}, "n": {}}
        for k, i in enumerate(items):
            flagged = ver[k][0] != "pass" or (with_guard and bool(guard[k]))
            if i["kind"] == "good":
                r["good"] += 1
                r["good_flagged"] += flagged
            else:
                r["n"][i["kind"]] = r["n"].get(i["kind"], 0) + 1
                r["caught"][i["kind"]] = r["caught"].get(i["kind"], 0) + flagged
        f = sum(r["n"].values())
        r.update(faults=f, caught_pct=round(100 * sum(r["caught"].values()) / max(1, f), 1),
                 good_flagged_pct=round(100 * r["good_flagged"] / max(1, r["good"]), 1))
        r["pass"] = r["caught_pct"] >= BAR["caught"] and r["caught"].get("two_fit", 0) >= 0.9 * r["n"].get("two_fit", 10) and r["good_flagged_pct"] <= BAR["good_flagged"]
        return r
    res = {"model": model, "strict": SONNET, "first_pass": score(first, False), "tiered": score(tiered_v, False),
           "pipeline": score(tiered_v, True), "escalated": len(esc), "at": now()}
    res["pass"] = res["pipeline"]["pass"]
    rows = [{"kind": i["kind"], "anchor": i["set"]["anchor"]["text"], "tile": i["fact"]["text"], "first": first[k], "strict": strict.get(k),
             "guard": guard[k]} for k, i in enumerate(items)]
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"calibration_r3_{model}.json").write_text(json.dumps(dict(res, rows=rows), indent=1, ensure_ascii=False))
    status(state="calibrated" if res["pass"] else "calibration_failed",
           calibration={k: (res[k] if k in ("model", "pass", "escalated") else {x: res[k][x] for x in ("caught_pct", "caught", "good_flagged_pct", "pass")})
                        for k in ("model", "first_pass", "tiered", "pipeline", "pass", "escalated")})
    return res


# ---------------------------------------------------------------- per chapter, checkpointed
def _ck(ch: str) -> Path:  # round 3 checkpoints (round 1's in work/ch, round 2's in work/ch2 are kept)
    (WORK / "ch3").mkdir(parents=True, exist_ok=True)
    return WORK / "ch3" / f"{ch}.json"


def _log() -> dict:
    p = WORK / "release.json"
    return json.loads(p.read_text()) if p.exists() else {"release": REL, "published": [], "quarantined": []}


def _save_log(log: dict):
    (WORK / "release.json").write_text(json.dumps(log, indent=1))


def clear_anchor(c: dict) -> bool:
    t = short_term(c.get("title") or "")
    return bool(t) and not anchor_fault(t, "")


def breadth_order(cs: list, n: int = CHUNK) -> list:
    """writer order: the first n cards are a BREADTH sample of the chapter - every subtopic (NCERT section) gets a share in
    proportion to its card count (largest remainder, >= 1 each while seats last), clear-anchor-titled cards first inside a
    subtopic; the rest follow, round-robin across subtopics, so later rounds stay spread too."""
    groups: dict = {}
    for c in sorted(cs, key=lambda c: (not clear_anchor(c), len(c.get("title") or ""), c["id"])):
        groups.setdefault(c.get("subtopic_id") or "", []).append(c)
    keys, total, n = sorted(groups), len(cs), min(n, len(cs))
    seat = {k: 0 for k in keys}
    for k in sorted(keys, key=lambda k: -len(groups[k]))[:n]:
        seat[k] = 1
    left = n - sum(seat.values())
    if left > 0:
        want = {k: n * len(groups[k]) / total for k in keys}
        extra = {k: max(0.0, want[k] - seat[k]) for k in keys}
        for k in keys:
            add = min(int(extra[k]), len(groups[k]) - seat[k], left)
            seat[k] += add
            left -= add
        for k in sorted(keys, key=lambda k: -(extra[k] - int(extra[k]))):
            if left <= 0:
                break
            if seat[k] < len(groups[k]):
                seat[k], left = seat[k] + 1, left - 1
        while left > 0:  # only if rounding left a seat with room elsewhere
            k = next(k for k in keys if seat[k] < len(groups[k]))
            seat[k], left = seat[k] + 1, left - 1
    heads = [groups[k][:seat[k]] for k in keys]  # round-robin, so a budget cut part-way through chunk 1 still spans the subtopics
    head = [g[i] for i in range(max((len(g) for g in heads), default=0)) for g in heads if i < len(g)]
    rest_g = [groups[k][seat[k]:] for k in keys]
    rest = [g[i] for i in range(max((len(g) for g in rest_g), default=0)) for g in rest_g if i < len(g)]
    return head + rest


RESCUE = """You fix Match tiles for NEET {subject}. Each item is ONE tile that was rejected only for its FORM (too long, not standalone,
or it repeats the anchor's words). Rewrite it so that, read beside its ANCHOR, it is a complete true statement copied from or strictly
entailed by its SOURCE QUOTE (no new facts). Rules: at most 28 characters including spaces; contains a verb (is, are, has, forms,
produces, gives, needs, requires, contains, causes, increases, decreases, prevents, provides, makes, shows, lies, results, cannot,
only, no, not) or a symbol/number (=, :, →, %, a digit); never uses the anchor's own words; no analogy, no pronoun lead.
If no faithful rewrite exists, return "" for that item.
Return JSON only: {"tiles": [{"id": "<id>", "tile": "..."}]}

ITEMS:
"""


def rescue(subject: str, items: list, ch: str) -> dict:
    """root's rescue pass: one Sonnet rewrite per form-only reject, from its own source_quote; the caller re-runs every guard
    and the full tiered check. -> {id: new tile}"""
    if not items:
        return {}
    body = [{"id": i["id"], "anchor": i["anchor"], "tile": i["tile"], "problem": i["why"][:60], "source_quote": i["q"]} for i in items]
    raw = _json(ask(SONNET, RESCUE.replace("{subject}", subject) + json.dumps(body, ensure_ascii=False), 600 + 300 * len(items), f"rescue:{ch}"))
    return {str(t.get("id")): INVIS.sub("", str(t.get("tile") or "")).strip() for t in raw.get("tiles") or [] if isinstance(t, dict) and t.get("tile")}


# Phase 139 round 4 (STEPS C+D): new sets go to a separate pending release (status "pending", not in packs) until the builder's
# hand review publishes them; Physics tiles that are formulas or two-content-word statements pass the content-word floor (the v2
# tile check then drops worked-example numbers). Both off by default (rounds 1-3 unchanged); features/match/neet139r4.py turns them on.
PENDING, PHYS_RELAX = False, False
LIVE_ST = ["published"]


def _tf(t: str, subject: str = "") -> str:
    f = tile_fault(t, ROOT_LEAD)
    if f == "too few content words" and PHYS_RELAX and subject in ("Physics", "Chemistry"):
        # round 4: symbol tiles ("Order: B > Tl > Ga > Al > In", "Tl: poor 4f and 5d shielding", "SI unit: N m² C⁻¹") pass
        from features.match.neet134 import _content_words
        cw = len(_content_words(t))
        if cw >= 2 or re.search(r"[=∝⟂→<>≥≤]", t) or (cw >= 1 and len(re.findall(r"\b[A-Z][a-z]?[₀-₉]*\b", t)) >= 2):
            return ""
    return f


def _guard_tile(t: str, a: str, q: str, src: str, subject: str) -> str:
    ak = set(lint.akey(a).split())
    return (_tf(t, subject) or ("source_quote not verbatim in the card" if not q or q not in src else "")
            or ("giveaway" if ak and ak & {w for w in lint.akey(t).split() if len(w) > 3} else "")
            or ("fact flags" if lint.fact_flags(t) else "") or ("" if _fits(t, 28) else "tile too long"))


def run_chapter(ch: str, subject: str, rng: random.Random, probe: dict, max_chunks: int = 99, target: int = AIM_LIVE, budget: float | None = CH_CAP,
                chunks_now: int | None = None) -> dict:
    """depth-first (root, decision b): write this chapter WRITE_N cards per call, in breadth order, until it has `target` live
    sets, its cards run out, or it has spent `budget`; then the next chapter. Under MIN_LIVE it is "Coming soon". Each call is
    checkpointed. Form-only rejects get one rescue rewrite + the full re-check."""
    d = db()
    ck = json.loads(_ck(ch).read_text()) if _ck(ch).exists() else {"chapter_id": ch, "stage": "new", "chunks": []}
    if ck["stage"] == "done":
        return ck
    meta = syllabus_chapters()[ch]
    cs = breadth_order(cards(d, ch))
    cm = {c["id"]: c for c in cs}
    live = list(d[SETS].find({"chapter_id": ch, "status": {"$in": LIVE_ST}}, {"_id": 0}))
    done_cards = {c for k in ck["chunks"] for c in k["cards"]}
    allowed = {c["id"] for c in cs[:CHUNK * max_chunks]}
    s0 = spent() - sum(k.get("usd", 0) for k in ck["chunks"])
    while len(live) < target and (budget is None or spent() - s0 < budget):
        chunk = [c for c in cs if c["id"] in allowed and c["id"] not in done_cards and not d[SETS].find_one({"set_id": "mf-neetw-" + c["id"]}, {"_id": 1})][:WRITE_N]
        u0 = spent()
        if not chunk:
            break
        anchors = sorted({x["anchor"]["text"] for x in live})
        raw = write_chunk(ch, subject, meta.get("title") or ch, "12" if "-12-" in ch else "11", chunk, anchors)
        quarantine, taken = [], {lint.akey(a): "live" for a in anchors}
        sets = to_sets(ch, subject, raw, cm, taken, quarantine)
        all_anchors = sorted(set(anchors) | {x["anchor"]["text"] for x in sets})
        names_other_anchor(sets, all_anchors)
        verdict = tiered(subject, sets, all_anchors, cm, ch, rng, probe) if sets else {}
        good, bad, kept = [], [], {}
        for x in sets:
            v = verdict.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}, "bad": {}, "by": None})
            kept[x["set_id"]] = [f for i, f in enumerate(x["fact_pool"]) if v["anchor"] == "yes" and v["facts"].get(i) == "pass"]
        # rescue: checker flags that are only standalone / giveaway, and guard drops for form, on sets whose anchor passed
        by_anchor = {x["anchor"]["text"]: x for x in sets if verdict.get(x["set_id"], {}).get("anchor") == "yes"}
        items = []
        for x in by_anchor.values():
            v = verdict[x["set_id"]]
            for i, f in enumerate(x["fact_pool"]):
                ks = set(v.get("bad", {}).get(i, []))
                if v["facts"].get(i) != "pass" and ks and ks <= RESCUE_OK:
                    items.append({"id": f"{x['set_id']}#c{i}", "set": x["set_id"], "anchor": x["anchor"]["text"], "tile": f["text"], "q": f.get("source_quote", ""), "card": f["source_card_id"], "why": "checker: " + ",".join(sorted(ks))})
        for n, qd in enumerate(quarantine):
            x = by_anchor.get(qd.get("anchor"))
            if x and qd.get("tile") and qd.get("q") and any(r in qd["why"] for r in RESCUE_GUARD):
                items.append({"id": f"{x['set_id']}#g{n}", "set": x["set_id"], "anchor": qd["anchor"], "tile": qd["tile"], "q": qd["q"], "card": qd["card_id"], "why": qd["why"]})
        new = rescue(subject, items[:24], ch) if items else {}
        rescued, tries, rlog = 0, 0, []
        if new:
            tmp: dict = {}
            for it in items[:24]:
                t = new.get(it["id"])
                if not t or t == it["tile"]:
                    continue
                why = _guard_tile(t, it["anchor"], it["q"], card_text(cm[it["card"]]), subject) or \
                    ("names another anchor" if any(o & _tok(t) for o in [_tok(a) for a in all_anchors if a != it["anchor"]]) else "")
                rlog.append({"from": it["tile"], "to": t, "drop": why})
                if why:
                    continue
                tries += 1
                x = next(y for y in sets if y["set_id"] == it["set"])
                tmp.setdefault(it["set"], dict(x, fact_pool=[]))["fact_pool"].append(
                    {"text": lint.notation(lint.subject_fix(t, subject))[0], "peek": it["q"][:120], "type": "other", "source_quote": it["q"],
                     "source_card_id": it["card"], "level": (x["fact_pool"][0].get("level") if x["fact_pool"] else None) or x.get("level", 40), "verify": {"ok": False, "by": "pending"}, "rescued": True})
            if tmp:
                rv = tiered(subject, list(tmp.values()), all_anchors, cm, ch, rng, probe)
                for sid, y in tmp.items():
                    v = rv.get(sid, {"anchor": "unsure", "facts": {}})
                    ok = [f for i, f in enumerate(y["fact_pool"]) if v["anchor"] == "yes" and v["facts"].get(i) == "pass"
                          and f["text"] not in {k["text"] for k in kept[sid]}]
                    kept[sid] += ok[:max(0, 4 - len(kept[sid]))]
                    rescued += len(ok)
        for x in sets:
            v = verdict.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}, "by": None})
            keep = kept[x["set_id"]]
            drop = [{"text": f["text"], "why": f"checker {v['facts'].get(i, 'unsure')}: {v['why'].get(i, '')}"} for i, f in enumerate(x["fact_pool"]) if f not in keep]
            for f in keep:
                f["verify"] = {"ok": True, "by": v["by"], "at": now(), **({"rescued": True} if f.pop("rescued", False) else {})}
            d[SIDE].replace_one({"set_id": x["set_id"]}, {"set_id": x["set_id"], "chapter_id": ch, "release": REL, "quarantined_facts": drop,
                                                         "anchor_verdict": v["anchor"]}, upsert=True)
            x["fact_pool"] = keep
            for i, f in enumerate(keep):
                f["fact_id"] = f"{x['set_id']}.f{i + 1}"
            (good if len(keep) >= 2 else bad).append(x)
        # Phase 139 (REQ-13907) replaces the retired P136 NCERT-only guard: a card outside the NMC 2026 syllabus (not_in_neet) never
        # publishes; every remaining tile needs class N or B from the calibrated tile check (this round's bucket); B -> beyond_ncert tag.
        src = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [c for x in good for c in x["source_card_ids"]]}}, {"_id": 0, "id": 1, "not_in_neet": 1})}
        beyond = [x for x in good if any(src.get(c, {}).get("not_in_neet") for c in x["source_card_ids"])]
        good = [x for x in good if x not in beyond]
        if good:
            from features.match import tilecheck139
            good, unchecked = tilecheck139.gate(good, ch, model=SONNET)
            bad += unchecked
        bad += beyond
        rep = importer.import_batch(good, OWNER, db=d, batch_id=REL, reason=REL) if good else {"imported": 0, "rejected": []}
        rejected = {r["set_id"]: r.get("why") for r in rep.get("rejected") or [] if isinstance(r, dict)}
        log = _log()
        for x in good:
            if x["set_id"] not in rejected:
                (lambda L: L.append(x["set_id"]) if x["set_id"] not in L else None)(log.setdefault("pending" if PENDING else "published", []))
        if PENDING:  # round 4: imported, then held out of the packs until the hand review
            d[SETS].update_many({"set_id": {"$in": [x["set_id"] for x in good if x["set_id"] not in rejected]}, "status": "published"},
                                {"$set": {"status": "pending", "pending": {"release": REL, "at": now()}}})
        for x in bad + [x for x in good if x["set_id"] in rejected]:
            why = ("source card outside the NMC NEET 2026 syllabus" if x in beyond else x.pop("_check_why", None) or rejected.get(x["set_id"])
                   or "under 2 checked facts")
            x.update(status="quarantined", quarantine={"at": now(), "release": REL, "why": [why]})
            d[SETS].replace_one({"set_id": x["set_id"]}, x, upsert=True)
            log["quarantined"].append(x["set_id"])
        _save_log(log)
        if quarantine:
            d[SIDE].insert_one({"chapter_id": ch, "release": REL, "guard_quarantine": quarantine, "at": now()})
        ck["chunks"].append({"cards": [c["id"] for c in chunk], "written": len(raw.get("sets") or []), "mapped": len(sets),
                             "live": len(good) - len(rejected), "quarantined": len(bad) + len(rejected), "guard_drops": len(quarantine),
                             "rescue_items": len(items), "rescue_returned": len(new), "rescue_tried": tries, "rescued": rescued, "rescue_log": rlog[:24], "usd": round(spent() - u0, 4),
                             "writer": WRITER_MODEL, "set_ids": [x["set_id"] for x in good if x["set_id"] not in rejected]})
        done_cards |= {c["id"] for c in chunk}
        _ck(ch).write_text(json.dumps(ck, indent=1))
        refresh_chapter(d, ch)
        live = list(d[SETS].find({"chapter_id": ch, "status": {"$in": LIVE_ST}}, {"_id": 0}))
        if chunks_now is not None:  # Phase 136 pilot: one chunk per writer turn; the chapter is not done
            chunks_now -= 1
            if chunks_now <= 0 and len(live) < target:
                return ck
    ck.update(stage="done", live=len(live), playable=len(live) >= MIN_LIVE, at=now())
    _ck(ch).write_text(json.dumps(ck, indent=1))
    return ck


def pilot(chs: list, turns: int = 2) -> dict:
    """Phase 136 pilot (<= $4): on each chapter the writers take turns, one chunk each (Sonnet 5.5, Opus 5.5, Sonnet, Opus ...), same
    $0 guards + tiered check. Metric: live sets per $ of that chunk (writer + checkers + rescue). Opus unavailable -> Sonnet only."""
    global WRITER_MODEL
    rng, probe = random.Random(1361), {"n": 0, "miss": 0, "escalated": False}
    rows, opus_ok = [], True
    for ch in chs:
        for t in range(turns):
            for w in (SONNET, OPUS):
                if w == OPUS and not opus_ok:
                    continue
                WRITER_MODEL = w
                before = len(json.loads(_ck(ch).read_text()).get("chunks", [])) if _ck(ch).exists() else 0
                if _ck(ch).exists() and json.loads(_ck(ch).read_text()).get("stage") == "done":
                    break  # Phase 136 fix: a finished chapter wrote nothing new (the old code booked its last chunk again)
                try:
                    ck = run_chapter(ch, chapters()[ch], rng, probe, chunks_now=1, budget=None)
                except Paused as e:
                    if w == OPUS and "Emergent call failed" in str(e):
                        opus_ok = False
                        rows.append({"chapter": ch, "writer": w, "error": str(e)})
                        continue
                    raise
                if len(ck.get("chunks") or []) <= before:
                    break  # no new chunk (cards used up / target reached): nothing to book for this writer turn
                k = ck["chunks"][-1]
                rows.append({"chapter": ch, "writer": w, "turn": t, **{x: k.get(x) for x in ("written", "mapped", "live", "quarantined", "guard_drops", "usd", "set_ids")}})
                if spent() > 4.0 + _cal_usd():
                    raise Paused("pilot budget")
    WRITER_MODEL = SONNET
    agg = {}
    for w in (SONNET, OPUS):
        r = [x for x in rows if x["writer"] == w and "usd" in x]
        usd, lv = sum(x["usd"] or 0 for x in r), sum(x["live"] or 0 for x in r)
        agg[w] = {"chunks": len(r), "written": sum(x["written"] or 0 for x in r), "live": lv, "usd": round(usd, 4), "live_per_usd": round(lv / usd, 2) if usd else None}
    out = {"rows": rows, "by_writer": agg, "opus_available": opus_ok}
    (WORK / "pilot_r3.json").write_text(json.dumps(out, indent=1))
    return out


def _cal_usd() -> float:
    return float(sum(r["usd"] for r in db()[SPEND].find({"bucket": BUCKET, "tag": {"$regex": "^calibrate"}}, {"usd": 1})))


def approve_bar() -> dict:
    """root's decision (b): re-score the stored try-2 calibration against BAR (no new model call) and record the approval"""
    p = WORK / f"calibration_r3_{HAIKU}.json"
    res = json.loads(p.read_text())
    for k in ("first_pass", "tiered", "pipeline"):
        r = res[k]
        r["pass"] = r["caught_pct"] >= BAR["caught"] and r["caught"].get("two_fit", 0) >= 0.9 * r["n"].get("two_fit", 10) and r["good_flagged_pct"] <= BAR["good_flagged"]
    res.update(pass_=res["pipeline"]["pass"], bar=BAR, bar_approved="root 29 Dec, decision (b)")
    res["pass"] = res.pop("pass_")
    p.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    status(state="calibrated" if res["pass"] else "calibration_failed", calibration={"bar": BAR, "pipeline": {x: res["pipeline"][x] for x in ("caught_pct", "good_flagged_pct", "pass")}, "pass": res["pass"]})
    return {"pass": res["pass"], "pipeline": res["pipeline"]["caught_pct"], "good_flagged": res["pipeline"]["good_flagged_pct"]}


def recheck_sol(batch: int = 6) -> dict:
    """Owner order: round-2 sets written before the switch (live mf-neetw- sets not in the round-1 release record) stay live only if
    GPT-6.2 Sol's strict check passes them: a fact that is not "pass" is dropped, a set whose anchor is not "yes" or that keeps
    < 2 facts is quarantined (never deleted). Run once; logged in match_neet_p134b_log kind "recheck-sol"."""
    d = db()
    if d[SIDE].find_one({"kind": "recheck-sol"}):
        return {"skipped": "already run"}
    r1 = set(json.loads((WORK / "r1_published.json").read_text()))  # round 1's 222 live sets at the 2a915be7 close (from git)
    todo = [x for x in d[SETS].find({"set_id": {"$regex": "^mf-neetw-"}, "status": "published"}, {"_id": 0}) if x["set_id"] not in r1]
    by: dict = {}
    for x in todo:
        by.setdefault(x["chapter_id"], []).append(x)
    log, now_ = [], now()
    for ch, sets in sorted(by.items()):
        anchors = [x["anchor"]["text"] for x in d[SETS].find({"chapter_id": ch, "status": "published"}, {"anchor.text": 1})]
        cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [x["source_card_ids"][0] for x in sets]}}, {"_id": 0})}
        for j in range(0, len(sets), batch):
            part = sets[j:j + batch]
            v = judge(SONNET, sets[0]["subject"], part, anchors, cm, f"recheck-sol:{ch}")
            for x in part:
                r = v.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}})
                keep = [f for i, f in enumerate(x["fact_pool"]) if r["facts"].get(i) == "pass"]
                if r["anchor"] != "yes" or len(keep) < 2:
                    why = "anchor not confirmed" if r["anchor"] != "yes" else "under 2 facts pass the Sol strict check"
                    d[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"status": "quarantined", "quarantine": {"at": now_, "release": REL, "why": [f"recheck-sol: {why}"]}}})
                    log.append({"set_id": x["set_id"], "action": "quarantine", "why": why, "detail": {str(k): v for k, v in (r.get("why") or {}).items()}})
                elif len(keep) < len(x["fact_pool"]):
                    d[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"fact_pool": keep}})
                    log.append({"set_id": x["set_id"], "action": "drop facts", "dropped": [f["text"] for f in x["fact_pool"] if f not in keep]})
                else:
                    log.append({"set_id": x["set_id"], "action": "keep"})
        refresh_chapter(d, ch)
    d[SIDE].insert_one({"kind": "recheck-sol", "at": now_, "log": log})
    _record_quarantine([x["set_id"] for x in log if x["action"] == "quarantine"])
    from collections import Counter
    return {"checked": len(todo), **Counter(x["action"] for x in log)}


def _record_quarantine(ids: list) -> int:
    """the release record (integrity118 reads it): recheck-sol's quarantined sets leave "published" for "quarantined"."""
    log, ids = _log(), set(ids)
    moved = len(ids & set(log["published"]))
    log["published"] = [x for x in log["published"] if x not in ids]
    log["quarantined"] = sorted(set(log["quarantined"]) | ids)
    _save_log(log)
    return moved


def recheck_sol_log() -> dict:
    """The 30 Dec recheck-sol run applied its quarantines but crashed writing its summary (Sol's per-fact "why" had int keys, which
    Mongo rejects). Rebuild that summary entry from what each set stored; no model calls. Per-tile drop texts were never saved."""
    d = db()
    q = list(d[SETS].find({"quarantine.why": {"$regex": "^recheck-sol"}}, {"_id": 0, "set_id": 1, "chapter_id": 1, "quarantine": 1}))
    moved = _record_quarantine([x["set_id"] for x in q])
    if d[SIDE].find_one({"kind": "recheck-sol"}):
        return {"skipped": "already logged", "release_record_moved": moved}
    r1 = set(json.loads((WORK / "r1_published.json").read_text()))
    live = [x for x in d[SETS].find({"set_id": {"$regex": "^mf-neetw-"}, "status": "published"}, {"_id": 0, "set_id": 1, "chapter_id": 1})
            if x["set_id"] not in r1]
    log = [{"set_id": x["set_id"], "chapter_id": x["chapter_id"], "action": "quarantine", "why": x["quarantine"]["why"][0].removeprefix("recheck-sol: ")} for x in q]
    log += [{"set_id": x["set_id"], "chapter_id": x["chapter_id"], "action": "kept live"} for x in live]
    at = min((x["quarantine"]["at"] for x in q), default=now())
    d[SIDE].insert_one({"kind": "recheck-sol", "at": at, "rebuilt_at": now(), "rebuilt_from": "stored per-set quarantine reasons (summary write crashed)",
                        "note": "per-tile drop texts were not saved before the crash", "log": log})
    from collections import Counter
    return {"checked": len(log), **Counter(x["action"] for x in log)}


def chapter_order() -> list:
    """Phase 136 REQ-13607 (most playable chapters per $), recomputed by every run1 process:
    (1) chapters at 5-8 live sets (to >= 10); (2) Botany / Zoology chapters at 0-4 while that subject has < 6 playable, most live first;
    (3) the rest, nearest to playable first. Physics 11 goes last in (3): it is at 0 only because no round ever reached it (13 of 14
    chapters never written; 39-151 clear-anchor cards each), not for a card problem. Chapters already at >= 9 are skipped by run()."""
    from collections import Counter
    live = Counter(x["chapter_id"] for x in db()[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"chapter_id": 1}))
    chs = chapters()
    playable = Counter(sub for ch, sub in chs.items() if live[ch] >= MIN_LIVE)
    def tier(ch, sub):  # noqa: E306
        if 5 <= live[ch] <= 8:
            return 0
        if sub in ("Botany", "Zoology") and live[ch] <= 4 and playable[sub] < 6:
            return 1
        return 3 if "-phy-11-" in ch else 2
    return sorted(chs.items(), key=lambda kv: (tier(*kv), -live[kv[0]], kv[0]))


def run(only: list | None = None, max_chunks: int = 1, limit: int | None = None) -> dict:
    cal = WORK / f"calibration_r3_{HAIKU}.json"  # round 3's own calibration (rounds 1-2 files kept)
    if not cal.exists() or not json.loads(cal.read_text()).get("pass"):
        return status(state="blocked", reason="checker not calibrated (run calibrate first)")
    rng, probe = random.Random(1346), json.loads((WORK / "probe_sol.json").read_text()) if (WORK / "probe_sol.json").exists() else {"n": 0, "miss": 0, "escalated": False}
    status(state="running", reason="")
    todo = [(ch, sub) for ch, sub in chapter_order() if not only or ch in only]
    try:
        n = 0
        for ch, subject in todo:  # depth-first: each chapter to AIM_LIVE (or its cards / CH_CAP) before the next
            if _ck(ch).exists() and json.loads(_ck(ch).read_text()).get("stage") == "done":
                continue
            if db()[SETS].count_documents({"chapter_id": ch, "status": "published"}) >= MIN_LIVE:  # round 2: playable already
                continue
            if limit is not None and n >= limit:  # run1: one chapter per process (litellm leaks threads per asyncio.run)
                return status(state="running", reason="next chapter in a fresh process", probe=probe)
            n += 1
            if CAP - RESERVE - spent() < 0.4:
                raise Paused("cap reached")
            run_chapter(ch, subject, rng, probe, budget=min(CH_CAP, CAP - RESERVE - spent()))
            (WORK / "probe_sol.json").write_text(json.dumps(probe))
            status(state="running", probe=probe)
    except Paused as e:
        (WORK / "probe_sol.json").write_text(json.dumps(probe))
        return status(state="paused", reason=str(e), probe=probe, paused=str(e))
    return status(state="done", reason="", probe=probe)


# ---------------------------------------------------------------- $0 pre-build: writer input packs + cost estimate (no model call)
def _prompt_for(ch: str, subject: str, chunk: list, anchors: list) -> str:
    meta = syllabus_chapters()[ch]
    return (WRITER.replace("{subject}", subject).replace("{chapter}", meta.get("title") or ch).replace("{class}", "12" if "-12-" in ch else "11")
            + "\n\nANCHORS ALREADY LIVE OR WRITTEN IN THIS CHAPTER (do not reuse them or near-synonyms; tiles must be false for them too):\n"
            + json.dumps(anchors, ensure_ascii=False) + "\n\nCARDS:\n" + json.dumps([card_json(c) for c in chunk], ensure_ascii=False))


def estimate(prompt_chars: int, n_cards: int) -> dict:
    """tokens ~ chars / 3.5. Writer: ~0.8 sets per card, ~170 output tokens per set (anchor, 3-4 tiles with quotes, learned line).
    Checker: Haiku sees every set in batches of 6 (prompt + the set's card ~ 2.2k tokens in, ~260 out per fact, ~3.2 facts);
    Sonnet re-judges ~45 % of sets (flags + unsure + the 15 % probe), same shape."""
    w_in, sets = prompt_chars / 3.5, 0.8 * n_cards
    w_out = min(12000, 170 * sets)
    batches = max(1, round(sets / 6))
    c_in, c_out = batches * (1500 + 6 * 700), sets * 3.2 * 90
    usd = (w_in * PRICE[SONNET][0] + w_out * PRICE[SONNET][1] + c_in * PRICE[HAIKU][0] + c_out * PRICE[HAIKU][1]
           + 0.45 * (c_in * PRICE[SONNET][0] + c_out * PRICE[SONNET][1])) / 1e6
    return {"writer_in": round(w_in), "writer_out": round(w_out), "check_in": round(c_in), "check_out": round(c_out), "usd": round(usd, 4)}


def packs() -> dict:
    """for every NEET chapter: the verified cards in writer order, <= 40 per chunk, the anchor seed list (live anchors + card titles),
    the exact first-chunk prompt size and a token/$ estimate. Writes work/packs/<chapter>.json and the totals into status.json."""
    d, out = db(), {}
    (WORK / "packs").mkdir(parents=True, exist_ok=True)
    for ch, subject in sorted(chapters().items()):
        cs = breadth_order(cards(d, ch))
        live = sorted({x["anchor"]["text"] for x in d[SETS].find({"chapter_id": ch, "status": "published"}, {"anchor": 1})})
        seeds = sorted({t for c in cs if (t := short_term(c.get("title") or "")) and _fits(t, 28) and not anchor_fault(t, "")})
        chunks = [cs[i:i + CHUNK] for i in range(0, len(cs), CHUNK)]
        est = [estimate(len(_prompt_for(ch, subject, k, live)), len(k)) for k in chunks]
        sub = lambda k: sorted({c.get("subtopic_id") or "" for c in k})
        rec = {"chapter_id": ch, "subject": subject, "cards": len(cs), "subtopics": len(sub(cs)),
               "first_chunk_subtopics": len(sub(chunks[0])) if chunks else 0,
               "first_chunk_clear_anchor": sum(map(clear_anchor, chunks[0])) if chunks else 0, "live_anchors": live, "anchor_seeds": seeds,
               "chunks": [[c["id"] for c in k] for k in chunks], "estimate": est, "first_chunk_usd": est[0]["usd"] if est else 0.0,
               "all_chunks_usd": round(sum(e["usd"] for e in est), 4)}
        (WORK / "packs" / f"{ch}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
        out[ch] = rec
    tot = {"chapters": len(out), "cards": sum(r["cards"] for r in out.values()), "chunks": sum(len(r["chunks"]) for r in out.values()),
           "subtopics": sum(r["subtopics"] for r in out.values()), "first_chunk_subtopics": sum(r["first_chunk_subtopics"] for r in out.values()),
           "first_chunk_cards": sum(len(r["chunks"][0]) for r in out.values() if r["chunks"]),
           "first_chunk_clear_anchor": sum(r["first_chunk_clear_anchor"] for r in out.values()),
           "first_chunk_per_chapter_usd": round(sum(r["first_chunk_usd"] for r in out.values()), 2),
           "all_chunks_usd": round(sum(r["all_chunks_usd"] for r in out.values()), 2), "at": now(),
           "note": "estimate only, no model called; round 1 = run() writes chunk 1 (breadth sample) per chapter (max_chunks=1)"}
    status(estimate=tot)
    return tot


# ---------------------------------------------------------------- release, coverage, CLI
def _flip(to: str, frm: str) -> int:
    d, log = db(), _log()
    n = d[SETS].update_many({"set_id": {"$in": log["published"]}, "status": frm}, {"$set": {"status": to}}).modified_count
    for ch in {x["chapter_id"] for x in d[SETS].find({"set_id": {"$in": log["published"]}}, {"chapter_id": 1})}:
        refresh_chapter(d, ch)
    return n


def coverage() -> str:
    from features.match.neet134 import coverage as cov
    return cov(WORK.parent / "coverage.md", "134b")


if __name__ == "__main__":
    a = sys.argv[1:] or ["status"]
    f = {"status": lambda: status(), "packs": packs, "approve_bar": approve_bar, "calibrate": lambda: calibrate(a[1] if len(a) > 1 else HAIKU), "run": lambda: run(a[1:] or None), "recheck_sol": recheck_sol, "recheck_sol_log": recheck_sol_log, "run1": lambda: run(None, limit=1), "pilot": lambda: pilot(a[1:]),
         "revert": lambda: _flip("retired", "published"), "reapply": lambda: _flip("published", "retired"), "coverage": coverage}[a[0]]
    print(json.dumps(f(), default=str))
