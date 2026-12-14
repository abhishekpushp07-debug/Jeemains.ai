"""Phase 37b (REQ-893/894): a small mirror of the gentle sign-in invitation's counters (last shown, shown today, how the
last one closed, "Abhi nahi" in a row). The device is the source of truth and works offline; this copy only lets the
state carry over through the guest → account merge. No analytics: nothing else is stored or logged."""
from typing import Literal, Optional

from fastapi import APIRouter, Header
from pydantic import BaseModel, ConfigDict, Field

from features.accounts.merge import register
from core.db import get_db
from features.rapid.router import player

router = APIRouter()
COL = "invite_state"


class State(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first: Optional[float] = None
    last: Optional[float] = None
    day: Optional[str] = Field(None, max_length=10)
    count: int = Field(0, ge=0, le=2)
    lastClose: Optional[Literal["abhi", "soft"]] = None
    noDay: Optional[str] = Field(None, max_length=10)
    streak: int = Field(0, ge=0, le=1000)


def _newer(a: dict, b: dict) -> dict:
    """The copy that has seen more: the later `last`, else more "Abhi nahi" in a row (the same rule as the app)."""
    if (a.get("last") or 0) != (b.get("last") or 0):
        return a if (a.get("last") or 0) > (b.get("last") or 0) else b
    return a if (a.get("streak") or 0) >= (b.get("streak") or 0) else b


@router.get("/rf/invite")
async def get_state(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    doc = await get_db()[COL].find_one({"uid": uid}, {"_id": 0, "state": 1})
    return {"state": (doc or {}).get("state")}


@router.put("/rf/invite")
async def put_state(body: State, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    db = get_db()
    doc = await db[COL].find_one({"uid": uid}, {"_id": 0, "state": 1})
    state = _newer(body.model_dump(), (doc or {}).get("state") or {})
    await db[COL].update_one({"uid": uid}, {"$set": {"state": state}}, upsert=True)
    return {"state": state}


async def merge_invite(db, account: dict, guest_id: str, payload: dict) -> dict:
    g, a = f"g:{guest_id}", f"a:{account['_id']}"
    doc = await db[COL].find_one({"uid": g})
    if not doc:
        return {"invite": False}
    own = await db[COL].find_one({"uid": a})
    await db[COL].update_one({"uid": a}, {"$set": {"state": _newer(doc["state"], (own or {}).get("state") or {})}}, upsert=True)
    await db[COL].delete_one({"uid": g})
    return {"invite": True}


register("invite", merge_invite)


async def ensure_indexes(db) -> None:
    await db[COL].create_index("uid", unique=True)
