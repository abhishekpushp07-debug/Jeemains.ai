"""Home's Stories row (6 Dec 2026, plan/plan_contacts_stories.md): which of the nine feature stories show, in what
order, under what name, and which ones are "Jaldi aa raha" (soon).

GET /api/app/stories is public and the same for every student (no sign-in, nothing personal). The owner changes it on
/api/owner/stories (the same sign-in as the deletion panel and App Health). The app itself knows what every story id
opens; this server only orders, names and switches them. So an id the app does not know is never accepted, and a story
added to the app later shows in its default place until the owner moves it. A phone sees a change within a minute."""
import asyncio
import hashlib
import io
import json
import os
import re
import secrets
import time
import uuid
from datetime import date as Day, datetime, timedelta, timezone
from html import escape
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field

from client_ip import client_ip
from owner_panel import NO_STORE, owner_session

# id, default name, default state. live = opens its story; soon = "Jaldi aa raha"; hidden = not in the row.
STORIES = (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"),
           ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"),
           ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))
IDS = tuple(s[0] for s in STORIES)
NAME_MAX, KEEP_HISTORY, FRESH_S = 24, 50, 30
# Stories 2.0 (plan/plan.md §1): one 12-hour edition for every student, from 00:00 and 12:00 India time. The public
# answer carries the edition, our clock and the next change, so a phone with a wrong clock still shows the right one.
EDITION_S, IST_S = 12 * 3600, 19800
State = Literal["live", "soon", "hidden"]
# Stories 2.0, pocket 5: the three coming-soon stories' exam dates (India's calendar; the phone counts the days) and
# pictures. A date is only ever an official one: the app ships with JEE Advanced 2027's (23 May 2027) and none for
# COMEDK and WBJEE; the owner sets, changes or removes each on the owner page.
SOON_IDS = ("comedk", "wb", "advanced")
DATE_DEFAULTS = {"advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in"}}
DATE_MIN, DATE_MAX = Day(2026, 1, 1), Day(2030, 12, 31)
DATE_RE, SOURCE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$"), re.compile(r"^https://[^\s<>\"']+$")
# The pictures live in Emergent Object Storage (stories_art_upload.py puts them there and records them in
# db.story_art); our server keeps the few bytes in memory and phones keep them for a year per version.
STORAGE_URL = ((os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"
# Stories 2.0 Phase 2 (plan/plan.md): the owner's own story cards. A card goes into one story and, in the editions it is
# set for, takes the place of that story's spotlight (a story still has at most four slides; several cards in a story
# take turns by edition). Its button opens one of the app's own screens, named in DESTS (the app knows each one).
DESTS = ("story", "rank", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "rapid", "gang", "tests", "mission")
CARDS_MAX, TITLE_MAX, LINE_MAX, LABEL_MAX = 8, 40, 120, 22
CARD_ID = re.compile(r"^[a-f0-9]{8}$")
CARD_PUBLIC = ("id", "story", "title", "line", "label", "to", "when", "start", "end")


def edition_of(t: float) -> int:
    return int((t + IST_S) // EDITION_S)


def clock(t: float) -> dict:
    e = edition_of(t)
    return {"edition": e, "now": int(t * 1000), "next_at": ((e + 1) * EDITION_S - IST_S) * 1000}


class Story(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=NAME_MAX)
    state: State


class Stories(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[Story] = Field(min_length=1, max_length=len(STORIES))


class ExamDate(BaseModel):
    """One coming-soon story's exam date from the owner page; no date = not announced."""
    model_config = ConfigDict(extra="forbid")
    id: Literal["comedk", "wb", "advanced"]
    date: str | None = Field(default=None, max_length=10)
    source: str | None = Field(default=None, max_length=300)


def date_checked(d: ExamDate) -> dict:
    if d.date is None:
        return {"date": None, "source": None}
    if not DATE_RE.match(d.date):
        raise HTTPException(422, "Write the date as YYYY-MM-DD.")
    try:
        day = Day.fromisoformat(d.date)
    except ValueError:
        raise HTTPException(422, "That date does not exist.") from None
    if not DATE_MIN <= day <= DATE_MAX:
        raise HTTPException(422, "Pick a date from 2026 to 2030.")
    source = (d.source or "").strip() or None
    if source and not SOURCE_RE.match(source):
        raise HTTPException(422, "The source must be an https:// link.")
    return {"date": day.isoformat(), "source": source}


def dates_of(saved) -> dict:
    """Each coming-soon story's date and source: the owner's (a removed one stays removed), else what the app ships with."""
    out = {}
    for sid in SOON_IDS:
        it = saved.get(sid) if isinstance(saved, dict) else None
        out[sid] = ({"date": it.get("date"), "source": it.get("source")} if isinstance(it, dict) and "date" in it
                    else dict(DATE_DEFAULTS.get(sid, {"date": None, "source": None})))
    return out


def owner_dates(saved) -> dict:
    """dates_of plus who saved each one and when, for the owner page."""
    out = dates_of(saved)
    for sid, d in out.items():
        it = saved.get(sid) if isinstance(saved, dict) else None
        at = it.get("at") if isinstance(it, dict) else None
        d.update(by=it.get("by") if isinstance(it, dict) else None,
                 at=at.replace(tzinfo=timezone.utc).isoformat() if isinstance(at, datetime) else None)
    return out


def defaults() -> list[dict]:
    return [{"id": i, "name": n, "state": s} for i, n, s in STORIES]


class Card(BaseModel):
    """One of the owner's story cards, as the owner page sends it (no id = a new card)."""
    model_config = ConfigDict(extra="forbid")
    id: str | None = Field(default=None, max_length=8)
    story: str = Field(min_length=1, max_length=20)
    title: str = Field(min_length=1, max_length=TITLE_MAX)
    line: str = Field(default="", max_length=LINE_MAX)
    label: str = Field(min_length=1, max_length=LABEL_MAX)
    to: str = Field(min_length=1, max_length=20)
    when: Literal["all", "morning", "evening"] = "all"
    start: str | None = Field(default=None, max_length=10)
    end: str | None = Field(default=None, max_length=10)
    on: bool = True


class Cards(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[Card] = Field(max_length=CARDS_MAX)


def _words(text: str, what: str, need: bool) -> str:
    t = " ".join(str(text or "").split())
    if any(ord(ch) < 32 for ch in t) or (need and not t):
        raise HTTPException(422, f"Write the card's {what}.")
    return t


def _card_day(v: str | None, what: str) -> str | None:
    if not v:
        return None
    if not DATE_RE.match(v):
        raise HTTPException(422, f"Write the card's {what} day as YYYY-MM-DD.")
    try:
        d = Day.fromisoformat(v)
    except ValueError:
        raise HTTPException(422, f"The card's {what} day does not exist.") from None
    if not DATE_MIN <= d <= DATE_MAX:
        raise HTTPException(422, "Pick days from 2026 to 2030.")
    return d.isoformat()


def cards_checked(data: Cards) -> list[dict]:
    out, ids = [], set()
    for c in data.items:
        if c.story not in IDS:
            raise HTTPException(422, "Pick one of the nine stories for every card.")
        if c.to not in DESTS:
            raise HTTPException(422, "Pick where every card's button goes.")
        start, end = _card_day(c.start, "first"), _card_day(c.end, "last")
        if start and end and end < start:
            raise HTTPException(422, "A card's last day cannot be before its first day.")
        cid = c.id if c.id and CARD_ID.match(c.id) and c.id not in ids else secrets.token_hex(4)
        ids.add(cid)
        out.append({"id": cid, "story": c.story, "title": _words(c.title, "title", True), "line": _words(c.line, "line", False),
                    "label": _words(c.label, "button words", True), "to": c.to, "when": c.when, "start": start, "end": end, "on": c.on})
    return out


def cards_of(saved) -> list[dict]:
    """The owner's saved cards (anything unreadable left out)."""
    if not isinstance(saved, list):
        return []
    return [c for c in saved if isinstance(c, dict) and isinstance(c.get("id"), str) and c.get("story") in IDS and c.get("to") in DESTS]


# Stories 2.0 Phase 2: the owner's own picture for a coming-soon story. Whatever the owner sends (WebP, PNG or JPEG,
# up to 3 MB) becomes a picture like the first three: 800 x 600, cut from the middle to fill it, WebP, at most 64 KB.
# It gets a new storage path (nothing is overwritten) and db.story_art keeps every earlier one under history.
ART_TYPES = ("image/webp", "image/png", "image/jpeg")
ART_IN_MAX, ART_OUT_MAX, ART_SIZE, ART_MIN, ART_PIXELS_MAX = 3_000_000, 64_000, (800, 600), (400, 300), 40_000_000
ART_APP = "jeelive-ai"


def art_webp(raw: bytes) -> bytes:
    from PIL import Image, ImageOps

    try:
        im = Image.open(io.BytesIO(raw))
        if im.format not in ("WEBP", "PNG", "JPEG"):
            raise ValueError(im.format)
        if im.width * im.height > ART_PIXELS_MAX:
            raise HTTPException(422, "That picture is too large; use one under 40 megapixels.")
        im.load()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "That file is not a picture we can read. Use a WebP, PNG or JPEG.") from None
    im = ImageOps.exif_transpose(im)
    if im.width < ART_MIN[0] or im.height < ART_MIN[1]:
        raise HTTPException(422, f"Use a picture at least {ART_MIN[0]} x {ART_MIN[1]}.")
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "PA", "P") else "RGB")
    im = ImageOps.fit(im, ART_SIZE, Image.LANCZOS)
    for quality in (82, 74, 66, 58, 50, 42):
        out = io.BytesIO()
        im.save(out, "WEBP", quality=quality, method=6)
        if out.tell() <= ART_OUT_MAX:
            return out.getvalue()
    raise HTTPException(422, "That picture has too much fine detail to fit in 64 KB. Try a simpler one.")


async def store_object(path: str, data: bytes, storage: dict) -> str:
    """Puts the bytes in Emergent Object Storage at a new path; the path it was stored at."""
    key = os.environ.get("EMERGENT_LLM_KEY")
    if not key:
        raise HTTPException(503, "Pictures cannot be saved right now.")
    try:
        async with httpx.AsyncClient(timeout=60) as c:
            for attempt in (0, 1):
                if storage["key"] is None:
                    r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
                    r.raise_for_status()
                    storage["key"] = r.json()["storage_key"]
                r = await c.put(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": storage["key"], "Content-Type": "image/webp"}, content=data)
                if r.status_code in (401, 403) and attempt == 0:
                    storage["key"] = None
                    continue
                r.raise_for_status()
                return r.json().get("path", path)
    except (httpx.HTTPError, KeyError, ValueError):
        pass
    raise HTTPException(503, "The picture could not be saved. Please try again.")


# Stories 2.0 Phase 2: opens and button taps, counted per India day, story and button (main = the slide's first
# button, second = its Rank button, card = an owner card's button, by card). Only counts: no student, no name, no
# address kept. One phone or browser address counts at most TAPS_PER_MINUTE a minute (more is quietly not counted).
TAP_BUTTONS = ("open", "main", "second", "card")
TAPS_PER_MINUTE = 60
IST_TZ = timezone(timedelta(seconds=IST_S))
STORY_ORDER = [s[0] for s in STORIES]


class Tap(BaseModel):
    model_config = ConfigDict(extra="forbid")
    story: str = Field(max_length=20)
    button: str = Field(max_length=10)
    card: str | None = Field(default=None, max_length=8)


def blank_taps() -> dict:
    return {"open": 0, "main": 0, "second": 0, "card": 0, "cards": {}}


async def taps_of(db, days: list[str]) -> dict:
    """{day: {story: {open, main, second, card, cards: {card id: n}}}} for these India days."""
    out: dict = {}
    async for t in db.story_taps.find({"day": {"$in": days}}):
        if t.get("story") not in IDS or t.get("button") not in TAP_BUTTONS:
            continue
        s = out.setdefault(t["day"], {}).setdefault(t["story"], blank_taps())
        n = int(t.get("n") or 0)
        s[t["button"]] += n
        if t["button"] == "card" and isinstance(t.get("card"), str):
            s["cards"][t["card"]] = s["cards"].get(t["card"], 0) + n
    return out


def merged(saved) -> list[dict]:
    """The owner's order, names and states for the ids the app knows; any other built-in story after them as it ships."""
    base = {d["id"]: d for d in defaults()}
    out, seen = [], set()
    for it in saved if isinstance(saved, list) else []:
        sid = it.get("id") if isinstance(it, dict) else None
        if sid in base and sid not in seen:
            name = str(it.get("name") or "").strip()
            out.append({"id": sid, "name": name if 0 < len(name) <= NAME_MAX else base[sid]["name"],
                        "state": it.get("state") if it.get("state") in ("live", "soon", "hidden") else base[sid]["state"]})
            seen.add(sid)
    return out + [d for d in defaults() if d["id"] not in seen]


def version_of(items: list[dict]) -> str:
    return hashlib.sha1(json.dumps(items, separators=(",", ":")).encode()).hexdigest()[:12]


def checked(data: Stories) -> list[dict]:
    ids = [s.id for s in data.items]
    if sorted(ids) != sorted(IDS):
        raise HTTPException(422, "Send each of the nine stories once: " + ", ".join(IDS) + ".")
    items = []
    for s in data.items:
        name = " ".join(s.name.split())
        if not name or any(ord(ch) < 32 for ch in name):
            raise HTTPException(422, f"The name of '{s.id}' cannot be empty.")
        items.append({"id": s.id, "name": name, "state": s.state})
    return items


def make_router(db):
    router = APIRouter()
    cache = {"at": 0.0, "body": None}
    arts: dict = {}  # story id -> its db.story_art record (refreshed with the row)
    blobs: dict = {}  # storage path -> the picture's bytes (three small pictures)
    storage = {"key": None}

    async def current() -> dict:
        if cache["body"] is None or time.monotonic() - cache["at"] > FRESH_S:
            doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "items": 1, "dates": 1, "cards": 1}) or {}
            items = merged(doc.get("items"))
            found = {a["_id"]: a async for a in db.story_art.find({"_id": {"$in": list(SOON_IDS)}}, {"history": 0})}
            arts.clear()
            arts.update({k: a for k, a in found.items() if isinstance(a.get("path"), str) and isinstance(a.get("sha"), str)})
            cache.update(at=time.monotonic(), body={"version": version_of(items), "items": items,
                                                    "dates": {k: v["date"] for k, v in dates_of(doc.get("dates")).items()},
                                                    "art": {k: a["sha"] for k, a in arts.items()},
                                                    "cards": [{k: c.get(k) for k in CARD_PUBLIC} for c in cards_of(doc.get("cards")) if c.get("on")]})
        return cache["body"]

    async def fetch_art(path: str) -> bytes:
        key = os.environ.get("EMERGENT_LLM_KEY")
        if not key:
            raise HTTPException(503, "The picture is not available right now.")
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                for attempt in (0, 1):
                    if storage["key"] is None:
                        r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
                        r.raise_for_status()
                        storage["key"] = r.json()["storage_key"]
                    r = await c.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": storage["key"]})
                    if r.status_code in (401, 403) and attempt == 0:
                        storage["key"] = None
                        continue
                    r.raise_for_status()
                    return r.content
        except (httpx.HTTPError, KeyError, ValueError):
            pass
        raise HTTPException(503, "The picture is not available right now.")

    async def owner_extra() -> dict:
        doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "dates": 1, "cards": 1}) or {}
        art = {}
        async for a in db.story_art.find({"_id": {"$in": list(SOON_IDS)}}):
            hist = [h for h in a.get("history") or [] if isinstance(h, dict) and isinstance(h.get("sha"), str)]
            if isinstance(a.get("sha"), str):
                at = a.get("at")
                art[a["_id"]] = {"sha": a["sha"], "at": at.replace(tzinfo=timezone.utc).isoformat() if isinstance(at, datetime) else None,
                                 "by": a.get("by"), "size": a.get("size"), "earlier": any(h["sha"] != a["sha"] for h in hist)}
        return {"dates": owner_dates(doc.get("dates")), "cards": cards_of(doc.get("cards")), "art": art}

    async def set_art(sid: str, rec: dict, who: str):
        rec = {**rec, "at": datetime.now(timezone.utc), "by": who}
        await db.story_art.update_one({"_id": sid}, {"$set": rec, "$push": {"history": rec}}, upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": who, **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/art/{sid}")
    async def save_art(sid: str, request: Request):
        """The owner's own picture for a coming-soon story (the body is the file itself)."""
        s = await owner_session(db, request, write=True)
        if sid not in SOON_IDS:
            raise HTTPException(404, "Only the three coming-soon stories have a picture.")
        if (request.headers.get("content-type") or "").split(";")[0].strip().lower() not in ART_TYPES:
            raise HTTPException(415, "Send a WebP, PNG or JPEG picture.")
        too_big = HTTPException(413, "That picture is bigger than 3 MB.")
        if int(request.headers.get("content-length") or 0) > ART_IN_MAX:
            raise too_big
        raw = bytearray()
        async for chunk in request.stream():
            raw += chunk
            if len(raw) > ART_IN_MAX:
                raise too_big
        data = await asyncio.to_thread(art_webp, bytes(raw))
        path = await store_object(f"{ART_APP}/stories/{sid}-{uuid.uuid4().hex}.webp", data, storage)
        blobs[path] = data
        return await set_art(sid, {"path": path, "size": len(data), "type": "image/webp", "width": ART_SIZE[0], "height": ART_SIZE[1],
                                   "sha": hashlib.sha256(data).hexdigest()[:16]}, s["who"])

    @router.put("/owner/stories/art/{sid}/previous")
    async def previous_art(sid: str, request: Request):
        """Back to the picture this story had before the current one (it becomes the current one again; nothing is lost)."""
        s = await owner_session(db, request, write=True)
        if sid not in SOON_IDS:
            raise HTTPException(404, "Only the three coming-soon stories have a picture.")
        doc = await db.story_art.find_one({"_id": sid}) or {}
        hist = [h for h in doc.get("history") or [] if isinstance(h, dict) and isinstance(h.get("path"), str) and isinstance(h.get("sha"), str)]
        prev = next((h for h in reversed(hist) if h["sha"] != doc.get("sha")), None)
        if not prev:
            raise HTTPException(409, "This story has no earlier picture.")
        return await set_art(sid, {k: prev[k] for k in ("path", "size", "type", "width", "height", "sha") if k in prev}, s["who"])

    @router.get("/app/stories")
    async def public():
        # The clock is read for each answer (outside the 30-second copy of the row).
        # The phone learns our server's clock from this answer: never kept by a cache (it would be off by its age).
        return JSONResponse({**await current(), **clock(time.time())}, headers={"Cache-Control": "no-store"})

    @router.get("/app/stories/art/{sid}")
    async def picture(sid: str, request: Request, v: str = ""):
        """A coming-soon story's picture. Asked for with its version (?v=, from the row's answer) it is kept for a year."""
        await current()
        rec = arts.get(sid) if sid in SOON_IDS else None
        if not rec:
            raise HTTPException(404, "No picture for this story.")
        tag = f'"{rec["sha"]}"'
        headers = {"Cache-Control": "public, max-age=31536000, immutable" if v == rec["sha"] else "public, max-age=300",
                   "ETag": tag, "X-Content-Type-Options": "nosniff"}
        # A proxy may hand the tag on as weak (W/"sha"); either form, or one of a list, still means "you have it".
        asked = [t.strip().removeprefix("W/") for t in request.headers.get("if-none-match", "").split(",")]
        if tag in asked or "*" in asked:
            return Response(status_code=304, headers=headers)
        data = blobs.get(rec["path"])
        if data is None:
            data = blobs[rec["path"]] = await fetch_art(rec["path"])
        return Response(data, media_type=rec.get("type") or "image/webp", headers=headers)

    @router.get("/owner/stories", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    @router.get("/owner/stories/data")
    async def read(request: Request):
        s = await owner_session(db, request)
        doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "updated_at": 1, "by": 1}) or {}
        at = doc.get("updated_at")
        return JSONResponse({"who": s["who"], **await current(), "defaults": defaults(),
                             "updated_at": at.replace(tzinfo=timezone.utc).isoformat() if isinstance(at, datetime) else None,
                             "updated_by": doc.get("by"), **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/data")
    async def save(data: Stories, request: Request):
        s = await owner_session(db, request, write=True)
        items, now = checked(data), datetime.now(timezone.utc)
        await db.app_settings.update_one({"_id": "stories"}, {"$set": {"items": items, "updated_at": now, "by": s["who"]},
                                                              "$push": {"history": {"$each": [{"at": now, "by": s["who"], "items": items}], "$slice": -KEEP_HISTORY}}},
                                         upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": s["who"], **await current(), "defaults": defaults(), "updated_at": now.isoformat(), "updated_by": s["who"],
                             **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/dates")
    async def save_date(data: ExamDate, request: Request):
        """Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history."""
        s = await owner_session(db, request, write=True)
        entry = {**date_checked(data), "by": s["who"], "at": datetime.now(timezone.utc)}
        await db.app_settings.update_one({"_id": "stories"}, {"$set": {f"dates.{data.id}": entry},
                                                              "$push": {"date_history": {"$each": [{"id": data.id, **entry}], "$slice": -KEEP_HISTORY}}},
                                         upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": s["who"], **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/cards")
    async def save_cards(data: Cards, request: Request):
        """The owner's story cards, all at once (a card left out is no longer shown). Every version stays in cards_history."""
        s = await owner_session(db, request, write=True)
        cards, now = cards_checked(data), datetime.now(timezone.utc)
        await db.app_settings.update_one({"_id": "stories"}, {"$set": {"cards": cards, "cards_at": now, "cards_by": s["who"]},
                                                              "$push": {"cards_history": {"$each": [{"at": now, "by": s["who"], "cards": cards}], "$slice": -KEEP_HISTORY}}},
                                         upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": s["who"], **await owner_extra()}, headers=NO_STORE)

    tapped: dict[str, list] = {}  # address -> [minute, taps]

    @router.post("/app/stories/tap", status_code=204)
    async def tap(t: Tap, request: Request):
        """One story open or button tap, counted (see TAP_BUTTONS)."""
        if t.story not in IDS or t.button not in TAP_BUTTONS or (t.button == "card") != (t.card is not None) or (t.card is not None and not CARD_ID.match(t.card)):
            raise HTTPException(422, "Unknown story tap.")
        who, minute = client_ip(request), int(time.time() // 60)
        seen = tapped.get(who)
        if not seen or seen[0] != minute:
            if len(tapped) > 20_000:
                tapped.clear()
            seen = tapped[who] = [minute, 0]
        seen[1] += 1
        if seen[1] <= TAPS_PER_MINUTE:
            day = datetime.now(IST_TZ).date().isoformat()
            key = f"{day}:{t.story}:{t.button}" + (f":{t.card}" if t.card else "")
            await db.story_taps.update_one({"_id": key}, {"$inc": {"n": 1}, "$setOnInsert": {"day": day, "story": t.story, "button": t.button, "card": t.card}},
                                           upsert=True)
        return Response(status_code=204)

    @router.get("/owner/stories/taps")
    async def owner_taps(request: Request):
        """Opens and taps of the last 14 India days, per story and per day, for the owner page."""
        await owner_session(db, request)
        today = datetime.now(IST_TZ).date()
        days = [(today - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
        got = await taps_of(db, days)
        total, per_day = {sid: blank_taps() for sid in STORY_ORDER}, []
        for d in days:
            row = {"date": d, **{k: 0 for k in TAP_BUTTONS}}
            for sid, s in got.get(d, {}).items():
                for k in TAP_BUTTONS:
                    total[sid][k] += s[k]
                    row[k] += s[k]
                for cid, n in s["cards"].items():
                    total[sid]["cards"][cid] = total[sid]["cards"].get(cid, 0) + n
            per_day.append(row)
        cards = {cid: n for s in total.values() for cid, n in s["cards"].items()}
        return JSONResponse({"from": days[0], "to": days[-1], "stories": [{"id": sid, **{k: total[sid][k] for k in TAP_BUTTONS}} for sid in STORY_ORDER],
                             "days": per_day, "cards": cards}, headers=NO_STORE)

    return router


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Home stories — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input,select{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:0 14px}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
button:disabled{opacity:.4;cursor:default}.err{color:#ff8b8b;font-weight:600}.ok{color:#4ade80;font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}.actions{display:flex;gap:10px;flex-wrap:wrap}
.story{display:grid;grid-template-columns:32px 1fr 150px 96px;gap:10px;align-items:center;border-bottom:1px solid #1c1c26;padding:10px 0}
.story input,.story select{min-height:44px}.n{color:#8a8a9a;font-weight:800;text-align:center}.moves{display:flex;gap:6px}.moves button{min-width:44px;padding:0}
.hidden-row input{color:#8a8a9a}
h2{font-size:18px;margin:0 0 4px}.date{display:grid;gap:8px;border-bottom:1px solid #1c1c26;padding:14px 0}.date label{margin:0}.date p{margin:0}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}.two input{min-width:0}@media(max-width:380px){.two{grid-template-columns:minmax(0,1fr)}}
.date img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px;background:#1c1c26}input[type=file]{min-height:48px;padding:10px}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:right;padding:8px 6px;border-bottom:1px solid #1c1c26;white-space:nowrap}th:first-child,td:first-child{text-align:left;white-space:normal}.check{display:flex;gap:10px;align-items:center;font-weight:600}.check input{width:22px;min-height:22px;margin:0}
@media (max-width:520px){main{padding:20px 14px 48px}.story{grid-template-columns:28px 1fr 96px;}.story select{grid-column:2/3}.moves{grid-column:3/4;grid-row:1/3;flex-direction:column;align-items:flex-end}}
</style></head><body><main data-testid="stories-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="stories-title">Home stories</h1>
<p>The row of stories at the top of the app's Home. Change the order with the arrows, the name a student reads, and whether a story opens, says "Jaldi aa raha" or is hidden. Phones see a saved change within a minute; no new app build.</p>
<section id="login" class="card" data-testid="stories-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="stories-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="stories-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" data-testid="stories-login-error" role="alert"></p>
<button id="login-btn" class="primary" data-testid="stories-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted"><span id="who" data-testid="stories-who"></span><span id="updated" data-testid="stories-updated"></span></p>
<div class="actions"><button id="logout" class="ghost" data-testid="stories-logout">Sign out</button></div></div>
<div class="card"><div id="list" data-testid="stories-list"></div>
<p id="note" role="status" data-testid="stories-note"></p>
<p class="muted" data-testid="stories-mocks-note">COMEDK Mocks, WB Mocks and JEE Advanced Mock: "Opens" shows their full mocks as soon as the website has a mock for that exam (WB and JEE Advanced have no list on the website yet). Until then phones keep showing the coming-soon story.</p>
<div class="actions"><button id="save" class="primary" data-testid="stories-save">Save</button><button id="reset" class="ghost" data-testid="stories-reset">Back to the default</button></div></div>
<div class="card" data-testid="stories-dates"><h2>Exam dates</h2>
<p class="muted">Shown on the three coming-soon stories, counted by India's date: the days left, then "today", then "over". Write a date only once it is official. With no date a student reads "Tareekh abhi announce nahi hui".</p>
<div id="dates"></div></div>
<div class="card" data-testid="stories-art"><h2>Coming-soon pictures</h2>
<p class="muted">Your own picture for each coming-soon story. Send a WebP, PNG or JPEG (up to 3 MB, at least 400 × 300); it is cut from the middle to 800 × 600 and made small (64 KB at most). Phones show it within a minute. The earlier picture is always kept and can come back.</p>
<div id="arts"></div></div>
<div class="card" data-testid="stories-cards"><h2>Your own story cards</h2>
<p class="muted">A card goes into one story. In the editions you pick, it takes the place of that story's spotlight slide (a story still has at most four slides); several cards in one story take turns. Morning is the 00:00 edition and evening the 12:00 one, India time. Up to 8 cards. A card you remove is no longer shown (every saved version is kept).</p>
<div id="cards"></div><p id="cards-note" role="status" data-testid="stories-cards-note"></p>
<div class="actions"><button id="card-add" class="ghost" data-testid="stories-card-add">Add a card</button><button id="cards-save" class="primary" data-testid="stories-cards-save">Save cards</button></div></div>
<div class="card" data-testid="stories-taps"><h2>Opens and taps · last 14 days</h2>
<p class="muted">How often each story was opened and its buttons tapped (India's dates). Only the counts are kept: no student or name. A student who turned analytics off is not counted.</p>
<div id="taps" data-testid="stories-taps-table"></div><div class="actions"><button id="taps-refresh" class="ghost" data-testid="stories-taps-refresh">Refresh</button></div></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);let items=[],defaults=[],dates={};
const EXAMS=[["comedk","COMEDK"],["wb","WBJEE"],["advanced","JEE Advanced"]];
const STATES=[["live","Opens"],["soon","Jaldi aa raha"],["hidden","Hidden"]];
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(typeof b.detail==="string"?b.detail:"Something went wrong. Please try again."),{status:r.status});return b}
function show(signedIn){$("login").hidden=signedIn;$("panel").hidden=!signedIn}
function move(i,d){const j=i+d;if(j<0||j>=items.length)return;[items[i],items[j]]=[items[j],items[i]];draw()}
function draw(){$("list").replaceChildren(...items.map((s,i)=>{const name=el("input",{value:s.name,maxlength:"24","aria-label":"Name of "+s.id,"data-testid":"stories-name-"+s.id});name.addEventListener("input",()=>{s.name=name.value});
const sel=el("select",{"aria-label":"State of "+s.id,"data-testid":"stories-state-"+s.id},...STATES.map(([v,t])=>{const o=el("option",{value:v,text:t});if(v===s.state)o.selected=true;return o}));sel.addEventListener("change",()=>{s.state=sel.value;draw()});
const up=el("button",{class:"ghost","aria-label":"Move "+s.id+" up","data-testid":"stories-up-"+s.id,text:"↑"}),down=el("button",{class:"ghost","aria-label":"Move "+s.id+" down","data-testid":"stories-down-"+s.id,text:"↓"});
up.disabled=i===0;down.disabled=i===items.length-1;up.addEventListener("click",()=>move(i,-1));down.addEventListener("click",()=>move(i,1));
return el("div",{class:"story"+(s.state==="hidden"?" hidden-row":""),"data-testid":"stories-row-"+s.id},el("span",{class:"n",text:String(i+1)}),name,sel,el("div",{class:"moves"},up,down))}))}
function drawDates(){$("dates").replaceChildren(...EXAMS.map(([id,name])=>{const d=dates[id]||{};
const day=el("input",{type:"date",value:d.date||"",min:"2026-01-01",max:"2030-12-31","aria-label":name+" exam date","data-testid":"stories-date-"+id});
const src=el("input",{type:"url",value:d.source||"",maxlength:"300",placeholder:"Official source (https://…)","aria-label":name+" date source","data-testid":"stories-source-"+id});
const note=el("p",{class:"muted",role:"status","data-testid":"stories-date-note-"+id,text:d.date?(d.by?"Saved by "+d.by+(d.at?" · "+new Date(d.at).toLocaleString():""):"Shipped with the app"):"Not announced"});
const save=el("button",{class:"primary","data-testid":"stories-date-save-"+id,text:"Save date"}),rm=el("button",{class:"ghost","data-testid":"stories-date-remove-"+id,text:"Remove date"});rm.disabled=!d.date;
const put=async(body,done)=>{save.disabled=rm.disabled=true;note.className="muted";note.textContent="Saving…";try{const b=await call("stories/dates",{method:"PUT",body:JSON.stringify(body)});dates=b.dates;drawDates();const n=document.querySelector('[data-testid="stories-date-note-'+id+'"]');n.className="ok";n.textContent=done}catch(x){note.className="err";note.textContent=x.message;save.disabled=false;rm.disabled=!d.date}};
save.addEventListener("click",()=>{if(!day.value){note.className="err";note.textContent="Pick the date first.";return}put({id,date:day.value,source:src.value.trim()||null},"Saved. Phones show it within a minute.")});
rm.addEventListener("click",()=>put({id,date:null,source:null},"Removed. Students read: Tareekh abhi announce nahi hui."));
return el("div",{class:"date","data-testid":"stories-daterow-"+id},el("label",{text:name}),day,src,el("div",{class:"actions"},save,rm),note)}))}
function render(b){items=b.items.map(s=>({...s}));defaults=b.defaults;$("who").textContent="Signed in as "+b.who;$("updated").textContent=b.updated_at?" · Last saved "+new Date(b.updated_at).toLocaleString()+(b.updated_by?" by "+b.updated_by:""):" · Showing the default";draw();if(b.dates){dates=b.dates;drawDates()}if(b.art){art=b.art;drawArt()}if(b.cards&&!cardsShown){cardsShown=true;cards=b.cards.map(c=>({...c}));drawCards()}}
let art={};
const ART=[["comedk","COMEDK Mocks"],["wb","WB Mocks"],["advanced","JEE Advanced Mock"]];
function drawArt(){$("arts").replaceChildren(...ART.map(([id,name])=>{const a=art[id]||{};
const img=el("img",{alt:"The picture "+name+" shows now","data-testid":"stories-art-img-"+id,src:"/api/app/stories/art/"+id+"?v="+(a.sha||"none"),width:"800",height:"600"});
const file=el("input",{type:"file",accept:"image/webp,image/png,image/jpeg","aria-label":"New picture for "+name,"data-testid":"stories-art-file-"+id});
const up=el("button",{class:"primary","data-testid":"stories-art-upload-"+id,text:"Upload picture"});
const back=el("button",{class:"ghost","data-testid":"stories-art-previous-"+id,text:"Use the earlier picture"});back.disabled=!a.earlier;
const note=el("p",{role:"status",id:"art-note-"+id,"data-testid":"stories-art-note-"+id,class:"muted",text:a.at?"Picture since "+new Date(a.at).toLocaleString()+(a.by?" by "+a.by:""):""});
const send=async(btn,path,opts,busy)=>{btn.disabled=true;note.className="muted";note.textContent=busy;try{const r=await call(path,opts);art=r.art;drawArt();const n=$("art-note-"+id);n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){note.className="err";note.textContent=x.message;btn.disabled=false}};
up.addEventListener("click",()=>{const f=file.files[0];if(!f){note.className="err";note.textContent="Pick a picture first.";return}if(!["image/webp","image/png","image/jpeg"].includes(f.type)){note.className="err";note.textContent="Use a WebP, PNG or JPEG picture.";return}if(f.size>3e6){note.className="err";note.textContent="That picture is bigger than 3 MB.";return}send(up,"stories/art/"+id,{method:"PUT",headers:{"X-Owner-Panel":"1","Content-Type":f.type},body:f},"Uploading…")});
back.addEventListener("click",()=>send(back,"stories/art/"+id+"/previous",{method:"PUT"},"Bringing back the earlier picture…"));
return el("div",{class:"date","data-testid":"stories-artrow-"+id},el("label",{text:name}),img,file,el("div",{class:"actions"},up,back),note)}))}
let cards=[],cardsShown=false;
const DESTS=[["story","The story's own screen"],["rank","Rank tab"],["pyq","JEE PYQs"],["bitsat","BITSAT mocks"],["bloodline","Bloodline"],["wingfire","Wing Fire"],["chapters","Chapter-wise"],["rapid","Rapid Fire"],["gang","Rapid Fire · Gang"],["tests","My Tests"],["mission","Mission"]];
const WHEN=[["all","Every edition"],["morning","Morning only (00:00)"],["evening","Evening only (12:00)"]];
function pick(list,value,attrs,set){const s=el("select",attrs,...list.map(([v,t])=>{const o=el("option",{value:v,text:t});if(v===value)o.selected=true;return o}));s.addEventListener("change",()=>set(s.value));return s}
function drawCards(){$("cards").replaceChildren(...cards.map((c,i)=>{
const box=(attrs,key)=>{const n=el("input",attrs);n.value=c[key]||"";n.addEventListener("input",()=>{c[key]=n.value});return n};
const on=el("input",{type:"checkbox","data-testid":"stories-card-on-"+i});on.checked=c.on!==false;on.addEventListener("change",()=>{c.on=on.checked});
const rm=el("button",{class:"ghost","data-testid":"stories-card-remove-"+i,text:"Remove"});rm.addEventListener("click",()=>{cards.splice(i,1);drawCards()});
return el("div",{class:"date","data-testid":"stories-cardrow-"+i},el("label",{text:"Card "+(i+1)}),
pick(items.map(s=>[s.id,s.name]),c.story,{"aria-label":"Story of card "+(i+1),"data-testid":"stories-card-story-"+i},v=>{c.story=v}),
box({maxlength:"40",placeholder:"Title","aria-label":"Title of card "+(i+1),"data-testid":"stories-card-title-"+i},"title"),
box({maxlength:"120",placeholder:"One line (optional)","aria-label":"Line of card "+(i+1),"data-testid":"stories-card-line-"+i},"line"),
box({maxlength:"22",placeholder:"Button words","aria-label":"Button words of card "+(i+1),"data-testid":"stories-card-label-"+i},"label"),
pick(DESTS,c.to,{"aria-label":"Where the button of card "+(i+1)+" goes","data-testid":"stories-card-to-"+i},v=>{c.to=v}),
pick(WHEN,c.when,{"aria-label":"Editions of card "+(i+1),"data-testid":"stories-card-when-"+i},v=>{c.when=v}),
el("div",{class:"two"},el("div",{},el("span",{class:"muted",text:"First day (optional)"}),box({type:"date",min:"2026-01-01",max:"2030-12-31","aria-label":"First day of card "+(i+1),"data-testid":"stories-card-start-"+i},"start")),el("div",{},el("span",{class:"muted",text:"Last day (optional)"}),box({type:"date",min:"2026-01-01",max:"2030-12-31","aria-label":"Last day of card "+(i+1),"data-testid":"stories-card-end-"+i},"end"))),
el("label",{class:"check"},on,el("span",{text:"Show this card"})),el("p",{class:"muted","data-testid":"stories-card-taps-"+i,text:c.id?"Its button was tapped "+(cardTaps[c.id]||0)+" times in the last 14 days.":"Not saved yet."}),el("div",{class:"actions"},rm))}));$("card-add").disabled=cards.length>=8}
$("card-add").addEventListener("click",()=>{if(cards.length>=8)return;cards.push({story:(items[0]||{}).id||"friends",title:"",line:"",label:"",to:"story",when:"all",start:"",end:"",on:true});drawCards()});
$("cards-save").addEventListener("click",async()=>{const b=$("cards-save"),n=$("cards-note");b.disabled=true;n.className="muted";n.textContent="Saving…";try{const r=await call("stories/cards",{method:"PUT",body:JSON.stringify({items:cards.map(c=>({id:c.id||null,story:c.story,title:(c.title||"").trim(),line:(c.line||"").trim(),label:(c.label||"").trim(),to:c.to,when:c.when,start:c.start||null,end:c.end||null,on:c.on!==false}))})});cards=r.cards.map(c=>({...c}));drawCards();n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){n.className="err";n.textContent=x.message}finally{b.disabled=false}});
async function load(){try{render(await call("stories/data",{method:"GET",headers:{}}));show(true);loadTaps()}catch(x){if(x.status===401)show(false);else{show(true);$("note").className="err";$("note").textContent=x.message}}}
let cardTaps={};
async function loadTaps(){const box=$("taps");try{const r=await call("stories/taps",{method:"GET",headers:{}});cardTaps=r.cards||{};const names=Object.fromEntries(items.map(s=>[s.id,s.name]));
const head=el("tr",{},...["Story","Opened","First button","Second button","Card button"].map(t=>el("th",{text:t})));
const rows=r.stories.map(s=>el("tr",{"data-testid":"stories-taps-row-"+s.id},el("td",{text:names[s.id]||s.id}),...[s.open,s.main,s.second,s.card].map(v=>el("td",{text:String(v)}))));
box.replaceChildren(el("p",{class:"muted",text:r.from+" to "+r.to}),el("div",{class:"scroll"},el("table",{},el("thead",{},head),el("tbody",{},...rows))));if(cardsShown)drawCards()}catch(x){box.replaceChildren(el("p",{class:"err",text:x.message}))}}
$("taps-refresh").addEventListener("click",loadTaps);
$("save").addEventListener("click",async()=>{const b=$("save"),n=$("note");b.disabled=true;n.className="muted";n.textContent="Saving…";try{render(await call("stories/data",{method:"PUT",body:JSON.stringify({items:items.map(s=>({id:s.id,name:s.name.trim(),state:s.state}))})}));n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){n.className="err";n.textContent=x.message}finally{b.disabled=false}});
$("reset").addEventListener("click",()=>{items=defaults.map(s=>({...s}));draw();$("note").className="muted";$("note").textContent="The default is shown. Press Save to use it."});
$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();
</script></body></html>"""
