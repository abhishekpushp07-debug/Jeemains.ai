"""Phase 34a: the Stories read API (public, the same for every student).
GET /api/stories/rings?exam=JEE   → the rings that have content: [{id, exam, subject, class, count, version}]
GET /api/stories/ring/{id}        → the newest version's slides (formulas as SVG links, light + navy)
GET /api/stories/svg/{name}       → a pre-rendered formula, cached for a year (names are content hashes)
GET/POST /api/stories/seen/me     → the slides this student has read, per ring (account; a guest's own, merged once)"""
import re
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
    out = {k: s[k] for k in ("id", "kind", "title", "text", "note", "chapter", "chapter_id", "source", "latex") if s.get(k) is not None}
    if s.get("svg"):
        out["svg"] = {look: {"url": SVG_URL + v["name"], "width": svg.ex(v["width"]), "height": svg.ex(v["height"])} for look, v in s["svg"].items()}
    return out


@router.get("/rings")
async def rings(exam: str | None = Query(None, pattern="^(JEE|NEET)$")):
    m = {"exam": exam} if exam else {}
    rows = await get_db().story_rings.aggregate([{"$match": m}, {"$sort": {"version": -1}},
                                                 {"$group": {"_id": "$id", "d": {"$first": "$$ROOT"}}}]).to_list(None)
    out = [{"id": r["d"]["id"], "exam": r["d"]["exam"], "subject": r["d"]["subject"], "class": r["d"]["class"],
            "count": len(r["d"]["slides"]), "version": r["d"]["version"]} for r in rows]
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
        if not await get_db().story_rings.find_one({"$or": [{"slides.svg.light.name": name}, {"slides.svg.navy.name": name}]}, {"_id": 1}):
            raise HTTPException(404, "No such formula")
        data = await run_in_threadpool(svg.get, name)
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
    return {"read": d.get("read") or {}}


@router.post("/seen/me")
async def post_seen(body: SeenIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid, db = await player(authorization, x_guest_id), get_db()
    ids = sorted({i for i in body.ids if re.fullmatch(SLIDE_ID, i)})
    if not ids:
        raise HTTPException(422, "No slide ids")
    await db[SEEN].update_one({"_id": uid}, {"$addToSet": {f"read.{body.ring}": {"$each": ids}}}, upsert=True)
    d = await db[SEEN].find_one({"_id": uid}) or {}
    return {"read": d.get("read") or {}}


async def merge_seen(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's read slides join the account's (a union)."""
    g = await db[SEEN].find_one({"_id": f"g:{guest_id}"})
    rings = {k: v for k, v in ((g or {}).get("read") or {}).items() if re.fullmatch(RING, k) and v}
    if not rings:
        return {"story_seen": "none"}
    await db[SEEN].update_one({"_id": f"a:{account['_id']}"}, {"$addToSet": {f"read.{k}": {"$each": v} for k, v in rings.items()}}, upsert=True)
    return {"story_seen": "merged", "rings": len(rings)}


register("story_seen", merge_seen)
