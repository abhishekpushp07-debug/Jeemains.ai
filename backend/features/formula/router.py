"""Phase 142 (REQ-14201..14218): chapter-wise Formula, read-only, $0 (no AI).

GET /api/formula/chapters?exam=JEE|NEET -> {exam, chapters: {chapter_id: {formulas: N, facts: M}}} (a chapter with no live card is absent = "Soon")
GET /api/formula/chapter/{chapter_id}    -> {chapter_id, name, exam, topics: [{key, title, section, items}], facts: [items], glyphs}

A formula item is a live Wit Card of the chapter (links the chapter, not hidden, not an alias, the exam's card, NEET: not
`not_in_neet`, not held back by the story hide-list) with a checked `formula` (pre-rendered `formula_svg`, never raw LaTeX),
one per distinct formula (REQ-14209: the first in section order wins). Topics are the chapter's NCERT subtopics in section
order. Zaroori facts: up to 20 of the other live cards that have a gist, "Asked in" first, then the most starred, shown in
section order. Every text field is the card's own verified field, verbatim (title, gist). Built in memory per chapter and
kept until a card's hash / the hide-list / the stars change (ETag, public max-age=120, as /api/witcards/chapter)."""
import hashlib
import json
import re
import time
from collections import Counter
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse, Response

from core.db import get_db
from features.content.service import chapter_index
from features.stories import hidelist
from features.witcards.importer import _blocked, _is_blocked

router = APIRouter(tags=["formula"])
DATA = Path(__file__).resolve().parents[2] / "data" / "formula"
_files: dict = {}


def reviewed(name: str) -> dict:
    """Phase 143: the hand-reviewed lists (weak_formulas, chapter_kind, top_facts, thumbs), re-read when the file changes"""
    f = DATA / f"{name}.json"
    m = f.stat().st_mtime if f.exists() else 0
    if _files.get(name, (None,))[0] != m:
        _files[name] = (m, json.loads(f.read_text()) if f.exists() else {})
    return _files[name][1]


def weak() -> dict:
    return reviewed("weak_formulas").get("cards", {})


def kind_of(cid: str) -> str:
    return (reviewed("chapter_kind").get("chapters", {}).get(cid) or {}).get("kind", "formula")


def curated(cid: str) -> dict:
    return reviewed("top_facts").get("chapters", {}).get(cid) or {"facts": [], "must_know": []}
FACTS_MAX = 20
STARS_SECONDS = 600
_stars: dict = {"at": 0.0, "value": Counter(), "sig": ""}
_cache: dict = {}
FIELDS = {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "formula_svg": 1, "glyphs": 1, "asked_in": 1, "beyond_ncert": 1,
          "source_line": 1, "subtopic_id": 1, "subtopic_for": 1, "exams": 1, "not_in_neet": 1, "hash": 1, "figure": 1}


def fkey(f: str) -> str:
    """one formula, however it is spaced or braced"""
    return re.sub(r"\\[,;:!]|\s+|\\left|\\right", "", f or "")


async def stars() -> tuple[Counter, str]:
    now = time.monotonic()
    if now - _stars["at"] > STARS_SECONDS:
        c = Counter()
        async for m in get_db()["witcard_marks"].find({}, {"_id": 0, "fav_cards": 1}):
            c.update(m.get("fav_cards") or [])
        _stars.update(at=now, value=c, sig=hashlib.sha1(json.dumps(sorted(c.items())).encode()).hexdigest()[:12])
    return _stars["value"], _stars["sig"]


def asked_label(c: dict) -> Optional[str]:
    labs = [a.get("label") for a in (c.get("asked_in") or []) if a.get("label")]
    if not labs:
        return None
    yr = lambda s: max([int(y) for y in re.findall(r"(?:19|20)\d\d", s)] or [0])  # noqa: E731
    return "Asked in " + sorted(labs, key=lambda s: (-yr(s), s))[0]


def live_query(ch: dict) -> dict:
    q = {"links": ch["id"], "hidden": {"$ne": True}, "alias_of": {"$exists": False}, "exams": ch["exam"]}
    if ch["exam"] == "NEET":
        q["not_in_neet"] = {"$ne": True}
    return q


async def held_back(db, exam: str) -> dict:
    """card_id -> hide docs of the exam's story rings (the hide-list a content decision wrote)"""
    out: dict = {}
    async for h in db[hidelist.COL].find({"ring": {"$regex": f"^{exam.lower()}-"}}, {"_id": 0}):
        out.setdefault(h["card_id"], []).append(h)
    return out


def is_held(c: dict, held: dict) -> bool:
    h = hidelist.text_hash(str(c.get("title") or "").strip(), str(c.get("gist") or "").strip(), str(c.get("formula") or "").strip() or None)
    return any(hidelist.keep_out(e, h) for e in held.get(c["id"], []))


def thumb_ok(c: dict, chapter_id: str | None) -> bool:
    """iteration_156: explicit hand-approved allow-list per chapter (data/formula/thumbs.json): a real diagram, structure or photo
    that shows THAT fact, each picture at most once per chapter; never a weak formula card"""
    if not chapter_id or c["id"] in weak():
        return False
    return c["id"] in _approved(chapter_id)


def _approved(chapter_id: str) -> set:
    t = reviewed("thumbs")
    if t.get("_sets") is None:
        t["_sets"] = {k: set(v) for k, v in (t.get("approved") or {}).items()}
    return t["_sets"].get(chapter_id, set())


def item(c: dict, sec: str, chapter_id: str | None = None) -> dict:
    x = {"id": c["id"], "title": c.get("title") or "", "gist": c.get("gist") or "", "sec": sec}
    if c.get("formula_svg"):
        x["svg"] = c["formula_svg"]
    a = asked_label(c)
    if a:
        x["asked_in"] = a
    if c.get("beyond_ncert"):
        x["beyond_ncert"] = True
    fig = c.get("figure") or {}
    if fig.get("key") and not c.get("_fig_blocked") and thumb_ok(c, chapter_id):
        x["figure"] = {"url": f"/api/witcards/fig/{fig['key']}", "w": fig.get("w"), "h": fig.get("h")}
    return x


def build(ch: dict, docs: list, star: Counter) -> dict:
    subs = ch["subtopics"]
    wk = weak()
    order = {t["id"].rsplit("-", 1)[1]: i for i, t in enumerate(subs)}
    key = lambda c: (c.get("subtopic_for") or {}).get(ch["id"]) or c["subtopic_id"].rsplit("-", 1)[1]  # noqa: E731
    docs = sorted(docs, key=lambda c: (order.get(key(c), 99), c["id"]))
    topics: dict = {}
    seen: set = set()
    glyphs: dict = {}
    facts = []
    for c in docs:
        k = key(c)
        f = str(c.get("formula") or "").strip()
        if f and c.get("formula_svg") and c["id"] not in wk:
            fk = fkey(f)
            if fk in seen:
                continue
            seen.add(fk)
            i = order.get(k, 99)
            t = topics.setdefault(i, {"key": k, "title": subs[i]["name"] if i < len(subs) else "More", "section": subs[i].get("section") if i < len(subs) else None, "items": []})
            t["items"].append(item(c, k))
            ids = set(re.findall(r'href="#([^"]+)"', c["formula_svg"]))
            glyphs.update({g: p for g, p in (c.get("glyphs") or {}).items() if g in ids})
        elif str(c.get("gist") or "").strip():
            facts.append((c, k))
    cur = curated(ch["id"])
    live = {c["id"]: (c, k) for c, k in facts}
    must = set(cur.get("must_know") or [])
    picked = [live[i] for i in cur.get("facts") or [] if i in live]  # rank order; hidden / retired cards drop here (REQ-14218)
    if not cur.get("facts"):  # no reviewed list (a new chapter): the Phase 142 ranking
        picked = sorted(facts, key=lambda ck: (0 if ck[0].get("asked_in") else 1, -star.get(ck[0]["id"], 0)))[:FACTS_MAX]
    picked.sort(key=lambda ck: (order.get(ck[1], 99), ck[0]["id"]))  # iteration_156: NCERT topics in section order; within a topic, card (NCERT) order so it reads like the book
    out_facts = []
    for c, k in picked:
        x = item(c, k, ch["id"])
        x.pop("svg", None)  # a fact (or a reviewed weak formula, REQ-14302) never shows a formula image
        if c["id"] in must:
            x["must_know"] = True
        out_facts.append(x)
    fact_topics = [{"key": t["id"].rsplit("-", 1)[1], "title": t["name"], "section": t.get("section")} for t in subs]
    return {"chapter_id": ch["id"], "name": ch["name"], "exam": ch["exam"], "kind": kind_of(ch["id"]), "topics": [topics[i] for i in sorted(topics)],
            "facts": out_facts, "fact_topics": fact_topics, "glyphs": glyphs}


async def chapter_payload(chapter_id: str) -> tuple[str, bytes, str]:
    db = get_db()
    ch = chapter_index()[chapter_id]
    docs = await db["witcards"].find(live_query(ch), FIELDS).to_list(None)
    held = await held_back(db, ch["exam"])
    docs = [c for c in docs if not is_held(c, held)]
    blocked = await _blocked(db)
    for c in docs:
        if c.get("figure") and _is_blocked(c["figure"], blocked):
            c["_fig_blocked"] = True
    star, ssig = await stars()
    sig = hashlib.sha256(("|".join(sorted(f"{c['id']}:{c.get('hash')}" for c in docs)) + ssig + str([(reviewed(n), _files[n][0])[1] for n in ("weak_formulas", "chapter_kind", "top_facts", "thumbs")])
                         + str(sorted(c["id"] for c in docs if c.get("_fig_blocked")))).encode()).hexdigest()[:24]
    hit = _cache.get(chapter_id)
    if not hit or hit[0] != sig:
        body = json.dumps(build(ch, docs, star), ensure_ascii=False, separators=(",", ":")).encode()
        hit = _cache[chapter_id] = (sig, body, f'W/"f142-{sig}"')
    return hit


@router.get("/formula/chapters", summary="Formula chapter chooser: per chapter, formula and Zaroori-fact counts (absent = Soon)")
async def formula_chapters(exam: str = Query("JEE", pattern="^(JEE|NEET)$"), if_none_match: Optional[str] = Header(None)):
    db = get_db()
    held = await held_back(db, exam)
    wk = weak()
    out: dict = {}
    chs = [c for c in chapter_index().values() if c["exam"] == exam]
    for ch in chs:
        n_f = set()
        live = set()
        async for c in db["witcards"].find(live_query(ch), {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "formula_svg": 1}):
            if is_held(c, held):
                continue
            f = str(c.get("formula") or "").strip()
            if f and c.get("formula_svg") and c["id"] not in wk:
                n_f.add(fkey(f))
            elif str(c.get("gist") or "").strip():
                live.add(c["id"])
        cur = curated(ch["id"])
        n_z = sum(1 for i in cur.get("facts") or [] if i in live) if cur.get("facts") else min(len(live), FACTS_MAX)
        if n_f or n_z:
            out[ch["id"]] = {"formulas": len(n_f), "facts": n_z, "kind": kind_of(ch["id"])}
    body = json.dumps({"exam": exam, "chapters": out}, separators=(",", ":")).encode()
    etag = 'W/"f142c-' + hashlib.sha256(body).hexdigest()[:24] + '"'
    headers = {"ETag": etag, "Cache-Control": "public, max-age=120"}
    if if_none_match == etag:
        return Response(status_code=304, headers=headers)
    return Response(content=body, media_type="application/json", headers=headers)


@router.get("/formula/chapter/{chapter_id}", summary="One chapter's Formula page: every live de-duplicated formula by topic + up to 20 Zaroori facts")
async def formula_chapter(chapter_id: str, if_none_match: Optional[str] = Header(None)):
    ch = chapter_index().get(chapter_id)
    if not ch or ch["exam"] not in ("JEE", "NEET"):
        return JSONResponse(status_code=404, content={"detail": "chapter not found"})
    _, body, etag = await chapter_payload(chapter_id)
    headers = {"ETag": etag, "Cache-Control": "public, max-age=120"}
    if if_none_match == etag:
        return Response(status_code=304, headers=headers)
    return Response(content=body, media_type="application/json", headers=headers)
