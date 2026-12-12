"""Phase 31 (REQ-804): the Colleges read API, isolated from the rest of the app (nothing else imports it).
GET /api/colleges/index  a tiny search index of every college (ETag + cache; 304 on a repeat).
GET /api/colleges/{id}   one college: its base row and all 10 sections with their status ("published" / "coming soon"),
                         sources and last update. Cut offs always come from our Rank data where we have it; COMEDK
                         colleges get their official fees from our data when the owner's file has none."""
import base64
import hashlib
import io
import json
import re
from collections import Counter
from functools import lru_cache

import time
from typing import Optional

from fastapi import APIRouter, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field
from fastapi.concurrency import run_in_threadpool
from PIL import Image

from core.db import get_db
from features.colleges.base import TYPES
from features.colleges.check import SECTIONS
from features.colleges.cutoffs import comedk_fees, cutoffs
from features.colleges.importer import COLLEGES, SECTIONS_COLL
from features.accounts.merge import register
from features.colleges import storage
from features.rapid.router import player
from features.colleges.pictures import IMAGES

router = APIRouter(prefix="/colleges", tags=["colleges"])
HEAD = {"_id": 0, "id": 1, "name": 1, "short": 1, "city": 1, "state": 1, "type": 1, "exams": 1}


IMG = "/api/colleges/img/"
YEAR = 31536000  # picture keys never change: cache them for a year (immutable)

# ---------- Phase 32 search: short forms students type (built with the index; tiny: a few letters per college) ----------
_STOP = {"of", "and", "the", "for", "in", "at"}
ALIASES = {  # well-known forms: each belongs to that college only (initials alone would be shared, e.g. IIT Bhilai "iitb")
    "iit-bombay": ["iitb"], "iit-delhi": ["iitd"], "iit-madras": ["iitm"], "iit-kanpur": ["iitk"], "iit-kharagpur": ["iitkgp"],
    "iit-roorkee": ["iitr"], "iit-guwahati": ["iitg"], "iit-hyderabad": ["iith"], "iit-gandhinagar": ["iitgn"], "iit-ropar": ["iitrpr"],
    "iit-bhu-varanasi": ["iitbhu", "bhu"], "iit-ism-dhanbad": ["iitism", "ism"], "nit-trichy": ["nitt"], "nit-warangal": ["nitw"],
    "nit-calicut": ["nitc"], "nit-rourkela": ["nitr"], "nit-surathkal": ["nitk"], "iiit-allahabad": ["iiita"], "iiit-delhi": ["iiitd"],
    "mnnit-allahabad": ["mnnit"], "mnit-jaipur": ["mnit"], "vnit-nagpur": ["vnit"], "bits-pilani": ["bits"],
}
_KNOWN = {a for v in ALIASES.values() for a in v}
_GENERIC = {"iit", "nit", "iiit", "gfti", "bits"}  # a bare type would put one college on top of all its kind


def initials(s: str) -> str:
    """"R V College of Engineering" → "rvce", "BMS College of Engineering-Basavanagudi, Bengaluru" → "bmsce",
    "IIT Bombay" → "iitb", "National Institute of Technology Karnataka, Surathkal" → "nitk". A short all-caps word
    (IIT, BMS, BHU) counts whole. Pass the name without its "-place" tail (see aliases)."""
    out = ""
    for w in re.findall(r"[A-Za-z]+", s):
        if w.lower() not in _STOP:
            out += w.lower() if w.isupper() and len(w) <= 6 else w[0].lower()
    return out


def derived(c: dict) -> list:
    joined = re.sub(r"[^a-z0-9]", "", c["short"].lower())
    name = re.split(r"(?<=\S)-", c["name"])[0]  # COMEDK names end "-Basavanagudi, Bengaluru"
    out = []
    for a in [initials(c["short"]), initials(name), initials(name.split(",")[0])]:
        if len(a) >= 2 and a != joined and a not in _GENERIC and a not in _KNOWN and a not in out:
            out.append(a)
    return out


def aliases(rows: list) -> dict:
    """id → its search aliases: its own initials when no other college shares them (RVCE, BMSCE, DTU), plus ALIASES."""
    mine = {c["id"]: derived(c) for c in rows}
    n = Counter(a for v in mine.values() for a in v)
    return {i: [a for a in v if n[a] == 1] + ALIASES.get(i, []) for i, v in mine.items()}


@lru_cache(maxsize=2048)
def _colour(preview: str) -> str:
    """The picture's average colour (#rrggbb) from its tiny preview: the index's placeholder, so the index stays tiny."""
    im = Image.open(io.BytesIO(base64.b64decode(preview.split(",", 1)[1]))).convert("RGB").resize((1, 1))
    return "#%02x%02x%02x" % im.getpixel((0, 0))


def picture(r: dict) -> dict:
    """A picture for the API: thumb + full URL (our backend), preview, size, kind, caption and the credit line's parts."""
    return {"kind": r["kind"], "thumb": IMG + r["key_thumb"].removeprefix(storage.PREFIX), "full": IMG + r["key_full"].removeprefix(storage.PREFIX),
            "preview": r["preview"], "colour": _colour(r["preview"]), "width": r["width"], "height": r["height"], "caption": r["caption"],
            "credit": None if r["kind"] == "drawing" else {"title": r["title"], "author": r["author"], "license": r["license"],
                                                           "license_url": r["license_url"], "source_page": r["source_page"]},
            **({"of_college": r["of_college"]} if r["kind"] == "representative" else {})}


async def build_index(db) -> list:
    heroes = {r["college_id"]: r async for r in db[IMAGES].find({"slot": "hero", "live": True}, {"_id": 0, "college_id": 1, "key_thumb": 1, "preview": 1})}
    live = {}
    async for s in db[SECTIONS_COLL].find({"live": True}, {"_id": 0, "college_id": 1, "section": 1, "data.NIRF": 1}):
        live.setdefault(s["college_id"], {})[s["section"]] = s.get("data", {})
    out = []
    async for c in db[COLLEGES].find({}, HEAD):
        secs = live.get(c["id"], {})
        nirf = secs.get("rankings", {}).get("NIRF", {}).get("rank")
        h = heroes.get(c["id"])
        out.append({**c, "nirf": nirf if isinstance(nirf, (int, str)) and nirf != "Not available" else None, "has_content": bool(secs),
                    **({"hero_thumb": IMG + h["key_thumb"].removeprefix(storage.PREFIX), "preview": _colour(h["preview"])} if h else {})})
    al = aliases(out)
    for c in out:
        c["aliases"] = al[c["id"]]
    out.sort(key=lambda c: (TYPES.index(c["type"]) if c["type"] in TYPES else 99, c["short"].lower()))
    return out


@router.get("/index")
async def index(request: Request):
    rows = await build_index(get_db())
    body = json.dumps({"v": 1, "count": len(rows), "colleges": rows}, ensure_ascii=False, separators=(",", ":")).encode()
    tag = '"' + hashlib.sha1(body).hexdigest()[:20] + '"'
    head = {"ETag": tag, "Cache-Control": "public, max-age=300"}
    if request.headers.get("if-none-match") == tag:
        return Response(status_code=304, headers=head)
    return Response(body, media_type="application/json", headers=head)


# ---------- Phase 32 (REQ-822): the student's one primary Dream college (account; a guest's on the device, merged once) ----------
DREAM = "college_dream"


class DreamIn(BaseModel):
    college_id: Optional[str] = Field(None, max_length=80)  # None = no dream
    at: int = Field(..., ge=0)  # the phone's time of the change (ms): the newest change wins


async def _dream_view(db, doc) -> dict:
    if not doc or not doc.get("college_id"):
        return {"college_id": None, "at": (doc or {}).get("at", 0), "college": None}
    c = await db[COLLEGES].find_one({"id": doc["college_id"]}, HEAD)
    h = await db[IMAGES].find_one({"college_id": doc["college_id"], "slot": "hero", "live": True}, {"_id": 0})
    return {"college_id": doc["college_id"], "at": doc["at"], "college": c and {**c, "hero": picture(h) if h else None}}


@router.get("/dream/me")
async def get_dream(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    db = get_db()
    return await _dream_view(db, await db[DREAM].find_one({"_id": await player(authorization, x_guest_id)}))


@router.put("/dream/me")
async def put_dream(body: DreamIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid, db = await player(authorization, x_guest_id), get_db()
    if body.at > (time.time() + 86400) * 1000:
        raise HTTPException(422, "Phone ki ghadi theek karo.")
    if body.college_id and not await db[COLLEGES].find_one({"id": body.college_id}, {"_id": 1}):
        raise HTTPException(404, "Ye college hamari list mein nahi mila.")
    doc = {"college_id": body.college_id, "at": body.at, "ts": time.time()}
    res = await db[DREAM].update_one({"_id": uid, "at": {"$lt": body.at}}, {"$set": doc})
    if not res.matched_count and not await db[DREAM].find_one({"_id": uid}, {"_id": 1}):
        try:
            await db[DREAM].insert_one({"_id": uid, **doc})
        except Exception:  # a racing save got there first
            pass
    return await _dream_view(db, await db[DREAM].find_one({"_id": uid}))


async def merge_dream(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's dream becomes the account's unless the account's is newer."""
    g = await db[DREAM].find_one({"_id": f"g:{guest_id}"})
    if not g or not g.get("college_id"):
        return {"college_dream": "none"}
    uid = f"a:{account['_id']}"
    res = await db[DREAM].update_one({"_id": uid, "at": {"$lt": g["at"]}}, {"$set": {"college_id": g["college_id"], "at": g["at"], "ts": time.time()}})
    if res.matched_count:
        return {"college_dream": "moved"}
    if await db[DREAM].find_one({"_id": uid}, {"_id": 1}):
        return {"college_dream": "kept"}
    await db[DREAM].insert_one({"_id": uid, "college_id": g["college_id"], "at": g["at"], "ts": time.time()})
    return {"college_dream": "moved"}


register("college_dream", merge_dream)


@router.get("/img/{path:path}")
async def image(path: str):
    """A stored picture (WebP), only if it belongs to a college or drawing record. Immutable: the name holds its checksum."""
    key = storage.PREFIX + path
    if not path.endswith(".webp") or not (await get_db()[IMAGES].find_one({"$or": [{"key_full": key}, {"key_thumb": key}]}, {"_id": 1})
                                          or await get_db()["college_drawings"].find_one({"$or": [{"key_full": key}, {"key_thumb": key}]}, {"_id": 1})):
        raise HTTPException(404, "Ye picture nahi mili.")
    data = await run_in_threadpool(storage.get, key)
    return Response(data, media_type="image/webp", headers={"Cache-Control": f"public, max-age={YEAR}, immutable", "ETag": '"' + hashlib.sha1(key.encode()).hexdigest()[:20] + '"'})


async def college_doc(db, cid: str) -> dict:
    c = await db[COLLEGES].find_one({"id": cid}, {"_id": 0})
    if not c:
        raise HTTPException(404, "Ye college hamari list mein nahi mila.")
    live = {s["section"]: s async for s in db[SECTIONS_COLL].find({"college_id": cid, "live": True}, {"_id": 0})}
    pics = {r["slot"]: picture(r) async for r in db[IMAGES].find({"college_id": cid, "live": True}, {"_id": 0})}
    secs, sources, updated = {}, [], []
    for name in SECTIONS:
        s = live.get(name)
        if name == "cutoffs" and c.get("rank_ids"):
            data = cutoffs(c["rank_ids"])
            secs[name] = {"status": "published" if data["rows"] else "coming soon", "from": "rank_data", "data": data}
        elif s:
            secs[name] = {"status": "published", "from": "owner", "version": s["version"], "updated": s["imported_at"], "data": s["data"]}
            updated.append(s["imported_at"])
        elif name == "fees" and "comedk" in c.get("rank_ids", {}) and (f := comedk_fees(c["rank_ids"]["comedk"])):
            secs[name] = {"status": "published", "from": "rank_data", "data": f}
        else:
            secs[name] = {"status": "coming soon", "picture": pics.get(name)}
            continue
        secs[name]["picture"] = pics.get(name)
        sources += secs[name]["data"].get("sources", [])
    return {**c, "hero": pics.get("hero"), "sections": secs, "sources": list(dict.fromkeys(sources)), "last_updated": max(updated) if updated else None}


@router.get("/{cid}")
async def college(cid: str):
    return await college_doc(get_db(), cid)
