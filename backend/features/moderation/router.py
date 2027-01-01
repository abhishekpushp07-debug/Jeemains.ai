"""Phase 144 (REQ-14404..14412): player Report + Block.

- Report: a reason (Abusive name, Cheating, Spam, Other) + optional note (<= 200 chars), 20 a day per reporter,
  one per target. Stored in `rf_reports` (reporter in `uid`, so account deletion erases the reports it sent;
  reports about a deleted player keep only `target_uid`).
- Block: the existing `rf_blocks` rows (blocker `uid`, blocked `bid`), so duels, rooms, gangs and the trophy circle
  already refuse both ways; friend requests now too (features/duels/social.py add_friend).
- Signed-in players only (a guest gets 401 "Sign in ..."). The owner lists the latest reports with X-Owner-Token.
"""
import re
import time
from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.duels import social
from features.duels.gangs import MASKS, _bad, _canon, _words

router = APIRouter(prefix="/moderation", tags=["moderation"])
REASONS = ("Abusive name", "Cheating", "Spam", "Other")
DAY_CAP = 20


def name_is_abusive(name: str) -> bool:
    """REQ-14410: the same abuse blocklist as gang names (features/duels/gangs.py)."""
    masked = re.sub(f"[{re.escape(MASKS)}]", "?", _canon(name or ""))
    joined = _canon(re.sub(f"[{re.escape(MASKS)}]", "", name or ""))
    return any(_bad(w) for w in _words(masked) | _words(joined))


class ReportIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pid: str = Field(min_length=9, max_length=9)
    reason: Literal["Abusive name", "Cheating", "Spam", "Other"]
    note: Optional[str] = Field(default=None, max_length=200)


class BlockIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pid: str = Field(min_length=9, max_length=9)


async def signed_in(authorization: Optional[str], guest: Optional[str]) -> str:
    uid = await social.account_uid(authorization, guest)
    if not uid.startswith("a:"):
        raise HTTPException(401, "Sign in to report or block players.")
    return uid


def _day(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


@router.post("/report")
async def report(body: ReportIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await signed_in(authorization, x_guest_id)
    p = await social.by_pid(body.pid)
    if p["uid"] == uid:
        raise HTTPException(400, "That's you!")
    db, now = get_db(), time.time()
    if await db["rf_reports"].find_one({"uid": uid, "target_uid": p["uid"]}, {"_id": 1}):
        raise HTTPException(409, "You have already reported this player. Thanks, we're looking into it.")
    if await db["rf_reports"].count_documents({"uid": uid, "day": _day(now)}) >= DAY_CAP:
        raise HTTPException(429, "You've sent 20 reports today. Please try again tomorrow.")
    note = re.sub(r"\s+", " ", body.note or "").strip()[:200] or None
    await db["rf_reports"].insert_one({"uid": uid, "target_uid": p["uid"], "target_pid": p.get("pid"), "reason": body.reason,
                                       "note": note, "ts": now, "day": _day(now)})
    return {"ok": True, "message": "Report bhej di"}


@router.post("/block")
async def block(body: BlockIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    await signed_in(authorization, x_guest_id)
    return await social.block(social.TargetIn(pid=body.pid), authorization, x_guest_id)


@router.delete("/block/{pid}")
async def unblock(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    await signed_in(authorization, x_guest_id)
    return await social.unblock(pid, authorization, x_guest_id)


@router.get("/blocks")
async def blocks(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """My blocked players (Me -> Blocked players). Only here is the real name shown, so the player knows whom to unblock."""
    uid = await social.account_uid(authorization, x_guest_id)
    db = get_db()
    rows = await db["rf_blocks"].find({"uid": uid}, {"_id": 0, "bid": 1, "ts": 1}).sort("ts", -1).to_list(500)
    profs = {p["uid"]: p async for p in db["rf_profiles"].find({"uid": {"$in": [r["bid"] for r in rows]}})}
    return {"blocked": [{**social.card(profs.get(r["bid"]) or {"uid": r["bid"]}), "ts": r.get("ts")} for r in rows]}


@router.get("/reports")
async def latest_reports(request: Request, limit: int = 100):
    """REQ-14412: the owner's list of the latest reports (X-Owner-Token = OWNER_ADMIN_TOKEN); anything else is a plain 404."""
    from features.perf import _owner_ok
    if not _owner_ok(request):
        raise HTTPException(404, "Not Found")
    db = get_db()
    rows = await db["rf_reports"].find({}, {"_id": 0}).sort("ts", -1).to_list(max(1, min(int(limit), 500)))
    names = {p["uid"]: p.get("name") async for p in db["rf_profiles"].find({"uid": {"$in": [r["target_uid"] for r in rows]}}, {"uid": 1, "name": 1})}
    return {"reports": [{"target_pid": r.get("target_pid"), "target_name": names.get(r["target_uid"]), "reason": r["reason"], "note": r.get("note"),
                         "at": datetime.fromtimestamp(r["ts"], timezone.utc).isoformat()} for r in rows]}


async def ensure_indexes(db) -> None:
    await db["rf_reports"].create_index([("uid", 1), ("target_uid", 1)], unique=True)
    await db["rf_reports"].create_index([("ts", -1)])
