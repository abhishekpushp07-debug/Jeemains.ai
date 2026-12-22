"""Phase 98a (Match W9, REQ-9801..9808, 9814..9817, 9821): learning depth - backend only, $0.

Outcomes: on every VERIFIED round finish (solo 2.0.0, duel / room / cup seat), the server replays the log once more with the same engine
steps replay_round uses and derives, per dealt fact of every started set: merged (absorbed into its own anchor, net of a successful
undo), trapped (with the trapSet it was wrongly matched into; traps are never undoable) and unfinished (its set was started but not
completed and the fact was never merged). The engine and its goldens are untouched: this walks engine.v2.step, it changes no rule.
  per set: "trapped" (any of its facts trapped) > "unfinished" (started, not completed) > "clean" (completed, no trap).
Storage per player (player_id): match_fact_stats (counts per fact), match_set_srs (Leitner state per set), match_learning_refs (one row
per session / seat ref: the idempotency key and the stored outcomes). Unverified rounds never reach this module.

Leitner (CTO 22 Dec): boxes 1..5 = 1 / 3 / 7 / 16 / 35 IST days on the RF QA-shiftable day clock (features.daily.clock, imported
the way boards do; `python -m features.daily.qa_clock +1d` moves it on the preview only).
  trapped / unfinished -> box 1, due the next IST day (entry, or reset from any box, or after graduation);
  clean on a queued set: due (due_day <= today) -> one box up, due today + that box's interval; out of box 5 -> graduated;
                         not yet due -> keeps its box and due day (history only);
  clean on a set that never failed -> no row (it never enters the queue).
Reports + auto-pause (REQ-9814..9817): one per player per tile, 20 per IST day per player; 3 distinct non-test players (Match boards
rule incl. "tscheck") on one tile pause its set in match_paused_sets, and every deck builder (solo, revise, duels, rooms, cups, Cup
Night) leaves paused sets out. Owner review: python -m features.match.reports."""
import asyncio
import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.daily import clock as dclock
from features.match.engine.v2 import deck_content, finish_round, start_round, step
from features.match.store import SETS

SRS, FACTS, REFS = "match_set_srs", "match_fact_stats", "match_learning_refs"
REPORTS, PAUSED, AUDIT = "match_reports", "match_paused_sets", "match_report_audit"
BOXES = (1, 3, 7, 16, 35)
HISTORY, REPORTS_PER_DAY, PAUSE_AT = 10, 20, 3
REASONS = ("wrong_fact", "wrong_match", "typo_symbol", "unclear", "other")
log = logging.getLogger("match.learning")
router = APIRouter(prefix="/learning", tags=["match-v1-learning"])


# ---------------------------------------------------------------------------------------------------------------- outcomes
def outcomes(log_: dict, content: list) -> dict:
    """the server replay's per-fact / per-set outcomes of a log that has ALREADY been verified (same steps as replay_round)"""
    cfg = log_["config"]
    c = deck_content(cfg, content)
    r, _ = start_round(cfg, content)
    merged: set = set()
    undo_to = None  # the merged set as it was when r["prev"] was taken (a successful undo returns to it)
    for i, ch in enumerate(log_["moves"]):
        before, had = r, set(merged)
        r, ev = step(r, ch, log_["ms"][i], c)
        if any(e["t"] == "undo" and e.get("ok") for e in ev):
            merged, undo_to = set(undo_to or ()), None
            continue
        merged |= {(e["set"], e["factId"]) for e in ev if e["t"] == "merge"}
        if r["prev"] is None:
            undo_to = None
        elif r["prev"] is not before["prev"]:
            undo_to = had
    r, _ = finish_round(r, log_["tail_ms"])
    s = r["session"]
    done = {x["set"] for x in s["completed"]}
    traps: dict = {}
    for t in s["traps"]:
        traps.setdefault((t["set"], t["factId"]), []).append(t["trapSet"])
    facts, sets = [], {}
    for sid in sorted(set(s["started"])):
        for fid in s["facts"].get(sid, []):
            m = (sid, fid) in merged
            facts.append({"set_id": sid, "fact_id": fid, "merged": m, "trapped": len(traps.get((sid, fid), [])), "trap_sets": traps.get((sid, fid), []),
                          "unfinished": sid not in done and not m})
        sets[sid] = "trapped" if any(k[0] == sid for k in traps) else "unfinished" if sid not in done else "clean"
    return {"sets": sets, "facts": facts}


# ---------------------------------------------------------------------------------------------------------------- Leitner
def add_days(day: str, n: int) -> str:
    return (datetime.strptime(day, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")


def leitner(doc: Optional[dict], result: str, today: str) -> Optional[dict]:
    """the next {box, due_day, status} for one set after one verified result; None = no row (a clean set that never failed)"""
    if result in ("trapped", "unfinished"):
        return {"box": 1, "due_day": add_days(today, BOXES[0]), "status": "queued"}
    if not doc:
        return None
    if doc.get("status") != "queued" or doc["due_day"] > today:  # graduated stays graduated; early clears keep their box
        return {"box": doc.get("box"), "due_day": doc.get("due_day"), "status": doc.get("status")}
    if doc["box"] >= len(BOXES):
        return {"box": None, "due_day": None, "status": "graduated"}
    return {"box": doc["box"] + 1, "due_day": add_days(today, BOXES[doc["box"]]), "status": "queued"}


async def today() -> str:
    return dclock.day_of(await dclock.now())


async def ensure_indexes(db=None) -> None:
    db = db if db is not None else get_db()
    await db[SRS].create_index([("player_id", 1), ("set_id", 1)], unique=True, name="one_per_set")
    await db[SRS].create_index([("player_id", 1), ("status", 1), ("chapter_id", 1), ("due_day", 1)], name="due")
    await db[FACTS].create_index([("player_id", 1), ("set_id", 1), ("fact_id", 1)], unique=True, name="one_per_fact")
    await db[REPORTS].create_index([("player_id", 1), ("tile_key", 1)], unique=True, name="one_per_tile")
    await db[REPORTS].create_index([("player_id", 1), ("day", 1)], name="per_day")
    await db[REPORTS].create_index([("tile_key", 1), ("test_player", 1)], name="by_tile")
    await db[PAUSED].create_index([("set_id", 1)], unique=True, name="one_per_set")
    await db[PAUSED].create_index([("status", 1)], name="status")


@router.on_event("startup")
async def _indexes():
    try:
        await ensure_indexes()
    except Exception:  # noqa: BLE001
        log.exception("learning indexes")


async def record(who: dict, ref: str, log_: dict, content: list, db=None) -> Optional[dict]:
    """idempotent per ref; call ONLY after the finish was verified. Returns the outcomes (None on a repeat). db: the caller's handle."""
    db = db if db is not None else get_db()
    pid = who["player_id"]
    if await db[REFS].find_one({"_id": ref}, {"_id": 1}):
        return None
    out = await asyncio.to_thread(outcomes, log_, content)
    day = await today()
    try:
        await db[REFS].insert_one({"_id": ref, "player_id": pid, "day": day, "at": datetime.now(timezone.utc), **out})
    except DuplicateKeyError:
        return None
    by = {x["set_id"]: x for x in content}
    now = datetime.now(timezone.utc)
    for f in out["facts"]:
        await db[FACTS].update_one({"player_id": pid, "set_id": f["set_id"], "fact_id": f["fact_id"]},
                                   {"$set": {"chapter_id": by[f["set_id"]].get("chapter_id"), "last_at": now},
                                    "$inc": {"seen": 1, "merged": int(f["merged"]), "trapped": f["trapped"], "unfinished": int(f["unfinished"])}}, upsert=True)
    for sid, res in out["sets"].items():
        doc = await db[SRS].find_one({"player_id": pid, "set_id": sid})
        nxt = leitner(doc, res, day)
        if nxt is None:
            continue
        x = by[sid]
        await db[SRS].update_one({"player_id": pid, "set_id": sid}, {
            "$set": {**nxt, "chapter_id": x.get("chapter_id"), "anchor": (x.get("anchor") or {}).get("text"), "last_result": res, "last_day": day, "updated_at": now},
            "$push": {"history": {"$each": [{"day": day, "result": res, "ref": ref}], "$slice": -HISTORY}}}, upsert=True)
    return out


async def record_safe(who: dict, ref: str, log_: dict, content: list, db=None) -> None:
    """the finish hooks: learning never changes a finish's result or response (REQ-9820)"""
    try:
        await record(who, ref, log_, content, db)
    except Exception:  # noqa: BLE001
        log.exception("learning.record failed for %s", ref)


# ---------------------------------------------------------------------------------------------------------------- decks
async def paused_ids(db=None) -> set:
    return set(await (db if db is not None else get_db())[PAUSED].distinct("set_id", {"status": "paused"}))


async def dealable(content: list, db=None) -> list:
    """every deck builder's content minus paused sets (the replay keeps using the pinned pack: decks only ever name dealt sets)"""
    p = await paused_ids(db)
    return [x for x in content if x["set_id"] not in p] if p else content


async def _due_rows(pid: str, chapter_ids: list, day: str, db=None) -> list:
    db = db if db is not None else get_db()
    rows = await db[SRS].find({"player_id": pid, "status": "queued", "chapter_id": {"$in": chapter_ids}, "due_day": {"$lte": day}},
                              {"_id": 0, "set_id": 1, "anchor": 1, "box": 1, "due_day": 1}).sort([("due_day", 1), ("set_id", 1)]).to_list(500)
    if not rows:
        return rows
    p = await paused_ids(db)
    live = set(await db[SETS].distinct("set_id", {"set_id": {"$in": [r["set_id"] for r in rows]}, "status": "published"}))
    return [r for r in rows if r["set_id"] in live and r["set_id"] not in p]


async def due_ids(pid: str, chapter_ids: list, content_ids: set, db=None) -> list:
    """the revise deck's head: due set ids, oldest due first, that this round's content can deal"""
    return [r["set_id"] for r in await _due_rows(pid, chapter_ids, await today(), db) if r["set_id"] in content_ids]


# ---------------------------------------------------------------------------------------------------------------- routes
def err(status: int, code: str, msg: str):
    return JSONResponse({"error": {"code": code, "message": msg}}, status_code=status)


async def _who(authorization, x_guest_id):
    from features.match.duels.api import _who as who_of
    return await who_of(authorization, x_guest_id)


async def _open(chapter_ids: list) -> bool:
    """the same gate as every Match route: the exam's portal flag (or the preview-only DEV_ROUTES)"""
    from features.match.duels.api import _gate
    from features.match.store import CHAPTERS
    exams = await get_db()[CHAPTERS].distinct("exam", {"chapter_id": {"$in": chapter_ids}})
    return bool(exams) and all([await _gate(e) for e in exams])


@router.get("/due", summary="Your Match revision queue for these chapters: sets due today (IST, oldest first) and the next due day")
async def due(chapter_ids: str = Query(..., description="comma-separated chapter ids (1-5)"), authorization: Optional[str] = Header(None),
              x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    ids = sorted({c.strip() for c in chapter_ids.split(",") if c.strip()})
    if not 1 <= len(ids) <= 5:
        return err(422, "chapter_required", "pass 1-5 chapter ids")
    if not await _open(ids):
        return err(404, "not_available", "Match is not open for these chapters yet")
    day = await today()
    rows = await _due_rows(who["player_id"], ids, day)
    nxt = await get_db()[SRS].find_one({"player_id": who["player_id"], "status": "queued", "chapter_id": {"$in": ids}, "due_day": {"$gt": day}},
                                       {"_id": 0, "due_day": 1}, sort=[("due_day", 1)])
    return {"due_count": len(rows), "due_sets": rows, "next_due_day": nxt and nxt["due_day"], "today": day}


class ReportIn(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"set_id": "md-…", "fact_id": "md-….f1", "reason": "typo_symbol", "note": "x̄ shows as x"}]})
    set_id: str = Field(max_length=120)
    tile_id: Optional[str] = Field(None, max_length=160, description='a fact id, or "anchor" (alias of fact_id / anchor)')
    fact_id: Optional[str] = Field(None, max_length=160)
    anchor: Optional[bool] = Field(None, description="true = the set's anchor tile")
    reason: Literal["wrong_fact", "wrong_match", "typo_symbol", "unclear", "other"]
    note: Optional[str] = Field(None, max_length=200)


@router.post("/report", status_code=201, summary="Report one tile (one per player per tile, 20 per IST day); 3 real reporters pause its set")
async def report(body: ReportIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    from features.match.boards import is_test_player
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    db = get_db()
    tile = body.fact_id or body.tile_id or ("anchor" if body.anchor else None)
    if not tile:
        return err(422, "tile_required", "pass fact_id, tile_id or anchor: true")
    x = await db[SETS].find_one({"set_id": body.set_id}, {"_id": 0, "set_id": 1, "chapter_id": 1, "fact_pool.fact_id": 1})
    if not x or (tile != "anchor" and tile not in {f["fact_id"] for f in x.get("fact_pool", [])}):
        return err(404, "unknown_tile", "no such tile in that set")
    if not await _open([x["chapter_id"]]):
        return err(404, "not_available", "Match is not open for this chapter yet")
    key, day, pid = f"{body.set_id}:{tile}", await today(), who["player_id"]
    if await db[REPORTS].find_one({"player_id": pid, "tile_key": key}, {"_id": 1}):
        return err(409, "already_reported", "You already reported this tile")
    if await db[REPORTS].count_documents({"player_id": pid, "day": day}) >= REPORTS_PER_DAY:
        return err(429, "report_limit", "Report limit reached for today")
    test = await is_test_player(who["uid"])
    rid = "mrp_" + uuid.uuid4().hex
    try:
        await db[REPORTS].insert_one({"report_id": rid, "player_id": pid, "test_player": test, "set_id": body.set_id, "chapter_id": x.get("chapter_id"),
                                      "tile": tile, "tile_key": key, "reason": body.reason, "note": (body.note or "").strip() or None, "day": day,
                                      "at": datetime.now(timezone.utc), "resolved": None})
    except DuplicateKeyError:
        return err(409, "already_reported", "You already reported this tile")
    if not test:
        real = await db[REPORTS].distinct("player_id", {"tile_key": key, "test_player": False, "resolved": None})
        if len(real) >= PAUSE_AT:
            await db[PAUSED].update_one({"set_id": body.set_id}, {"$set": {"status": "paused", "chapter_id": x.get("chapter_id"), "tile_key": key, "reporters": len(real),
                                                  "paused_at": datetime.now(timezone.utc)}}, upsert=True)
    return JSONResponse({"report_id": rid, "status": "received", "message": "Thanks — we'll check this tile."}, status_code=201)
