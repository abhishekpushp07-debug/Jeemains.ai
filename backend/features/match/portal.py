"""Phase 95 (JEE playable), the backend half: the server-driven portal flag (REQ-9501/9502/9510), session history (REQ-9506),
privacy-safe calibration events (REQ-9511) and the "Open card" resolver for the Chapter Stories viewer (REQ-9507).
Writes only match_* collections; reads the witcards collection (read-only) to resolve a source card. No rewards, XP or rank.

The flag is NOT an HTTP write: only the orchestrator flips it, from the backend shell -
    cd /app/backend && python -m features.match.portal show
    cd /app/backend && python -m features.match.portal set JEE on --by "orchestrator: <reason>"
"""
import re
import sys
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.match.identity import NoPlayer, player
from features.match.store import CHAPTERS, SESSIONS

router = APIRouter(tags=["match-v1"])
FLAGS, FLAGS_LOG, EVENTS, BEST = "match_flags", "match_flags_log", "match_events", "match_v2_best"
EXAMS = ("JEE", "NEET")
DEFAULT_PORTAL = {"JEE": False, "NEET": False}
EVENTS_PER_HOUR = 60  # per player; a round lasts >= 30 s, so an honest client never comes near it
CARD_ID = re.compile(r"[A-Za-z0-9_.-]{3,120}")
ERR = lambda code, msg: {"error": {"code": code, "message": msg}}  # noqa: E731
_indexed = [False]


def err(status: int, code: str, msg: str, headers: Optional[dict] = None) -> JSONResponse:
    return JSONResponse(ERR(code, msg), status_code=status, headers=headers)


async def _indexes(db) -> None:
    if _indexed[0]:
        return
    await db[EVENTS].create_index([("player_id", 1), ("at", -1)])
    await db[EVENTS].create_index([("player_id", 1), ("session_id", 1)], unique=True, partialFilterExpression={"session_id": {"$type": "string"}})
    await db[SESSIONS].create_index([("player_id", 1), ("status", 1), ("finished_at", -1)])
    _indexed[0] = True


async def _who(authorization, x_guest_id):
    try:
        return await player(authorization, x_guest_id)
    except NoPlayer:
        return None


# ---------------------------------------------------------------------------------------------------------------- flag
_flags_memo: list = [0.0, None]  # Phase 105: (monotonic time, flags) of the last read
FLAGS_TTL_S = 5.0  # a flip by the orchestrator shows within 5 s; every catalog read was one Mongo round trip before


NEET_MIN_LIVE = 9  # P139 (root, iteration_150): a NEET chapter opens at 9 live sets; below it is "Coming soon" and refused


def neet_soon(ch: dict) -> bool:
    return ch.get("exam") == "NEET" and int(ch.get("set_count") or 0) < NEET_MIN_LIVE


def soon_error(ch: dict) -> str:
    return f"{ch['chapter_id']} is Coming soon: {int(ch.get('set_count') or 0)} live sets, NEET Match opens a chapter at {NEET_MIN_LIVE}"


async def neet_hidden(db=None, dev_ok: bool = True) -> bool:
    """P134 (REQ-13409): NEET's own Match content is in the DB/release while the NEET portal is OFF; until it opens no API serves it.
    dev_ok: the preview's dev override (DEV_ROUTES=1, never production) may open sessions/packs for a JRN-13402 check."""
    from features.colleges import mode
    return not (await portal_flags(db))["NEET"] and not (dev_ok and mode.dev_routes())


async def portal_flags(db=None) -> dict:
    """features.portal for the catalog: {"JEE": bool, "NEET": bool}, false unless the orchestrator set it."""
    import time
    shared = db is None or db is get_db()  # the app's own database (tests pass their own)
    if shared and _flags_memo[1] is not None and time.monotonic() - _flags_memo[0] < FLAGS_TTL_S:
        return dict(_flags_memo[1])
    doc = await (db if db is not None else get_db())[FLAGS].find_one({"flag": "portal"}, {"_id": 0})
    out = {e: bool((doc or {}).get(e, DEFAULT_PORTAL[e])) for e in EXAMS}
    if shared:
        _flags_memo[0], _flags_memo[1] = time.monotonic(), dict(out)
    return out


def set_portal(db, exam: str, on: bool, by: str) -> dict:
    """Orchestrator-only (CLI, sync pymongo). NEET stays off until NEET Match is ready (W18) unless explicitly forced."""
    now = datetime.now(timezone.utc)
    _flags_memo[1] = None  # an in-process flip shows at once (the CLI's flip shows within FLAGS_TTL_S)
    db[FLAGS].update_one({"flag": "portal"}, {"$set": {"flag": "portal", exam: on, "updated_at": now, "updated_by": by}}, upsert=True)
    db[FLAGS_LOG].insert_one({"flag": "portal", "exam": exam, "on": on, "by": by, "at": now})
    doc = db[FLAGS].find_one({"flag": "portal"}, {"_id": 0})
    return {e: bool(doc.get(e, DEFAULT_PORTAL[e])) for e in EXAMS}


# ---------------------------------------------------------------------------------------------------------------- history
E_AUTH = {401: {"content": {"application/json": {"example": ERR("unauthorized", "sign in or open the app as a guest first")}}}}


async def _titles(db, ids: set) -> dict:
    return {r["chapter_id"]: r.get("title") for r in await db[CHAPTERS].find({"chapter_id": {"$in": sorted(ids)}}, {"_id": 0, "chapter_id": 1, "title": 1}).to_list(len(ids) or 1)}


@router.get("/history", summary="The player's last finished timed rounds and the best per chapter (REQ-9506)",
            responses={**E_AUTH, 200: {"content": {"application/json": {"example": {"rounds": [{"session_id": "mr_…", "chapter_ids": ["jee-phy-11-laws-of-motion"],
                       "chapter_titles": ["Laws of Motion"], "level": 12, "score": 221, "stars": 3, "cleared": True, "time_bonus": 24, "finished_at": "2026-12-21T10:00:00+00:00"}],
                       "best": [{"chapter_ids": ["jee-phy-11-laws-of-motion"], "chapter_titles": ["Laws of Motion"], "score": 221, "stars": 3, "level": 12, "at": "…"}]}}}}})
async def history(limit: int = Query(5, ge=1, le=50, description="last N finished rounds (setup shows 5)"),
                  chapter: Optional[str] = Query(None, max_length=120, description="only rounds / bests that include this chapter"),
                  authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    db = get_db()
    await _indexes(db)
    q = {"player_id": who["player_id"], "status": "finished", "config.rules_version": {"$in": ["2.0.0", "3.0.0"]}, **({"chapter_ids": chapter} if chapter else {})}
    rows = await db[SESSIONS].find(q, {"_id": 0, "session_id": 1, "chapter_ids": 1, "config.level": 1, "verified": 1, "finished_at": 1, "replay_of": 1}).sort("finished_at", -1).limit(limit).to_list(limit)
    bq = {"player_id": who["player_id"], **({"chapter_key": {"$regex": f"(^|,){re.escape(chapter)}(,|$)"}} if chapter else {})}
    bests = await db[BEST].find(bq, {"_id": 0, "chapter_key": 1, "score": 1, "stars": 1, "level": 1, "at": 1}).sort("at", -1).limit(200).to_list(200)
    t = await _titles(db, {c for r in rows for c in r["chapter_ids"]} | {c for b in bests for c in b["chapter_key"].split(",")})
    iso = lambda d: (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).isoformat() if d else None  # noqa: E731
    return {"rounds": [{"session_id": r["session_id"], "chapter_ids": r["chapter_ids"], "chapter_titles": [t.get(c) for c in r["chapter_ids"]], "level": r["config"]["level"],
                        "score": r["verified"]["score"], "stars": r["verified"]["stars"], "cleared": r["verified"]["cleared"], "time_bonus": r["verified"].get("time_bonus", 0),
                        "finished_at": iso(r.get("finished_at")), "replay": bool(r.get("replay_of"))} for r in rows],
            "best": [{"chapter_ids": b["chapter_key"].split(","), "chapter_titles": [t.get(c) for c in b["chapter_key"].split(",")], "score": b.get("score", 0),
                      "stars": b.get("stars", 0), "level": b.get("level", 0), "at": iso(b.get("at"))} for b in bests]}


@router.get("/history/{session_id}", summary="One finished round of yours for Review: score, stars, time and its deck's sets (phase 120b, REQ-12004)",
            responses={**E_AUTH, 404: {"content": {"application/json": {"example": ERR("not_found", "no such round of yours")}}}})
async def round_review(session_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    from features.match.store import PACKS
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    db = get_db()
    r = await db[SESSIONS].find_one({"session_id": session_id, "player_id": who["player_id"], "status": "finished", "config.rules_version": {"$in": ["2.0.0", "3.0.0"]}},
                                    {"_id": 0, "session_id": 1, "chapter_ids": 1, "config": 1, "verified": 1, "finished_at": 1, "content_hashes": 1, "replay_of": 1})
    if not r:
        return err(404, "not_found", "no such round of yours")
    deck, done = r["config"]["deck_set_ids"], set(r["verified"].get("sets_completed") or [])
    by = {}
    for h in (r.get("content_hashes") or {}).values():  # the round's own (immutable) pack: what was played, even if since changed
        p = await db[PACKS].find_one({"content_hash": h}, {"_id": 0, "sets": 1}) or {}
        by.update({s["set_id"]: s for s in p.get("sets") or [] if s["set_id"] in deck})
    t = await _titles(db, set(r["chapter_ids"]))
    v = r["verified"]
    fin = r.get("finished_at")
    return {"session_id": r["session_id"], "chapter_ids": r["chapter_ids"], "chapter_titles": [t.get(c) for c in r["chapter_ids"]], "level": r["config"]["level"],
            "score": v["score"], "stars": v["stars"], "cleared": v["cleared"], "time_bonus": v.get("time_bonus", 0), "elapsed_ms": v.get("elapsed_ms", 0),
            "limit_ms": v.get("limit_ms"), "replay": bool(r.get("replay_of")), "finished_at": (fin if fin.tzinfo else fin.replace(tzinfo=timezone.utc)).isoformat() if fin else None,
            "sets": [{"set_id": i, "done": i in done, "anchor": (by.get(i) or {}).get("anchor", {}).get("text"),
                      "facts": [f["text"] for f in (by.get(i) or {}).get("fact_pool", [])][:6]} for i in deck]}


# ---------------------------------------------------------------------------------------------------------------- events
SET_ID = r"^[a-z0-9]{2,3}-[A-Za-z0-9_.-]{3,120}$"
CH_ID = r"^[a-z0-9-]{3,120}$"


class EventIn(BaseModel):
    """REQ-9511: no free text and no personal data - only the opaque Match player id (from the auth / guest header) is attached."""
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"kind": "round_end", "session_id": "mr_0123456789abcdef0123456789abcdef",
                              "chapter_ids": ["jee-phy-11-laws-of-motion"], "level": 12, "cleared": True, "stars": 3, "time_used_ms": 28400, "traps_hit": 0,
                              "sets_completed": ["mf-wc-phy11-lom-v3-001"], "sets_unfinished": [], "offline": False}]})
    kind: Literal["round_end"] = "round_end"
    session_id: Optional[str] = Field(None, pattern=r"^m[rs]_[0-9a-f]{32}$", description="the server round, if any (offline practice has none)")
    rules_version: Literal["2.0.0", "3.0.0"] = "3.0.0"
    chapter_ids: list[str] = Field(min_length=1, max_length=5)
    level: int = Field(ge=1, le=100)
    cleared: bool
    stars: int = Field(ge=0, le=3)
    time_used_ms: int = Field(ge=0, le=900_000)
    traps_hit: int = Field(ge=0, le=100)
    sets_completed: list[str] = Field(default_factory=list, max_length=40)
    sets_unfinished: list[str] = Field(default_factory=list, max_length=40)
    offline: bool = False


@router.post("/events", status_code=202, summary="A privacy-safe calibration event: chapter, level, outcome, time, traps, set ids (REQ-9511)",
             responses={**E_AUTH, 202: {"content": {"application/json": {"example": {"accepted": True, "event_id": "me_…", "duplicate": False}}}},
                        403: {"content": {"application/json": {"example": ERR("forbidden", "this session belongs to another player")}}},
                        422: {"description": "unknown fields, bad ids or out-of-range values (no free text is accepted)"},
                        429: {"content": {"application/json": {"example": ERR("rate_limited", "at most 60 events per hour")}}, "description": "Retry-After header set"}})
async def event(body: EventIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    if any(not re.match(CH_ID, c) for c in body.chapter_ids) or any(not re.match(SET_ID, s) for s in body.sets_completed + body.sets_unfinished):
        return err(422, "bad_ids", "chapter_ids and set ids must be Match ids")
    db = get_db()
    await _indexes(db)
    pid, now = who["player_id"], datetime.now(timezone.utc)
    if body.session_id:
        s = await db[SESSIONS].find_one({"session_id": body.session_id}, {"_id": 0, "player_id": 1})
        if s and s["player_id"] != pid:
            return err(403, "forbidden", "this session belongs to another player")
        dup = await db[EVENTS].find_one({"player_id": pid, "session_id": body.session_id}, {"_id": 0, "event_id": 1})
        if dup:  # idempotent: a retried send never double-counts a round
            return JSONResponse({"accepted": True, "event_id": dup["event_id"], "duplicate": True}, status_code=202)
    n = await db[EVENTS].count_documents({"player_id": pid, "at": {"$gte": now - timedelta(hours=1)}})
    if n >= EVENTS_PER_HOUR:
        return err(429, "rate_limited", f"at most {EVENTS_PER_HOUR} events per hour", headers={"Retry-After": "600"})
    eid = "me_" + uuid.uuid4().hex
    doc = {"event_id": eid, "player_id": pid, "at": now, **body.model_dump()}
    if not body.session_id:
        doc.pop("session_id")
    try:
        await db[EVENTS].insert_one(doc)
    except Exception:  # a concurrent duplicate of the same session's event
        dup = await db[EVENTS].find_one({"player_id": pid, "session_id": body.session_id}, {"_id": 0, "event_id": 1})
        if dup:
            return JSONResponse({"accepted": True, "event_id": dup["event_id"], "duplicate": True}, status_code=202)
        raise
    return JSONResponse({"accepted": True, "event_id": eid, "duplicate": False}, status_code=202)


# ---------------------------------------------------------------------------------------------------------------- open card
async def _resolve(db, cid: str) -> Optional[dict]:
    """A source card id -> its LIVE card: itself, else (retired) its alias_of chain, else the live card that lists it as an alias."""
    seen = set()
    c = await db["witcards"].find_one({"id": cid}, {"_id": 0, "id": 1, "chapter_id": 1, "title": 1, "hidden": 1, "alias_of": 1})
    while c and c.get("hidden") and c.get("alias_of") and c["alias_of"] not in seen and len(seen) < 4:
        seen.add(c["id"])
        c = await db["witcards"].find_one({"id": c["alias_of"]}, {"_id": 0, "id": 1, "chapter_id": 1, "title": 1, "hidden": 1, "alias_of": 1})
    if not c or c.get("hidden"):
        c = await db["witcards"].find_one({"aliases": cid, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "chapter_id": 1, "title": 1, "hidden": 1})
    return c if c and not c.get("hidden") else None


def _open(cid: str, c: dict, meta: dict) -> dict:
    return {"requested_card_id": cid, "card_id": c["id"], "chapter_id": c["chapter_id"], "chapter_title": meta.get("title"), "exam": meta.get("exam"),
            "subject": meta.get("subject"), "title": c.get("title"),
            "route": {"pathname": "/chapter-stories/[id]", "params": {"id": c["chapter_id"], "card": c["id"]}}}


@router.get("/cards", summary='"Open card": source Wit Card ids -> the live card, its chapter and the Chapter Stories route (REQ-9507)',
            responses={200: {"content": {"application/json": {"example": {"cards": [{"requested_card_id": "wc-phy11-lom-s03-01", "card_id": "wc-phy11-lom-02",
                       "chapter_id": "jee-phy-11-laws-of-motion", "chapter_title": "Laws of Motion", "exam": "JEE", "subject": "Physics", "title": "…",
                       "route": {"pathname": "/chapter-stories/[id]", "params": {"id": "jee-phy-11-laws-of-motion", "card": "wc-phy11-lom-02"}}}], "missing": []}}}},
                       422: {"content": {"application/json": {"example": ERR("bad_ids", "1-20 comma-separated card ids")}}}})
async def cards(ids: str = Query(..., max_length=2600, description="1-20 comma-separated source card ids (a set's source_card_ids)")):
    want = [i.strip() for i in ids.split(",") if i.strip()]
    if not 1 <= len(want) <= 20 or any(not CARD_ID.fullmatch(i) for i in want):
        return err(422, "bad_ids", "1-20 comma-separated card ids")
    db = get_db()
    from features.match.store import syllabus_chapters
    syl = syllabus_chapters()
    out, missing = [], []
    for cid in dict.fromkeys(want):
        c = await _resolve(db, cid)
        if c:
            out.append(_open(cid, c, syl.get(c["chapter_id"], {})))
        else:
            missing.append(cid)
    return {"cards": out, "missing": missing}


@router.get("/cards/{card_id}", summary='"Open card" for one source card id (REQ-9507)',
            responses={404: {"content": {"application/json": {"example": ERR("card_not_found", "no live Wit Card for x")}}}})
async def card(card_id: str):
    if not CARD_ID.fullmatch(card_id):
        return err(404, "card_not_found", f"no live Wit Card for {card_id}")
    db = get_db()
    c = await _resolve(db, card_id)
    if not c:
        return err(404, "card_not_found", f"no live Wit Card for {card_id}")
    from features.match.store import syllabus_chapters
    return _open(card_id, c, syllabus_chapters().get(c["chapter_id"], {}))


# ---------------------------------------------------------------------------------------------------------------- CLI
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    from features.match.store import sync_db
    a, db = sys.argv[1:], sync_db()
    if not a or a[0] == "show":
        doc = db[FLAGS].find_one({"flag": "portal"}, {"_id": 0}) or {}
        print({"portal": {e: bool(doc.get(e, DEFAULT_PORTAL[e])) for e in EXAMS}, "updated_at": str(doc.get("updated_at")), "updated_by": doc.get("updated_by")})
    elif a[0] == "set" and len(a) >= 3 and a[1] in EXAMS and a[2] in ("on", "off") and "--by" in a:
        if a[1] == "NEET" and a[2] == "on" and "--allow-neet" not in a:
            raise SystemExit("REFUSED: NEET Match portals stay off until NEET Match is ready (W18); pass --allow-neet to override")
        print({"portal": set_portal(db, a[1], a[2] == "on", a[a.index("--by") + 1])})
    else:
        raise SystemExit('usage: python -m features.match.portal show | set JEE|NEET on|off --by "<who: why>" [--allow-neet]')
