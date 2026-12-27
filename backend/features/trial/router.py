"""Phase 120b (REQ-12021..12027): the guest trial and the app's small public config.

- GET  /api/app/config        -> {guest_trial_minutes, play_store_url}: read from the server env at each call, so root can
                                  change GUEST_TRIAL_MINUTES (default 10; 0 = no limit) or set PLAY_STORE_URL without a build.
- GET  /api/guest/trial        -> this guest's active foreground seconds so far and whether the trial is over.
- POST /api/guest/trial/beat   -> adds the app's foreground seconds since its last beat (bounded by the wall clock since the
                                  previous beat, so a client can't jump the counter or run it backwards).
Signed-in students (a valid Authorization) never have a limit. Guests are counted by guest id (a restart doesn't reset it);
the device keeps its own count too and the larger one wins."""
import os
import re
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.accounts.router import current

router = APIRouter(tags=["app"])
COL = "guest_trials"
BEAT_MAX_S = 120  # the app beats every ~15 s while in the foreground; a late beat still counts up to 2 min
SLACK_S = 5


def trial_minutes() -> int:
    try:
        return max(0, int(os.environ.get("GUEST_TRIAL_MINUTES", "10")))
    except ValueError:
        return 10


@router.get("/app/config")
async def app_config():
    return {"guest_trial_minutes": trial_minutes(), "play_store_url": (os.environ.get("PLAY_STORE_URL") or "").strip() or None}


async def _who(authorization: Optional[str], guest: Optional[str]) -> tuple[bool, Optional[str]]:
    if authorization:
        acc, _ = await current(get_db(), authorization)
        if acc:
            return True, None
    if guest and re.fullmatch(r"[A-Za-z0-9_-]{8,64}", guest):
        return False, guest
    raise HTTPException(401, "Sign in or open the app as a guest first.")


def _out(signed_in: bool, used: int) -> dict:
    m = trial_minutes()
    limit = m * 60 if m and not signed_in else None
    return {"signed_in": signed_in, "used_s": used, "limit_s": limit, "over": bool(limit and used >= limit)}


@router.get("/guest/trial")
async def trial(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    signed, gid = await _who(authorization, x_guest_id)
    doc = await get_db()[COL].find_one({"_id": gid}) if gid else None
    return _out(signed, int((doc or {}).get("seconds", 0)))


class BeatIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    seconds: int = Field(ge=0, le=BEAT_MAX_S)
    device_total: Optional[int] = Field(default=None, ge=0, le=10 ** 7)  # the phone's own count (offline beats are folded in)


@router.post("/guest/trial/beat")
async def beat(body: BeatIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    signed, gid = await _who(authorization, x_guest_id)
    if signed:
        return _out(True, 0)
    db, now = get_db(), datetime.now(timezone.utc)
    doc = await db[COL].find_one({"_id": gid}) or {}
    last = doc.get("updated_at")
    wall = (now - (last if last.tzinfo else last.replace(tzinfo=timezone.utc))).total_seconds() if last else BEAT_MAX_S
    add = int(min(body.seconds, wall + SLACK_S, BEAT_MAX_S))
    total = int(doc.get("seconds", 0)) + max(0, add)
    if body.device_total is not None:  # the phone counted offline time the server never saw: the larger count wins
        total = max(total, min(body.device_total, total + BEAT_MAX_S * 10))
    await db[COL].update_one({"_id": gid}, {"$set": {"seconds": total, "updated_at": now}, "$setOnInsert": {"created_at": now}}, upsert=True)
    return _out(False, total)
