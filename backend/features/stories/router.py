"""Phase 34a: the Stories read API (public, the same for every student).
GET /api/stories/rings?exam=JEE   → the rings that have content: [{id, exam, subject, class, count, version}]
GET /api/stories/ring/{id}        → the newest version's slides (formulas as SVG links, light + navy)
GET /api/stories/svg/{name}       → a pre-rendered formula, cached for a year (names are content hashes)
GET/POST /api/stories/seen/me     → the slides this student has read, per ring (account; a guest's own, merged once)"""
import re
import time
from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response

from core.db import get_db
from features.accounts.merge import register
from features.rapid.router import player
from features.stories import svg

router = APIRouter(prefix="/stories", tags=["stories"])
SVG_URL = "/api/stories/svg/"
_svg_cache: dict = {}


def _slide(s: dict) -> dict:
    out = {k: s[k] for k in ("id", "kind", "title", "text", "note", "chapter", "chapter_id", "source", "latex", "card_id", "card_chapter", "asked_in", "beyond_ncert") if s.get(k) is not None}
    if s.get("svg"):
        out["svg"] = {look: {"url": SVG_URL + v["name"], "width": svg.ex(v["width"]), "height": svg.ex(v["height"])} for look, v in s["svg"].items()}
    return out


_RINGS: dict = {}  # P118 REQ-11802/11804: exam -> (monotonic time, answer)
RINGS_TTL_S = 60


@router.get("/rings")
async def rings(exam: str | None = Query(None, pattern="^(JEE|NEET)$")):
    # P118: Home calls this on every open and the database had to read all 64 full rings (every slide) to count slides,
    # the heaviest read in the launch mix. Rings change only on a content release, so each worker keeps the answer 60 s,
    # and keeps serving the last one if Mongo is unreachable.
    from core.overload import DB_DOWN
    hit = _RINGS.get(exam)
    if hit and time.monotonic() - hit[0] < RINGS_TTL_S:
        return hit[1]
    try:
        out = await _rings_db(exam)
    except DB_DOWN:
        if hit:
            return hit[1]
        raise
    _RINGS[exam] = (time.monotonic(), out)
    return out


async def _rings_db(exam: str | None) -> dict:
    m = {"exam": exam} if exam else {}
    # Phase 102 part 2 (P3): the database counts the slides; it used to send every ring's every slide to be counted here
    rows = await get_db().story_rings.aggregate([{"$match": m}, {"$sort": {"version": -1}},
                                                 {"$group": {"_id": "$id", "exam": {"$first": "$exam"}, "subject": {"$first": "$subject"},
                                                             "class": {"$first": "$class"}, "count": {"$first": {"$size": "$slides"}},
                                                             "version": {"$first": "$version"}}}]).to_list(None)
    out = [{"id": r["_id"], "exam": r["exam"], "subject": r["subject"], "class": r["class"], "count": r["count"], "version": r["version"]} for r in rows]
    return {"rings": sorted(out, key=lambda r: r["id"])}


@router.get("/ring/{rid}")
async def ring(rid: str):
    if not re.fullmatch(r"(jee|neet)-[a-z]+-1[12]", rid):
        raise HTTPException(404, "No such story")
    d = await get_db().story_rings.find_one({"id": rid}, sort=[("version", -1)], projection={"_id": 0})
    if not d:
        raise HTTPException(404, "Story jald aa rahi hai")
    return {"id": d["id"], "exam": d["exam"], "subject": d["subject"], "class": d["class"], "version": d["version"],
            "slides": [_slide(s) for s in d["slides"]]}


@router.get("/svg/{name}")
async def formula(name: str):
    if not re.fullmatch(r"[0-9a-f]{24}\.svg", name):
        raise HTTPException(404, "No such formula")
    data = _svg_cache.get(name)
    if data is None:
        # Phase 102 part 2 (P4): object storage timed out in production (186 failures in 24 h). Each formula (2-5 KB,
        # named by its content hash) is now also kept in Mongo after its first fetch, so a storage outage only hurts a
        # formula never served before; the storage call is bounded (svg.get) and a failure is a quick 503 the app retries.
        db = get_db()
        doc = await db.story_svg_cache.find_one({"_id": name}, {"data": 1})
        if doc:
            data = bytes(doc["data"])
        else:
            if not await db.story_rings.find_one({"$or": [{"slides.svg.light.name": name}, {"slides.svg.navy.name": name}]}, {"_id": 1}):
                raise HTTPException(404, "No such formula")
            try:
                data = await run_in_threadpool(svg.get, name)
            except Exception:
                raise HTTPException(503, "Formula storage is slow, try again", headers={"Retry-After": "2", "Cache-Control": "no-store"})
            await db.story_svg_cache.update_one({"_id": name}, {"$set": {"data": data}}, upsert=True)
        if len(_svg_cache) < 2000:
            _svg_cache[name] = data
    return Response(data, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=31536000, immutable"})


# ---------- 34b: read slides (seen state), on the account; a guest's own until sign-up merges it once ----------
SEEN = "story_seen"
RING = r"^(jee-(physics|chemistry|maths)|neet-(physics|chemistry|botany|zoology))-1[12]$"
SLIDE_ID = r"^[a-z0-9][a-z0-9-]{1,63}$"
PER_RING = 600


class SeenIn(BaseModel):
    ring: str = Field(pattern=RING)
    ids: list[str] = Field(min_length=1, max_length=PER_RING)


@router.get("/seen/me")
async def get_seen(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    d = await get_db()[SEEN].find_one({"_id": await player(authorization, x_guest_id)}) or {}
    return {"read": await _via_alias(d.get("read") or {})}


async def _via_alias(read: dict) -> dict:
    """Phase 66 (REQ-6607): a slide is a Wit Card; a read slide whose card was retired counts as its keeper's (alias_of)."""
    ids = {i for v in read.values() for i in v if i.startswith("wc-")}
    if not ids:
        return read
    amap = {c["id"]: c["alias_of"] async for c in get_db().witcards.find({"id": {"$in": sorted(ids)}, "alias_of": {"$exists": True}}, {"_id": 0, "id": 1, "alias_of": 1})}
    return {k: sorted({amap.get(i, i) for i in v}) for k, v in read.items()} if amap else read


@router.post("/seen/me")
async def post_seen(body: SeenIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid, db = await player(authorization, x_guest_id), get_db()
    ids = sorted({i for i in body.ids if re.fullmatch(SLIDE_ID, i)})
    if not ids:
        raise HTTPException(422, "No slide ids")
    await db[SEEN].update_one({"_id": uid}, {"$addToSet": {f"read.{body.ring}": {"$each": ids}}}, upsert=True)
    d = await db[SEEN].find_one({"_id": uid}) or {}
    return {"read": await _via_alias(d.get("read") or {})}


async def merge_seen(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's read slides join the account's (a union)."""
    g = await db[SEEN].find_one({"_id": f"g:{guest_id}"})
    rings = {k: v for k, v in ((g or {}).get("read") or {}).items() if re.fullmatch(RING, k) and v}
    if not rings:
        return {"story_seen": "none"}
    await db[SEEN].update_one({"_id": f"a:{account['_id']}"}, {"$addToSet": {f"read.{k}": {"$each": v} for k, v in rings.items()}}, upsert=True)
    return {"story_seen": "merged", "rings": len(rings)}


register("story_seen", merge_seen)
