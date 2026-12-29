"""Phase 134b: the NEET Match writer on the owner's Anthropic key (portal OFF). Root's prompts: memory/product/phase134b/writer_prompt.md.
Anthropic only (provider.anthropic_text, never Emergent); its own ledger (tokens x list price, hard cap $40, collection p134b_spend);
status file work/status.json. Per chapter, checkpointed in work/ch/<chapter>.json:
  write (Sonnet, <= 40 cards per call, the chapter's full anchor list) -> map to set_schema_v1 (mf-neetw-<card> on neet-<chapter>)
  -> $0 guards (P134 guard2 tile/anchor rules, invisible chars, verbatim source_quote in the card, giveaway, names-another-anchor)
  -> checker (Haiku; Sonnet on every flag/unsure + a 15 % probe of passes; probe misses > 5 % -> Sonnet checks every pass)
  -> import (existing importer/packer, RULES_v2) as published, the rest quarantined with reasons (never deleted).
The checker is calibrated (writer_prompt.md section 3) before it judges any real set: run `calibrate` first; `run` refuses otherwise.
CLI (cd /app/backend): python -m features.match.neet134b status|calibrate|run [chapter ...]|revert|reapply|coverage"""
import asyncio
import json
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from content_build.quality import db
from features.llm import provider
from features.match import factory as v1, importer, lint
from features.match import factory2 as f2
from features.match.neet134 import INVIS, _tok, anchor_fault, cards, chapters, short_term, tile_fault
from features.match.store import CHAPTERS, SETS, refresh_chapter, syllabus_chapters

WORK = Path("/app/memory/product/phase134b/work")
REL, OWNER, BUCKET, CAP = "p134b-neet-writer", "mf", "neet-match-anthropic", 40.0
SONNET, HAIKU = "claude-sonnet-4-5-20250929", "claude-haiku-4-5-20251001"
PRICE = {SONNET: (3.0, 15.0), HAIKU: (1.0, 5.0)}  # USD per million input / output tokens (Anthropic list prices)
SPEND, SIDE = "p134b_spend", "match_neet_p134b_log"
CHUNK, PROBE, PROBE_MISS_MAX = 40, 0.15, 0.05
PROMPTS = (Path("/app/memory/product/phase134b/writer_prompt.md")).read_text()
WRITER = PROMPTS.split("## 1. WRITER")[1].split("```")[1].strip()
CHECKER = PROMPTS.split("## 2. CHECKER")[1].split("```")[1].strip()
call = provider.anthropic_text  # tests swap this for a mocked client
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
    done = sorted(f.stem for f in (WORK / "ch").glob("*.json") if json.loads(f.read_text()).get("stage") == "done") if (WORK / "ch").exists() else []
    st.update(spent=spent(), cap=CAP, chapters_done=len(done), chapters_total=len(chapters()), emergent_usd=0.0, updated_at=now())
    st["line"] = f"{st['state']}: ${st['spent']:.2f} / ${CAP:.0f}, chapters {st['chapters_done']}/{st['chapters_total']}"
    p.write_text(json.dumps(st, indent=1))
    return st


def ask(model: str, prompt: str, max_tokens: int, tag: str) -> str:
    """one Anthropic call, booked in the P134b ledger; never falls back to Emergent"""
    if not provider.anthropic_available():
        status(state="paused", reason="Anthropic key missing (ANTHROPIC_API_KEY not set)")
        raise Paused("Anthropic key missing")
    est = (len(prompt) / 3.5 * PRICE[model][0] + max_tokens * PRICE[model][1]) / 1e6
    if spent() + est > CAP:
        status(state="paused", reason=f"cap ${CAP:.0f} reached")
        raise Paused("cap reached")
    for attempt in range(4):
        try:
            text, u = asyncio.run(call(model, "Reply with JSON only.", [provider.user_message(prompt)], max_tokens, with_usage=True, temperature=0.2))
            break
        except Exception as e:  # noqa: BLE001 - classify, never fall back
            msg = provider.sanitize(str(e)).lower()
            if "credit balance" in msg or "billing" in msg or "insufficient" in msg:
                status(state="paused", reason="Anthropic credit khatam (out of credit)")
                raise Paused("out of credit") from None
            if "authentication" in msg or "invalid x-api-key" in msg or "401" in msg:
                status(state="paused", reason="Anthropic key invalid")
                raise Paused("key invalid") from None
            if attempt == 3:
                raise
            asyncio.run(asyncio.sleep(5 * (attempt + 1)))
    usd = (u.input_tokens * PRICE[model][0] + u.output_tokens * PRICE[model][1]) / 1e6
    db()[SPEND].insert_one({"bucket": BUCKET, "model": model, "tag": tag, "in": u.input_tokens, "out": u.output_tokens, "usd": usd, "at": now()})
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
def write_chunk(ch: str, subject: str, title: str, cls: str, chunk: list, anchors: list) -> dict:
    p = (WRITER.replace("{subject}", subject).replace("{chapter}", title).replace("{class}", cls)
         + "\n\nANCHORS ALREADY LIVE OR WRITTEN IN THIS CHAPTER (do not reuse them or near-synonyms; tiles must be false for them too):\n"
         + json.dumps(anchors, ensure_ascii=False) + "\n\nCARDS:\n" + json.dumps([card_json(c) for c in chunk], ensure_ascii=False))
    return _json(ask(SONNET, p, 12000, f"write:{ch}"))


LEVEL = {"easy": 0, "medium": 20, "hard": 40}


def to_sets(ch: str, subject: str, raw: dict, cm: dict, taken: dict, quarantine: list) -> list:
    """writer JSON -> set_schema_v1 docs via the factory's to_v1 (ambiguity across anchors), after the $0 guards"""
    out, st = [], f2_stats()
    for s in raw.get("sets") or []:
        c = cm.get(str(s.get("card_id")))
        a = INVIS.sub("", str(s.get("anchor") or "")).strip()
        why_a = "card not in this chapter's verified NEET cards" if not c else anchor_fault(a, "") or ("anchor flags" if lint.anchor_flags(a) else "") \
            or ("" if f2.tilefit.fits(a) else "anchor too long for a tile")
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
            why = (tile_fault(t, ROOT_LEAD) or ("source_quote not verbatim in the card" if not q or q not in src else "")
                   or ("giveaway: repeats the anchor's words" if ak and ak & {w for w in lint.akey(t).split() if len(w) > 3} else "")
                   or ("fact flags" if lint.fact_flags(t) else "") or ("" if f2.tilefit.fits(t) else "tile too long"))
            if why:
                quarantine.append({"card_id": c["id"], "anchor": a, "tile": t, "why": "guard tile: " + why})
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
    return (CHECKER.replace("{subject}", subject) + "\n\nOTHER ANCHORS IN THE CHAPTER:\n" + json.dumps(anchors, ensure_ascii=False)
            + "\n\nSETS:\n" + json.dumps(body, ensure_ascii=False))


KEYS = ("correct", "grounded", "only_here", "standalone", "no_giveaway")


def judge(model: str, subject: str, sets: list, anchors: list, cm: dict, tag: str) -> dict:
    """{set_id: {"anchor": yes|no|unsure, "facts": {i: "pass"|"fail"|"unsure", ...}, "why": {...}}} (missing -> unsure)"""
    raw = _json(ask(model, check_prompt(subject, sets, anchors, cm), 400 + 260 * sum(len(x["fact_pool"]) for x in sets), tag))
    out = {}
    for v in raw.get("verdicts") or []:
        if not isinstance(v, dict):
            continue
        fs, why = {}, {}
        for f in v.get("facts") or []:
            if not isinstance(f, dict) or not isinstance(f.get("i"), int):
                continue
            ans = [str(f.get(k, "unsure")).lower() for k in KEYS]
            fs[f["i"]] = "fail" if "no" in ans else "pass" if all(a == "yes" for a in ans) else "unsure"
            why[f["i"]] = str(f.get("why") or "")[:80] + (f" (also fits {f['also_fits']})" if f.get("also_fits") not in (None, "", "null") else "")
        out[str(v.get("set"))] = {"anchor": str(v.get("anchor_ok", "unsure")).lower(), "facts": fs, "why": why}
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
            final[x["set_id"]] = {"anchor": v["anchor"], "facts": hv, "why": v["why"], "by": HAIKU}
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
                final[x["set_id"]] = {"anchor": sv["anchor"], "facts": sf, "why": sv["why"], "by": SONNET}
        if probe["n"] >= 40 and probe["miss"] / probe["n"] > PROBE_MISS_MAX and not probe["escalated"]:
            probe["escalated"] = True
    return final


# ---------------------------------------------------------------- calibration (writer_prompt.md section 3)
def _seed_bank(rng: random.Random) -> list:
    """50 seeded faults (5 kinds x 10) + 50 good tiles, built from P134's live NEET sets (each checked by four passes) and their
    cards. Each item is a one-fact set judged against its chapter's live anchors."""
    d = db()
    live = list(d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))
    rng.shuffle(live)
    by: dict = {}
    for x in live:
        by.setdefault(x["chapter_id"], []).append(x)
    multi = [ch for ch, xs in by.items() if len(xs) >= 2]
    items, kinds = [], ["fragment", "two_fit", "wrong_value", "ungrounded", "giveaway"]
    frag = ["is like a light bulb", "has the same carbon count", "where it is and how it is governed", "are 'different' families",
            "the process remains adiabatic", "which happens in the dark", "can be seen under a microscope", "that forms the outer layer",
            "has two of them", "is found in most cells"]
    swap = [("increases", "decreases"), ("decreases", "increases"), ("higher", "lower"), ("lower", "higher"), ("inner", "outer"),
            ("outer", "inner"), ("more", "less"), ("positive", "negative"), ("negative", "positive"), ("maximum", "minimum")]
    good_pool = [(x, f) for x in live for f in x["fact_pool"]]
    rng.shuffle(good_pool)
    for x, f in good_pool[:50]:
        items.append({"kind": "good", "set": x, "fact": f})
    k = 0
    for kind in kinds:
        made = 0
        for x, f in good_pool[50:] + good_pool[:50]:
            if made == 10:
                break
            t = None
            if kind == "fragment":
                t = frag[made]
            elif kind == "two_fit" and x["chapter_id"] in multi:
                o = next(y for y in by[x["chapter_id"]] if y["set_id"] != x["set_id"])
                items.append({"kind": kind, "set": x, "fact": dict(o["fact_pool"][0])})
                made += 1
                continue
            elif kind == "wrong_value":
                m = re.search(r"\d+(?:\.\d+)?", f["text"])
                if m:
                    t = f["text"][:m.start()] + str(int(float(m.group(0)) * 2 + 1)) + f["text"][m.end():]
                else:
                    a, b = next(((a, b) for a, b in swap if re.search(rf"\b{a}\b", f["text"], re.I)), (None, None))
                    t = re.sub(rf"\b{a}\b", b, f["text"], count=1, flags=re.I) if a else None
            elif kind == "ungrounded":
                o = rng.choice([y for y in live if y["chapter_id"] != x["chapter_id"]])
                items.append({"kind": kind, "set": x, "fact": dict(f, text=o["fact_pool"][0]["text"])})
                made += 1
                continue
            elif kind == "giveaway":
                t = f"{x['anchor']['text']}: {f['text']}"
            if t and t != f["text"]:
                items.append({"kind": kind, "set": x, "fact": dict(f, text=t)})
                made += 1
        k += made
    return items


def calibrate(model: str = HAIKU, rs: int = 1345) -> dict:
    """the checker must catch >= 90 % of the 50 faults, >= 9/10 two-fit, and flag <= 5 % of the 50 good tiles (fail or unsure)."""
    rng, d = random.Random(rs), db()
    items = _seed_bank(rng)
    cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": list({i["set"]["source_card_ids"][0] for i in items})}}, {"_id": 0})}
    anchors_of: dict = {}
    for x in d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"anchor": 1, "chapter_id": 1}):
        anchors_of.setdefault(x["chapter_id"], []).append(x["anchor"]["text"])
    res = {"good_flagged": 0, "good": 0, "caught": {}, "n": {}}
    rows = []
    for j in range(0, len(items), 6):
        part = items[j:j + 6]
        sets = [dict(i["set"], set_id=f"cal{j + n}", fact_pool=[i["fact"]]) for n, i in enumerate(part)]
        anchors = sorted({a for i in part for a in anchors_of.get(i["set"]["chapter_id"], [])})
        v = judge(model, "NEET", sets, anchors, cm, f"calibrate:{model}")
        for n, i in enumerate(part):
            r = v.get(f"cal{j + n}", {"facts": {}}).get("facts", {}).get(0, "unsure")
            rows.append({"kind": i["kind"], "tile": i["fact"]["text"], "verdict": r})
            if i["kind"] == "good":
                res["good"] += 1
                res["good_flagged"] += r != "pass"
            else:
                res["n"][i["kind"]] = res["n"].get(i["kind"], 0) + 1
                res["caught"][i["kind"]] = res["caught"].get(i["kind"], 0) + (r != "pass")
    faults = sum(res["n"].values())
    res.update(model=model, caught_pct=round(100 * sum(res["caught"].values()) / max(1, faults), 1), faults=faults,
               good_flagged_pct=round(100 * res["good_flagged"] / max(1, res["good"]), 1), at=now())
    res["pass"] = res["caught_pct"] >= 90 and res["caught"].get("two_fit", 0) >= 9 and res["good_flagged_pct"] <= 5
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"calibration_{model}.json").write_text(json.dumps(dict(res, rows=rows), indent=1, ensure_ascii=False))
    status(state="calibrated" if res["pass"] else "calibration_failed", calibration={k: res[k] for k in ("model", "caught_pct", "caught", "good_flagged_pct", "pass")})
    return {k: v for k, v in res.items() if k != "rows"}


# ---------------------------------------------------------------- per chapter, checkpointed
def _ck(ch: str) -> Path:
    (WORK / "ch").mkdir(parents=True, exist_ok=True)
    return WORK / "ch" / f"{ch}.json"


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
    head = [c for k in keys for c in groups[k][:seat[k]]]
    rest_g = [groups[k][seat[k]:] for k in keys]
    rest = [g[i] for i in range(max((len(g) for g in rest_g), default=0)) for g in rest_g if i < len(g)]
    return head + rest


def run_chapter(ch: str, subject: str, rng: random.Random, probe: dict, max_chunks: int = 1, target: int = 12) -> dict:
    d = db()
    ck = json.loads(_ck(ch).read_text()) if _ck(ch).exists() else {"chapter_id": ch, "stage": "new", "chunks": []}
    if ck["stage"] == "done":
        return ck
    meta = syllabus_chapters()[ch]
    cs = breadth_order(cards(d, ch))  # chunk 1 = breadth sample across subtopics, clear-anchor titles first
    cm = {c["id"]: c for c in cs}
    live = list(d[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
    done_cards = {c for k in ck["chunks"] for c in k["cards"]}
    while len(ck["chunks"]) < max_chunks and len(live) < target:
        chunk = [c for c in cs if c["id"] not in done_cards and not d[SETS].find_one({"set_id": "mf-neetw-" + c["id"]}, {"_id": 1})][:CHUNK]
        if not chunk:
            break
        anchors = sorted({x["anchor"]["text"] for x in live})
        raw = write_chunk(ch, subject, meta.get("title") or ch, "12" if "-12-" in ch else "11", chunk, anchors)
        quarantine, taken = [], {lint.akey(a): "live" for a in anchors}
        sets = to_sets(ch, subject, raw, cm, taken, quarantine)
        all_anchors = sorted(set(anchors) | {x["anchor"]["text"] for x in sets})
        names_other_anchor(sets, all_anchors)
        sets = [x for x in sets if len(x["fact_pool"]) >= 2]
        verdict = tiered(subject, sets, all_anchors, cm, ch, rng, probe) if sets else {}
        good, bad = [], []
        for x in sets:
            v = verdict.get(x["set_id"], {"anchor": "unsure", "facts": {}, "why": {}, "by": None})
            keep = [f for i, f in enumerate(x["fact_pool"]) if v["anchor"] == "yes" and v["facts"].get(i) == "pass"]
            drop = [{"text": f["text"], "why": f"checker {v['facts'].get(i, 'unsure')}: {v['why'].get(i, '')}"} for i, f in enumerate(x["fact_pool"]) if f not in keep]
            for f in keep:
                f["verify"] = {"ok": True, "by": v["by"], "at": now()}
            d[SIDE].replace_one({"set_id": x["set_id"]}, {"set_id": x["set_id"], "chapter_id": ch, "release": REL, "quarantined_facts": drop,
                                                         "anchor_verdict": v["anchor"]}, upsert=True)
            x["fact_pool"] = keep
            for i, f in enumerate(keep):
                f["fact_id"] = f"{x['set_id']}.f{i + 1}"
            (good if len(keep) >= 2 else bad).append(x)
        rep = importer.import_batch(good, OWNER, db=d, batch_id=REL, reason=REL) if good else {"imported": 0, "rejected": []}
        rejected = {r["set_id"]: r.get("why") for r in rep.get("rejected") or [] if isinstance(r, dict)}
        log = _log()
        for x in good:
            if x["set_id"] not in rejected:
                log["published"].append(x["set_id"])
        for x in bad + [x for x in good if x["set_id"] in rejected]:
            x.update(status="quarantined", quarantine={"at": now(), "release": REL, "why": [rejected.get(x["set_id"]) or "under 2 checked facts"]})
            d[SETS].replace_one({"set_id": x["set_id"]}, x, upsert=True)
            log["quarantined"].append(x["set_id"])
        _save_log(log)
        if quarantine:
            d[SIDE].insert_one({"chapter_id": ch, "release": REL, "guard_quarantine": quarantine, "at": now()})
        ck["chunks"].append({"cards": [c["id"] for c in chunk], "written": len(raw.get("sets") or []), "mapped": len(sets),
                             "live": len(good) - len(rejected), "quarantined": len(bad) + len(rejected), "guard_drops": len(quarantine)})
        done_cards |= {c["id"] for c in chunk}
        _ck(ch).write_text(json.dumps(ck, indent=1))
        refresh_chapter(d, ch)
        live = list(d[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
    ck.update(stage="done", live=len(live), at=now())
    _ck(ch).write_text(json.dumps(ck, indent=1))
    return ck


def run(only: list | None = None, max_chunks: int = 1) -> dict:
    cal = WORK / f"calibration_{HAIKU}.json"
    if not cal.exists() or not json.loads(cal.read_text()).get("pass"):
        return status(state="blocked", reason="checker not calibrated (run calibrate first)")
    rng, probe = random.Random(1346), json.loads((WORK / "probe.json").read_text()) if (WORK / "probe.json").exists() else {"n": 0, "miss": 0, "escalated": False}
    status(state="running", reason="")
    try:
        for ch, subject in sorted(chapters().items()):
            if only and ch not in only:
                continue
            run_chapter(ch, subject, rng, probe, max_chunks)
            (WORK / "probe.json").write_text(json.dumps(probe))
            status(state="running", probe=probe)
    except Paused as e:
        (WORK / "probe.json").write_text(json.dumps(probe))
        return status(probe=probe, paused=str(e))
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
        seeds = sorted({t for c in cs if (t := short_term(c.get("title") or "")) and f2.tilefit.fits(t) and not anchor_fault(t, "")})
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
    f = {"status": lambda: status(), "packs": packs, "calibrate": lambda: calibrate(a[1] if len(a) > 1 else HAIKU), "run": lambda: run(a[1:] or None),
         "revert": lambda: _flip("retired", "published"), "reapply": lambda: _flip("published", "retired"), "coverage": coverage}[a[0]]
    print(json.dumps(f(), default=str))
