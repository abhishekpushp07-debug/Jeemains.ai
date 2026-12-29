"""Phase 4 Wit Cards: checker + idempotent
import (CLI and function), chapter payload, favourites, seen.
Import:  cd /app/backend && python -m features.witcards.importer /app/content_kit/samples/sample_phase4.json
"""
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from core.db import get_db
from features.accounts import merge as merge_registry
from features.accounts.router import current
from features.content.service import chapter_index
from features.witcards.streak import merge_streak, record_story_seen
from features.witcards.streak import router as streak_router

router = APIRouter(tags=["witcards"])
TEX = Path("/app/content_kit/tools/tex2svg.mjs")
SHAPES = {"line", "vector", "circle", "rect", "path", "arc", "angle", "label", "axes", "plot"}
TONES = {None, "ink", "accent", "muted"}
LIMITS = {"title": 70, "core": 60, "shortcut": 220, "insight": 220, "trap": 160, "example": 220}  # core in words, others in characters
# Phase 59 (REQ-1250): witcard.v2 = v1 + an optional figure and example. v1 files and cards keep working unchanged.
FORMATS = {"witcard.v1", "witcard.v2"}
FIGURE_KINDS = {"free", "ai", "diagram", "kit", "owned"}  # 17 Dec: "owned" = a web image used with credit (owner-approved; kill-switchable)  # Phase 61: "kit" = drawn by our Figure Kit from the card's spec
FIGURE_KEYS = {"key", "kind", "credit", "licence", "source_url", "source", "labels", "w", "h", "family", "spec",
               "author", "image_url", "fetched", "lane", "score", "score_total", "why", "runner_up", "site", "owner", "tier", "page", "title"}  # 17 Dec: web-lane provenance + scores  # 60: + source, labels; 61: + size; 62 (iteration 89): + Kit family
LIMITS_V3 = {"title": 70, "core": 130, "gist": 160, "shortcut": 220, "insight": 220, "trap": 180, "example": 560}  # witcard.v3 (the story slide scrolls)
REQUIRED = ("id", "exams", "chapter_id", "subtopic_id", "title", "core", "shortcut", "insight", "ncert")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def check_card(c: dict, idx: dict) -> list[str]:
    errs = [f"missing {k}" for k in REQUIRED if not c.get(k)]
    if errs:
        return errs
    if not re.fullmatch(r"[a-z0-9-]{4,60}", c["id"]):
        errs.append("bad id")
    ch = idx.get(c["chapter_id"])
    if not ch:
        return errs + ["unknown chapter_id"]
    if c["subtopic_id"] not in {t["id"] for t in ch["subtopics"]}:
        errs.append("unknown subtopic_id")
    if not set(c["exams"]) <= {"JEE", "NEET"} or ch["exam"] not in c["exams"]:
        errs.append("exams must include the chapter's exam")
    lim = LIMITS_V3 if c.get("gist") else LIMITS  # Phase 61: a v3 card (it has a gist) has a 60-130 word core
    if len(c["core"].split()) > lim["core"]:
        errs.append(f"core idea over {lim['core']} words")
    for k in ("title", "gist", "shortcut", "insight", "trap", "example"):
        if c.get(k) and len(c[k]) > lim.get(k, 10 ** 6):
            errs.append(f"{k} too long")
    if c.get("aliases") is not None and (not isinstance(c["aliases"], list) or any(not re.fullmatch(r"[a-z0-9-]{4,60}", str(a)) for a in c["aliases"])):
        errs.append("aliases must be a list of card ids")
    if re.search(r"\bPYQ|\d+\s*(times|%)\s*(in|asked)", " ".join(str(c.get(k, "")) for k in ("shortcut", "insight", "trap", "example")), re.I):
        errs.append("no PYQ counts or statistics")
    errs += check_figure(c.get("figure"))
    d = c.get("diagram")
    if d is not None:
        w, h, items = d.get("w"), d.get("h"), d.get("items")
        if not (isinstance(w, (int, float)) and isinstance(h, (int, float)) and 40 <= w <= 400 and 40 <= h <= 300 and isinstance(items, list) and 1 <= len(items) <= 40):
            errs.append("diagram size or item count out of bounds")
        else:
            for i, it in enumerate(items):
                if it.get("t") not in SHAPES or it.get("tone") not in TONES:
                    errs.append(f"diagram item {i}: shape or tone not allowed")
                nums = [v for k, v in it.items() if k in ("x", "y", "x1", "y1", "x2", "y2", "cx", "cy")]
                nums += [p for pt in it.get("pts", []) for p in pt]
                if any(not isinstance(v, (int, float)) or v < -2 or v > max(w, h) + 2 for v in nums):
                    errs.append(f"diagram item {i}: outside the plate")
                if it.get("t") == "label" and len(str(it.get("text", ""))) > 40:
                    errs.append(f"diagram item {i}: label too long")
    return errs


def check_figure(f) -> list[str]:
    """witcard.v2 figure: {key, kind: free | ai | diagram, credit, licence, source_url}. A free figure names its licence and
    source; an AI one is credited; a "diagram" one is the card's own code-drawn diagram."""
    if f is None:
        return []
    if not isinstance(f, dict) or set(f) - FIGURE_KEYS:
        return ["figure has unknown fields"]
    errs = []
    if f.get("kind") == "free" and f.get("licence") == "unknown / used with credit":
        f["kind"] = "owned"  # a web image without a free licence is an owned one, used with credit (owner, 17 Dec)
        f["credit"] = f"Image: {str(f.get('source') or 'web').split(' · ')[0]}, {f.get('source_url')}"
    if not re.fullmatch(r"[a-z0-9][a-z0-9._/-]{0,119}", str(f.get("key", ""))):
        errs.append("figure key missing or not allowed")
    if f.get("kind") not in FIGURE_KINDS:
        errs.append("figure kind must be free, ai, diagram or kit")
    if len(str(f.get("licence") or "")) > 200 or len(str(f.get("credit") or "")) > (560 if f.get("kind") == "owned" else 200) or len(str(f.get("source_url") or "")) > 500:
        errs.append("figure credit, licence or source too long")
    if f.get("source_url") and not str(f["source_url"]).startswith("https://"):
        errs.append("figure source_url must be https")
    if f.get("kind") == "free" and not (f.get("licence") and f.get("source_url") and f.get("credit")):
        errs.append("a free figure needs its credit, licence and source_url")
    if f.get("kind") == "owned" and not (f.get("credit") and f.get("source_url")):
        errs.append("an owned figure needs its credit and source_url")
    if f.get("kind") == "ai" and not f.get("credit"):
        errs.append("an AI figure needs its credit")
    labels = f.get("labels") or []
    if not isinstance(labels, list) or len(labels) > 4 or any(not isinstance(x, str) or not 0 < len(x) <= 12 for x in labels):
        errs.append("figure labels: up to 4 short strings")
    if f.get("kind") == "free" and not re.search(r"^(public domain|cc0|cc[ -]?by(-sa)?)", str(f.get("licence", "")), re.I):
        errs.append("figure licence must be PD, CC0, CC BY or CC BY-SA")
    return errs


def card_format(c: dict) -> str:
    return "witcard.v3" if c.get("gist") else "witcard.v2" if c.get("figure") or c.get("example") else "witcard.v1"


def tex_to_svg(formulas: dict) -> dict:
    if not formulas:
        return {}
    out = subprocess.run(["node", str(TEX)], input=json.dumps(formulas), capture_output=True, text=True, timeout=120)
    return json.loads(out.stdout or "{}")


_NUM = re.compile(r"-?\d+\.\d{2,}")


def shrink_svg(svg: str) -> tuple[str, dict]:
    """Q-31: lift MathJax glyph <defs> into a glyph table (shared per chapter), drop ids/metadata, round to 1 decimal.
    Returns (svg without defs, {glyph_id: path d})."""
    glyphs = {m.group(1): m.group(2) for m in re.finditer(r'<path id="MJX-\d+-(TEX-[^"]+)" d="([^"]*)"', svg)}
    svg = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    svg = re.sub(r'xlink:href="#MJX-\d+-', 'href="#', svg)
    svg = re.sub(r'\s(?:data-[\w-]+|xmlns:xlink|role|focusable|style)="[^"]*"', "", svg)
    svg = re.sub(r'\s(?:stroke-width="0"|stroke="currentColor")', "", svg)
    svg = _NUM.sub(lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), svg)
    from features.witcards.engine.glyph78 import replace_text_glyphs  # root (20 Dec): ⚥ ♂ ♀ as drawn paths, never a system font
    svg = replace_text_glyphs(svg)
    return svg, {k: _NUM.sub(lambda m: f"{float(m.group()):.1f}", d) for k, d in glyphs.items()}


class LiveWitcardsWrite(RuntimeError):
    """Root (iteration 93): raised when a test tries to write to the live witcards collection."""


def import_cards(db_sync, cards: list[dict], replacing: set | None = None) -> dict:
    """Validates every card; imports the good ones by id (idempotent); returns each failure with id and reason."""
    import os
    if os.environ.get("PYTEST_CURRENT_TEST") and not str(getattr(db_sync, "name", "")).endswith("_pytest"):
        raise LiveWitcardsWrite("tests may not import cards into the live witcards collection; use the <DB_NAME>_pytest database")
    idx = chapter_index()
    failures, good = [], []
    seen_ids, seen_titles = set(), set()
    existing = {(d["chapter_id"], _norm(d["title"])): d["id"] for d in db_sync["witcards"].find({"hidden": {"$ne": True}}, {"id": 1, "chapter_id": 1, "title": 1})}
    for c in cards:
        cid = c.get("id") or "(no id)"
        errs = check_card(c, idx)
        from features.witcards.engine.textgate99 import ovary_conflict  # root (20 Dec): textbook outranks the Lab Manual (ovary position)
        bad = [f for f in ("title", "gist", "core", "example", "insight", "trap", "shortcut") if ovary_conflict(str(c.get(f) or ""))]
        if bad:
            errs.append(f"source conflict in {', '.join(bad)}: Lab Manual Ex 11 reverses ovary position - NCERT textbook 5.6 has mustard / "
                        "china rose superior (hypogynous) and sunflower ray florets inferior (epigynous)")
        key = (c.get("chapter_id"), _norm(c.get("title", "")))
        if cid in seen_ids or key in seen_titles:
            errs.append("duplicate within the file")
        if existing.get(key) not in (None, cid) and existing[key] not in (replacing or set()):  # Phase 61: a card being retired
            errs.append(f"duplicate of existing card {existing[key]}")
        seen_ids.add(cid)
        seen_titles.add(key)
        (failures.append({"id": cid, "reasons": errs}) if errs else good.append(c))
    owner = {d["id"]: d["chapter_id"] for d in db_sync["witcards"].find({"id": {"$in": [c["id"] for c in good]}}, {"id": 1, "chapter_id": 1})}
    for c in [c for c in good if owner.get(c["id"], c["chapter_id"]) != c["chapter_id"]]:  # Phase 71: an id never changes chapter
        failures.append({"id": c["id"], "reasons": [f"id already belongs to {owner[c['id']]} - a new chapter needs its own id prefix"]})
        good.remove(c)
    svgs = tex_to_svg({c["id"]: c["formula"] for c in good if c.get("formula")})
    added = updated = 0
    ok = []
    for c in good:
        f = svgs.get(c["id"]) if c.get("formula") else None
        if f and f.get("error"):
            failures.append({"id": c["id"], "reasons": [f"LaTeX does not compile: {f['error']}"]})
            continue
        wx = float((re.search(r'width="([\d.]+)ex"', f["svg"]) or [0, 0])[1]) if f else 0
        if wx > 64:  # beyond this the formula would shrink below a readable size on a phone card
            failures.append({"id": c["id"], "reasons": [f"formula too wide ({wx:.0f}ex > 64ex): split it or shorten it"]})
            continue
        svg, glyphs = shrink_svg(f["svg"]) if f else (None, {})
        doc = {**c, "format": card_format(c), "formula_svg": svg, "glyphs": glyphs,
               "links": [c["chapter_id"]] + (["neet-" + c["chapter_id"][4:]] if c["chapter_id"].startswith("jee-") and "NEET" in c["exams"] else [])}
        doc["hash"] = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()[:16]
        r = db_sync["witcards"].update_one({"id": c["id"]}, {"$set": doc, "$setOnInsert": {"created_at": datetime.now(timezone.utc)}}, upsert=True)
        added += 1 if r.upserted_id else 0
        updated += 1 if (r.modified_count and not r.upserted_id) else 0
        ok.append(c["id"])
    return {"checked": len(cards), "imported": len(ok), "added": added, "updated": updated, "failures": failures}


# ---------- API ----------
_cache: dict = {}


_block_cache: dict = {"at": 0.0, "val": None}


async def _blocked(db) -> dict:
    """{keys, domains, sig} from `webimg_block`; re-read every 20 s so a takedown shows within seconds."""
    import time
    if _block_cache["val"] is None or time.time() - _block_cache["at"] > 20:
        rows = await db["webimg_block"].find({"active": True}, {"_id": 1, "kind": 1}).to_list(None)
        keys = {r["_id"] for r in rows if r.get("kind") == "image"}
        doms = {r["_id"] for r in rows if r.get("kind") == "domain"}
        _block_cache.update(at=time.time(), val={"keys": keys, "domains": doms, "sig": hashlib.sha256(",".join(sorted(keys | doms)).encode()).hexdigest()[:12]})
    return _block_cache["val"]


def _is_blocked(fig: dict, blocked: dict) -> bool:
    from urllib.parse import urlparse
    if fig.get("key") in blocked["keys"] or fig.get("source_url") in blocked["keys"] or fig.get("image_url") in blocked["keys"]:
        return True
    hosts = {urlparse(u).netloc.lower().removeprefix("www.") for u in (fig.get("source_url"), fig.get("image_url")) if u}
    return any(h == d or h.endswith("." + d) for h in hosts for d in blocked["domains"])


PUBLIC_FIG = ("key", "kind", "credit", "licence", "source_url", "source", "labels", "w", "h", "family", "spec", "author")


async def _chapter_payload(chapter_id: str):
    from core.overload import DB_DOWN
    try:
        return await _chapter_payload_db(chapter_id)
    except DB_DOWN:  # P118 REQ-11804: Mongo unreachable -> the last body this worker served, else the usual 503
        if chapter_id in _cache:
            return _cache[chapter_id]
        raise


async def _chapter_payload_db(chapter_id: str):
    db = get_db()
    # Phase 61: a retired card is hidden (kept, never deleted); its id lives on as an alias of the card that replaced it
    docs = await db["witcards"].find({"links": chapter_id, "hidden": {"$ne": True}}, {"_id": 0, "created_at": 0, "links": 0, "formula": 0, "format": 0, "hidden": 0,
                                                                                       "figure_history": 0, "figure_ai_retired": 0, "webimg_tried": 0, "example_prev": 0,
                                                                                       # iteration_129: audit trails stay on the server (old values, e.g. pre-fix text)
                                                                                       "text_history": 0, "numfix_prev": 0, "relabel_history": 0, "figure_prev": 0}).to_list(None)
    blocked = await _blocked(db)  # owner (17 Dec): takedown kill switch, per image and per domain, no app update needed
    order = {t["id"].rsplit("-", 1)[1]: i for i, t in enumerate(chapter_index()[chapter_id]["subtopics"])}
    docs.sort(key=lambda d: (order.get((d.get("subtopic_for") or {}).get(chapter_id) or d["subtopic_id"].rsplit("-", 1)[1], 99), d["id"]))
    glyphs: dict = {}
    for d in docs:
        d["subtopic_key"] = (d.pop("subtopic_for", None) or {}).get(chapter_id) or d["subtopic_id"].rsplit("-", 1)[1]  # P124 (d): per-chapter subtopic
        fig, prev = d.get("figure"), d.pop("figure_prev", None)
        while fig and _is_blocked(fig, blocked):  # the next-best figure (the one it replaced), else none
            fig, prev = prev, (prev or {}).get("_prev")
        # 18 Dec: only what the app shows travels (no raw third-party image URL, fetch date, scores or lane)
        d["figure"] = {k: v for k, v in fig.items() if k in PUBLIC_FIG} if fig else fig
        if not fig:
            d.pop("figure", None)
        if (d.get("figure") or {}).get("key"):  # Phase 60: v2 figure key -> the app's figure URL (long-cached)
            d["figure"]["url"] = f"/api/witcards/fig/{d['figure']['key']}"
        glyphs.update(d.pop("glyphs", None) or {})
    # 18 Dec: figures change in place (web repass, unhide) without a new card hash, so the shown figure is part of the signature
    sig = hashlib.sha256(("".join(d["hash"] + str((d.get("figure") or {}).get("key")) + str((d.get("figure") or {}).get("kind"))
                                  + str([d.get(k) for k in ("title", "gist", "core", "example", "shortcut", "insight", "trap", "asked_in")]) for d in docs) + blocked["sig"]).encode()).hexdigest()[:24]
    if _cache.get(chapter_id, (None,))[0] != sig:
        body = chapter_body(chapter_id, docs, glyphs)
        _cache[chapter_id] = (sig, body, f'W/"{sig}"')
    return _cache[chapter_id]


def chapter_body(chapter_id: str, docs: list, glyphs: dict) -> bytes:
    return json.dumps({"chapter_id": chapter_id, "cards": docs, "glyphs": glyphs}, ensure_ascii=False, separators=(",", ":")).encode()


@router.get("/witcards/chapter/{chapter_id}")
async def chapter_cards(chapter_id: str, if_none_match: Optional[str] = Header(None)):
    if chapter_id not in chapter_index():
        return JSONResponse(status_code=404, content={"detail": "chapter not found"})
    _, body, etag = await _chapter_payload(chapter_id)
    headers = {"ETag": etag, "Cache-Control": "public, max-age=120"}
    if if_none_match == etag:
        return Response(status_code=304, headers=headers)
    return Response(content=body, media_type="application/json", headers=headers)


# Root (iteration 101): read-only view of retired cards so a reviewer can judge each retirement (NEET-plus grounding, dedup).
_RETIRED_FIELDS = {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1, "ncert": 1, "source": 1, "source_line": 1,
                   "beyond_ncert": 1, "subtopic_id": 1, "hidden_reason": 1, "alias_of": 1}


@router.get("/witcards/retired")
async def retired_cards(chapter: str, reason: str = ""):
    if chapter not in chapter_index():
        return JSONResponse(status_code=404, content={"detail": "chapter not found"})
    db = get_db()
    q: dict = {"chapter_id": chapter, "hidden": True}
    if reason:
        q["hidden_reason"] = {"$regex": re.escape(reason), "$options": "i"}
    docs = await db.witcards.find(q, _RETIRED_FIELDS).sort("id", 1).to_list(2000)
    keep_ids = sorted({d["alias_of"] for d in docs if d.get("alias_of")})
    keepers = {k["id"]: k for k in await db.witcards.find({"id": {"$in": keep_ids}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "hidden": 1}).to_list(2000)}
    for d in docs:
        k = keepers.get(d.get("alias_of") or "")
        d["keeper"] = {"id": k["id"], "title": k.get("title"), "gist": k.get("gist"), "live": not k.get("hidden")} if k else None
    return {"chapter": chapter, "count": len(docs), "cards": docs}



@router.get("/witcards/fig/{key:path}")
def figure_file(key: str):
    """Phase 60 (REQ-1265): a stored figure (WebP), immutable by its content hash, so it is cached for a year."""
    from features.witcards.engine.core import FIG_PREFIX, get_blob
    if not re.fullmatch(r"[a-z0-9][a-z0-9._/-]{0,119}\.webp", key) or ".." in key:
        return JSONResponse(status_code=404, content={"detail": "not found"})
    try:
        data = _figs.get(key) or get_blob(FIG_PREFIX + key)
    except Exception:
        return JSONResponse(status_code=404, content={"detail": "not found"})
    _figs[key] = data
    while len(_figs) > 256:
        _figs.pop(next(iter(_figs)))
    return Response(content=data, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})


_figs: dict = {}


class IdsIn(BaseModel):
    ids: list[str]


@router.post("/witcards/resolve")
async def resolve_ids(body: IdsIn):
    """18 Dec: {old id: id of the live card that carries it now} for any renamed / retired ids among the given ones (guests too)."""
    ids = list(dict.fromkeys(body.ids))[:2000]
    out = {}
    async for d in get_db()["witcards"].find({"aliases": {"$in": ids}, "hidden": {"$ne": True}}, {"id": 1, "aliases": 1}):
        out.update({a: d["id"] for a in d["aliases"] if a in ids})
    return {"map": out}


_COUNTS: dict = {}
COUNTS_TTL_S = 60


@router.get("/witcards/counts")
async def counts(exam: str = ""):
    if exam not in ("JEE", "NEET"):
        return JSONResponse(status_code=400, content={"detail": "exam must be JEE or NEET"})
    hit = _COUNTS.get(exam)
    if hit and time.monotonic() - hit[0] < COUNTS_TTL_S:
        return hit[1]
    # P118 REQ-11802: the Home hot path. Match on the indexed links first (prefix regex on the multikey {links: 1} index)
    # instead of scanning every card, then keep the answer 60 s per exam (counts only move on a content release).
    pre = "^jee-" if exam == "JEE" else "^neet-"
    from core.overload import DB_DOWN
    try:
        rows = await _counts_rows(pre)
    except DB_DOWN:  # P118 REQ-11804: Mongo unreachable -> the last counts (stale is fine: they move only on a release)
        if hit:
            return hit[1]
        raise
    out = {r["_id"]: r["n"] for r in rows}
    _COUNTS[exam] = (time.monotonic(), out)
    return out


async def _counts_rows(pre: str) -> list:
    return await get_db()["witcards"].aggregate([{"$match": {"links": {"$regex": pre}, "hidden": {"$ne": True}}}, {"$project": {"_id": 0, "links": 1}},
                                                 {"$unwind": "$links"}, {"$match": {"links": {"$regex": pre}}},
                                                 {"$group": {"_id": "$links", "n": {"$sum": 1}}}]).to_list(None)


class Marks(BaseModel):
    cards: list[str] = []
    chapters: list[str] = []


class SeenIn(BaseModel):
    ids: list[str]
    story: bool = False  # Phase 34h: seen inside Chapter Stories (feeds the Story streak)


@router.get("/me/witcards")
async def my_marks(authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content={"detail": "Session ended"})
    doc = await db["witcard_marks"].find_one({"account_id": acc["_id"]}) or {}
    fav = list(doc.get("fav_cards", []))
    # 18 Dec: a star on a renamed / retired id comes back as the id of the card that carries it now (its alias), deduped
    alias = {a: d["id"] async for d in db["witcards"].find({"aliases": {"$in": fav}, "hidden": {"$ne": True}}, {"id": 1, "aliases": 1}) for a in d["aliases"]} if fav else {}
    fav = list(dict.fromkeys(alias.get(x, x) for x in fav))
    return {"fav_cards": fav, "fav_chapters": doc.get("fav_chapters", []), "seen": doc.get("seen", [])}


@router.put("/me/favourites")
async def set_favourites(body: Marks, authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content={"detail": "Session ended"})
    await db["witcard_marks"].update_one({"account_id": acc["_id"]}, {"$set": {"fav_cards": body.cards[:5000], "fav_chapters": body.chapters[:1000]}}, upsert=True)
    return {"ok": True}


@router.post("/me/seen")
async def add_seen(body: SeenIn, authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content={"detail": "Session ended"})
    ids = list(dict.fromkeys(body.ids[:500]))
    if not body.story:
        await db["witcard_marks"].update_one({"account_id": acc["_id"]}, {"$addToSet": {"seen": {"$each": ids}}}, upsert=True)
        return {"ok": True}
    # Story streak: only the ids seen for the first time count (a re-sync of the same ids counts nothing).
    prior = await db["witcard_marks"].aggregate([{"$match": {"account_id": acc["_id"]}}, {"$project": {"s": {"$setIntersection": [{"$ifNull": ["$seen", []]}, ids]}}}]).to_list(1)
    already = set(prior[0]["s"]) if prior else set()
    await db["witcard_marks"].update_one({"account_id": acc["_id"]}, {"$addToSet": {"seen": {"$each": ids}}}, upsert=True)
    return {"ok": True, "streak": await record_story_seen(db, acc["_id"], len([i for i in ids if i not in already]))}


async def merge_marks(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Merge registry plug-in (REQ-194): the guest's favourites and seen cards join the account's, once."""
    fc, fch, seen = (list(payload.get(k) or [])[:5000] for k in ("fav_cards", "fav_chapters", "seen"))
    await db["witcard_marks"].update_one({"account_id": account["_id"]}, {"$addToSet": {"fav_cards": {"$each": fc}, "fav_chapters": {"$each": fch}, "seen": {"$each": seen}}}, upsert=True)
    return {"fav_cards": len(fc), "fav_chapters": len(fch), "seen": len(seen)}


merge_registry.register("witcards", merge_marks)
merge_registry.register("story_streak", merge_streak)
router.include_router(streak_router)


if __name__ == "__main__":
    from pymongo import MongoClient

    from core.config import DB_NAME, MONGO_URL
    if not str(DB_NAME).endswith("_pytest"):  # root (iteration 98): live Wit Cards content is written only in the preview
        from features.witcards.engine.supervised import require_preview
        require_preview("the Wit Cards importer")
    sdb = MongoClient(MONGO_URL)[DB_NAME]
    sdb["witcards"].create_index("id", unique=True)
    sdb["witcards"].create_index("links")
    sdb["witcard_marks"].create_index("account_id", unique=True)
    data = json.loads(Path(sys.argv[1]).read_text())
    if data.get("format") not in FORMATS:
        sys.exit("file format must be witcard.v1 or witcard.v2")
    print(json.dumps(import_cards(sdb, data["cards"]), indent=1))
