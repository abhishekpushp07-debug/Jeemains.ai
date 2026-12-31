"""Phase 91 (REQ-9111..9121, REQ-9124): Match API v1. Read-only content routes + sessions with server-side replay.
No rewards, XP, rank or streak effects: a session writes only to match_sessions. Errors: {"error": {"code", "message"}}."""
import asyncio
import base64
import gzip
import hashlib
import json
import os
import secrets
import uuid
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Header, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.match.engine import RULES_VERSION, MatchError, canon, make_config, replay, start, summary
from features.match.engine.v1 import RULES_TUNING
from features.match.engine.v2 import RULES_TUNING as TIMED, RULES_V2  # phase 140: timed rules 2.0.0 (tv6) + 3.0.0 (tv7)
from features.match import multi, rounds
from features.match.identity import NoPlayer, player
from features.match.store import CHAPTERS, PACKS, SESSIONS, SETS, syllabus_chapters

router = APIRouter(tags=["match-v1"])
HERE = os.path.dirname(__file__)
RULES_TEXT = open(os.path.join(HERE, "RULES_v1.md"), encoding="utf-8").read()
SCHEMA = json.load(open(os.path.join(HERE, "set_schema_v1.json")))
SESSION_TTL = timedelta(hours=24)
MAX_LOG = 5000  # swipes incl. no-ops; a game ends within 1,000 changed moves
PUBLIC = {"_id": 0, "imported_at": 0, "batch_id": 0, "migrated_from": 0}
_SCHEMA_KEYS = set(json.load(open(Path(__file__).with_name("set_schema_v1.json")))["properties"]) - {"imported_at", "batch_id", "migrated_from"}


def _public(x: dict) -> dict:
    """iteration_151: /sets serves exactly the published set schema. Review bookkeeping on the stored row (pending, reviewed,
    w10_fixed_at, audit_note, ...) never leaks into the API, and beyond_ncert is reduced to its display {source}."""
    out = {k: v for k, v in x.items() if k in _SCHEMA_KEYS}
    if x.get("beyond_ncert"):
        out["beyond_ncert"] = {"source": x["beyond_ncert"]["source"]}
    return out
ERR = lambda code, msg: {"error": {"code": code, "message": msg}}  # noqa: E731


def err(status: int, code: str, msg: str) -> JSONResponse:
    return JSONResponse(ERR(code, msg), status_code=status)


def _etag(*parts) -> str:
    return '"' + hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:32] + '"'


def _not_modified(request: Request, tag: str) -> Optional[Response]:
    inm = request.headers.get("if-none-match")
    if inm and tag in [t.strip() for t in inm.split(",")]:
        return Response(status_code=304, headers={"ETag": tag})
    return None


async def _chapter(chapter: str) -> Optional[dict]:
    from features.match.portal import neet_hidden
    ch = await get_db()[CHAPTERS].find_one({"chapter_id": chapter}, {"_id": 0})
    return None if ch and ch.get("exam") == "NEET" and await neet_hidden() else ch


E_UNKNOWN = {404: {"description": "Unknown chapter", "content": {"application/json": {"example": ERR("unknown_chapter", "no Match content for chapter x")}}}}


# ---------------------------------------------------------------------------------------------------------------- content
@router.get("/catalog", summary="Exams -> subjects -> chapters with Match set counts and content ceilings",
            responses={200: {"content": {"application/json": {"example": {"rules_version": "1.0.1", "features": {"multi_chapter": True, "portal": {"JEE": False, "NEET": False}}, "exams": [{"exam": "JEE", "set_count": 76, "subjects": [
                {"subject": "Physics", "set_count": 29, "chapters": [{"chapter_id": "jee-phy-11-laws-of-motion", "title": "Laws of Motion", "class": "Class 11",
                 "set_count": 29, "question_sets": 3, "content_ceiling": 70, "content_hash": "sha256:…"}]}, {"subject": "Mathematics", "set_count": 0, "chapters": []}]}]}}}}})
async def catalog(request: Request):
    rows = await get_db()[CHAPTERS].find({"set_count": {"$gt": 0}}, {"_id": 0, "updated_at": 0}).sort([("order", 1), ("chapter_id", 1)]).to_list(2000)
    from features.match.portal import portal_flags
    flags = await portal_flags(get_db())  # phase 95 (REQ-9501/9502): server-driven Home portals, default off; flipping it changes the ETag
    if not flags["NEET"]:  # P134: NEET's own content stays out of the catalog (Home keeps "Match · Soon") until the portal opens
        rows = [r for r in rows if r.get("exam") != "NEET"]
    from features.match.portal import NEET_MIN_LIVE, neet_soon
    for r in rows:  # P139: a NEET chapter under 9 live sets is listed as Coming soon (set_count 0; its count kept in live_sets)
        if neet_soon(r):
            r.update(live_sets=r["set_count"], set_count=0, coming_soon=True, opens_at=NEET_MIN_LIVE)
    tag = _etag("catalog", RULES_VERSION, json.dumps(flags, sort_keys=True), *[r["content_hash"] for r in rows])
    if (nm := _not_modified(request, tag)):
        return nm
    syl = syllabus_chapters()
    subjects: dict = {}
    for meta in syl.values():  # every syllabus subject appears (0 sets until content lands)
        subjects.setdefault(meta["exam"], {}).setdefault(meta["subject"], [])
    for r in rows:
        subjects.setdefault(r.get("exam") or "JEE", {}).setdefault(r.get("subject") or "Other", []).append(
            {**{k: r.get(k) for k in ("chapter_id", "title", "class", "set_count", "question_sets", "content_ceiling", "content_hash")},
             **{k: r[k] for k in ("coming_soon", "live_sets", "opens_at") if k in r}})
    exams = [{"exam": e, "set_count": sum(c["set_count"] for ch in subs.values() for c in ch),
              "subjects": [{"subject": s, "set_count": sum(c["set_count"] for c in ch), "chapters": ch} for s, ch in subs.items()]} for e, subs in subjects.items()]
    return JSONResponse({"rules_version": RULES_VERSION, "features": {"multi_chapter": True, "portal": flags}, "exams": exams}, headers={"ETag": tag})


def _cursor(level: int, set_id: str) -> str:
    return base64.urlsafe_b64encode(json.dumps([level, set_id]).encode()).decode().rstrip("=")


def _uncursor(c: str):
    try:
        lv, sid = json.loads(base64.urlsafe_b64decode(c + "=" * (-len(c) % 4)))
        return int(lv), str(sid)
    except Exception:  # noqa: BLE001
        return None


@router.get("/sets", summary="A chapter's published sets: filter by level range and kind; cursor pages; ETag",
            responses={**E_UNKNOWN, 304: {"description": "Not modified (If-None-Match matched the ETag)"},
                       200: {"content": {"application/json": {"example": {"chapter": "jee-phy-11-laws-of-motion", "schema": "match-set-v1", "count": 2,
                             "content_hash": "sha256:…", "next_cursor": "WzQwLCAibWQtLi4uIl0", "items": [{"set_id": "md-…", "kind": "formula", "level": 35,
                             "anchor": {"text": "F⃗ = ma⃗", "level": 35, "why": "…"}, "fact_pool": ["…"], "learned_line": "…"}]}}}}})
async def sets(request: Request, chapter: str = Query(..., examples=["jee-phy-11-laws-of-motion"]), level_min: int = Query(1, ge=1, le=100),
               level_max: int = Query(100, ge=1, le=100), kind: Optional[Literal["formula", "concept", "process", "structure", "question", "value"]] = None,
               limit: int = Query(20, ge=1, le=100), cursor: Optional[str] = None):
    ch = await _chapter(chapter)
    if not ch or not ch.get("set_count"):
        return err(404, "unknown_chapter", f"no Match content for chapter {chapter}")
    tag = _etag("sets", ch["content_hash"], level_min, level_max, kind, limit, cursor)
    if (nm := _not_modified(request, tag)):
        return nm
    q: dict = {"chapter_id": chapter, "status": "published", "level": {"$gte": level_min, "$lte": level_max}}
    if kind:
        q["kind"] = kind
    if cursor:
        c = _uncursor(cursor)
        if not c:
            return err(400, "bad_cursor", "cursor is not valid")
        q["$or"] = [{"level": {"$gt": c[0]}}, {"level": c[0], "set_id": {"$gt": c[1]}}]
        q["level"]["$gte"] = max(level_min, c[0])
    items = [_public(x) for x in await get_db()[SETS].find(q, PUBLIC).sort([("level", 1), ("set_id", 1)]).limit(limit + 1).to_list(limit + 1)]
    more = len(items) > limit
    items = items[:limit]
    body = {"chapter": chapter, "schema": "match-set-v1", "content_hash": ch["content_hash"], "count": len(items), "items": items,
            "next_cursor": _cursor(items[-1]["level"], items[-1]["set_id"]) if more else None}
    return JSONResponse(body, headers={"ETag": tag})


@router.get("/packs/{chapter}", summary="A chapter's whole published content as one gzip pack with a version hash",
            responses={**E_UNKNOWN, 304: {"description": "Not modified"}, 200: {"content": {"application/gzip": {}},
                       "description": "gzip of {chapter, rules_version, schema, version, content_ceiling, sets}; headers ETag and X-Match-Pack-Version = version"}})
async def pack(request: Request, chapter: str):
    ch = await _chapter(chapter)
    if not ch or not ch.get("set_count"):
        return err(404, "unknown_chapter", f"no Match content for chapter {chapter}")
    tag = '"' + ch["content_hash"] + '"'
    if (nm := _not_modified(request, tag)):
        return nm
    p = await get_db()[PACKS].find_one({"content_hash": ch["content_hash"]}, {"_id": 0})
    sets_ = [_public(x) for x in p["sets"]]  # iteration_151: the stored pack rows keep review bookkeeping; serve the schema only
    body = {"chapter": chapter, "rules_version": RULES_VERSION, "schema": "match-set-v1", "version": ch["content_hash"],
            "content_ceiling": ch["content_ceiling"], "sets": sets_}
    raw = gzip.compress(json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8"), mtime=0)
    return Response(raw, media_type="application/gzip", headers={"ETag": tag, "X-Match-Pack-Version": ch["content_hash"],
                                                                 "Content-Disposition": f'attachment; filename="{chapter}.match.json.gz"'})


@router.get("/schema", summary="The Match content JSON schema (set v1)",
            responses={200: {"content": {"application/json": {"example": {"schema_version": "match-set-v1", "schema": {"title": "Match set v1 (rules 1.0.0)"}}}}}})
async def schema():
    return {"schema_version": "match-set-v1", "schema": SCHEMA}


@router.get("/rules", summary="The Match rules document and its semver",
            responses={200: {"content": {"application/json": {"example": {"rules_version": "1.0.1", "tuning": 5, "supported": {"1.0.0": 4, "1.0.1": 5}, "sha256": "…", "text": "# Match rules v1.0.1 …"}}}}})
async def rules(version: Optional[str] = Query(None, description='"2.0.0" for the timed-round rules (RULES_v2.md)')):
    if version in TIMED:
        t = open(os.path.join(os.path.dirname(__file__), "RULES_v2.md"), encoding="utf-8").read()
        return {"rules_version": version, "tuning": TIMED[version], "supported": {**RULES_TUNING, **TIMED}, "format": "markdown", "sha256": hashlib.sha256(t.encode()).hexdigest(), "text": t}
    return {"rules_version": RULES_VERSION, "tuning": RULES_TUNING[RULES_VERSION], "supported": RULES_TUNING, "format": "markdown", "sha256": hashlib.sha256(RULES_TEXT.encode()).hexdigest(), "text": RULES_TEXT}


# ---------------------------------------------------------------------------------------------------------------- sessions
class StartIn(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"chapter_id": "jee-phy-11-laws-of-motion", "level": 40},
                                                                            {"chapter_ids": ["jee-phy-11-laws-of-motion", "jee-phy-11-motion-in-a-plane"], "level": 40}]})
    chapter_id: Optional[str] = Field(None, max_length=120, description="one chapter (as before); or use chapter_ids")
    chapter_ids: Optional[list[str]] = Field(None, min_length=1, max_length=5, description="1-5 chapters: one merged pool (packs stay per chapter; "
                                             "the config carries the sorted chapter_ids, the combined content_hash and excluded_set_ids)")
    level: int = Field(ge=1, le=100)
    rules_version: Optional[str] = Field(None, description='"2.0.0" = a timed round (deck, clock, undo / hint, stars); default the 1.0.x session')
    revise: Optional[bool] = Field(None, description='phase 98a, 2.0.0 only: a Revise round - due sets first (oldest due first), topped up from the normal window; pinned as config.revise')
    replay_of: Optional[str] = Field(None, pattern=r"^mr_[0-9a-f]{32}$", description="phase 120b, 2.0.0 only: play this finished round of yours again (same chapters, "
                                     "level, deck and seed) as fresh practice; chapter_id(s) and level are taken from it")


class ClientSummary(BaseModel):
    model_config = ConfigDict(extra="ignore")
    score: Optional[int] = None
    moves: Optional[int] = None
    sets_completed: Optional[list[str]] = None
    traps: Optional[int] = None
    lives_used: Optional[int] = None


class FinishIn(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"log": {"rules_version": "1.0.1", "config": {"rules_version": "1.0.1", "tuning": 5,
        "rows": 5, "cols": 5, "lives": 5, "seed": 123456789, "level": 40, "chapter_id": "jee-phy-11-laws-of-motion", "content_hash": "sha256:…"}, "moves": "ULDRRU", "n": 6},
        "summary": {"score": 120, "moves": 6, "sets_completed": ["md-…"], "traps": 0, "lives_used": 0}}]})
    log: dict
    summary: ClientSummary = ClientSummary()


async def _who(authorization, x_guest_id):
    try:
        return await player(authorization, x_guest_id)
    except NoPlayer:
        return None


E_AUTH = {401: {"content": {"application/json": {"example": ERR("unauthorized", "sign in or open the app as a guest first")}}}}


@router.post("/sessions", status_code=201, summary="Start a Match session: server seed, config and the dealt set ids (no rewards)",
             responses={**E_UNKNOWN, **E_AUTH, 201: {"content": {"application/json": {"example": {"session_id": "ms_…", "seed": 123456789, "expires_at": "…",
                        "config": {"rules_version": "1.0.1", "tuning": 5, "rows": 5, "cols": 5, "lives": 5, "seed": 123456789, "level": 40,
                        "chapter_id": "jee-phy-11-laws-of-motion", "content_hash": "sha256:…"}, "dealt_set_ids": ["md-…"], "opening_set_ids": ["md-…"]}}}}})
async def start_session(body: StartIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    replay = None
    if body.replay_of:  # phase 120b (REQ-12003): the same round again, as practice
        replay = await get_db()[SESSIONS].find_one({"session_id": body.replay_of, "player_id": who["player_id"], "config.rules_version": {"$in": list(TIMED)}, "status": "finished"}, {"_id": 0})
        if not replay:
            return err(404, "not_found", "no such round of yours")
        body.chapter_id, body.chapter_ids, body.level, body.rules_version, body.revise = None, replay["chapter_ids"], replay["config"]["level"], RULES_V2, None
    if (body.chapter_id is None) == (body.chapter_ids is None):
        return err(422, "chapter_required", "pass exactly one of chapter_id or chapter_ids (1-5)")
    ids = sorted(set(body.chapter_ids or [body.chapter_id]))
    chs = []
    for cid in ids:
        ch = await _chapter(cid)
        if not ch or not ch.get("set_count"):
            return err(404, "unknown_chapter", f"no Match content for chapter {cid}")
        from features.match.portal import neet_soon, soon_error
        if neet_soon(ch):
            return err(409, "chapter_coming_soon", soon_error(ch))
        chs.append(ch)
    packs = [{"chapter": ch["chapter_id"], "content_hash": ch["content_hash"],
              "sets": (await get_db()[PACKS].find_one({"content_hash": ch["content_hash"]}, {"_id": 0, "sets": 1}))["sets"]} for ch in chs]
    if len(ids) == 1:  # unchanged single-chapter session
        cfg, content, level = make_config(secrets.randbits(32), body.level, ids[0], content_hash=chs[0]["content_hash"]), packs[0]["sets"], body.level
    else:  # merged pool; content ceiling = the lowest chosen chapter's (the engine's own min(level, ceiling) then lands on it)
        excluded = multi.exclusions(packs)
        level = min(body.level, *[int(ch.get("content_ceiling") or 100) for ch in chs])
        cfg = make_config(secrets.randbits(32), level, ids[0], content_hash=multi.combined_hash(packs, excluded), chapter_ids=ids, excluded_set_ids=excluded)
        content = multi.merged(packs, excluded)
    if body.rules_version in TIMED:  # phase 140: "2.0.0" or "3.0.0" asks for a timed round; new rounds play RULES_V2
        return await rounds.start(who, ids, chs, cfg, content, level, revise=bool(body.revise), replay=replay)
    if body.revise:
        return err(422, "revise_needs_v2", 'revise rounds are rules 2.0.0 timed rounds (rules_version "2.0.0")')
    if body.rules_version not in (None, RULES_VERSION):
        return err(409, "rules_version_mismatch", f"sessions play rules {RULES_VERSION} or 2.0.0")
    s, _ = await asyncio.to_thread(start, cfg, content)
    now = datetime.now(timezone.utc)
    sid = "ms_" + uuid.uuid4().hex
    await get_db()[SESSIONS].insert_one({"session_id": sid, "player_id": who["player_id"], "player_kind": who["kind"], "chapter_id": ids[0], "chapter_ids": ids,
                                         "content_hashes": {ch["chapter_id"]: ch["content_hash"] for ch in chs},
                                         "config": cfg, "status": "open", "created_at": now, "expires_at": now + SESSION_TTL})
    return JSONResponse({"session_id": sid, "seed": cfg["seed"], "config": cfg, "dealt_set_ids": s["pool"], "opening_set_ids": s["started"],
                         "requested_level": body.level, "expires_at": (now + SESSION_TTL).isoformat()}, status_code=201)


def _verify(log: dict, content: list) -> dict:
    s, _ = replay(log, content, keep_events=False)
    sm = summary(s, content)
    return {"score": s["score"], "moves": s["moves"], "over": s["over"] or None, "lives_used": sm["livesUsed"],
            "sets_completed": [c["set"] for c in s["completed"]], "traps": len(s["traps"]), "rescues": len(s["rescues"]),
            "state_sha256": hashlib.sha256(canon(s).encode("utf-8")).hexdigest()}


@router.post("/sessions/{session_id}/finish", summary="Finish a session: the server replays the move log and stores the verified result (no rewards)",
             responses={**E_AUTH, 200: {"content": {"application/json": {"example": {"session_id": "ms_…", "status": "finished", "flags": ["client_mismatch"],
                        "verified": {"score": 120, "moves": 6, "over": None, "lives_used": 0, "sets_completed": [], "traps": 0, "rescues": 0, "state_sha256": "…"}}}}},
                        403: {"content": {"application/json": {"example": ERR("forbidden", "this session belongs to another player")}}},
                        404: {"content": {"application/json": {"example": ERR("not_found", "no such session")}}},
                        409: {"content": {"application/json": {"example": ERR("already_finished", "this session was already finished")}},
                              "description": "already_finished or rules_version_mismatch"},
                        410: {"content": {"application/json": {"example": ERR("expired", "sessions must be finished within 24 h")}}},
                        422: {"content": {"application/json": {"example": ERR("config_mismatch", "the log's config is not this session's")}},
                              "description": "config_mismatch, bad_moves, bad_log, bad_timer or (2.0.0) log_too_long: more entries than time limit + extensions ÷ 80 ms"}})
async def finish_session(session_id: str, body: FinishIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    db = get_db()
    doc = await db[SESSIONS].find_one({"session_id": session_id}, {"_id": 0})
    if not doc:
        return err(404, "not_found", "no such session")
    if doc["player_id"] != who["player_id"]:
        return err(403, "forbidden", "this session belongs to another player")
    if doc["status"] != "open":
        if doc["config"].get("rules_version") in TIMED and doc["status"] == "finished":
            return await rounds.duplicate(doc, body.log, who)  # Phase 113 (REQ-11310): the same log again -> the first answer
        return err(409, "already_finished", "this session was already finished")
    exp = doc["expires_at"] if doc["expires_at"].tzinfo else doc["expires_at"].replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > exp:
        return err(410, "expired", "sessions must be finished within 24 h")
    log = body.log
    want = doc["config"]["rules_version"]
    if want in TIMED:
        return await rounds.finish(doc, log, who)
    if log.get("rules_version") != want or (log.get("config") or {}).get("rules_version") != want:
        return err(409, "rules_version_mismatch", f"log rules {log.get('rules_version')}, this session plays rules {want}")
    if log.get("config") != doc["config"]:
        return err(422, "config_mismatch", "the log's config is not this session's (seed, level, content and board are server-chosen)")
    if not isinstance(log.get("moves"), str) or len(log["moves"]) > MAX_LOG:
        return err(422, "bad_moves", f"moves must be a string of at most {MAX_LOG} swipes")
    hashes = doc.get("content_hashes") or {doc["chapter_id"]: doc["config"]["content_hash"]}
    packs = [{"chapter": c, "sets": (await db[PACKS].find_one({"content_hash": h}, {"_id": 0, "sets": 1}))["sets"]} for c, h in hashes.items()]
    content = multi.merged(packs, doc["config"].get("excluded_set_ids") or [])
    try:
        v = await asyncio.to_thread(_verify, log, content)
    except MatchError as e:
        return err(409 if e.code == "rules_version_mismatch" else 422, e.code, str(e))
    cs = body.summary.model_dump(exclude_none=True)
    diff = sorted(k for k, val in cs.items() if val != v.get(k))
    flags = (["client_mismatch"] if diff else []) + ([] if v["over"] else ["not_over"])
    res = await db[SESSIONS].update_one({"session_id": session_id, "status": "open"}, {"$set": {
        "status": "finished", "finished_at": datetime.now(timezone.utc), "verified": v, "client_summary": cs, "mismatch_fields": diff, "flags": flags,
        "log": {"moves": log["moves"], "n": log.get("n")}}})
    if not res.modified_count:  # a concurrent finish won
        return err(409, "already_finished", "this session was already finished")
    return {"session_id": session_id, "status": "finished", "flags": flags, "mismatch_fields": diff, "verified": v}
