"""Cheer Squads (the old app's squads.py): the dancers who cheer for a champion. Every level opens with more Knockout Cup
wins (1 / 3 / 8 / 15); levels 2-4 can also be bought early with diamonds, charged once even when the buy is sent several
times at once (one conditional write). No real money. A player's squad is the one they picked, else the best they have.
Levels 2-4 art is downloaded only when first shown (GET /api/rf/art/...), so it never adds to the app's size."""
import re
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument

from core.db import get_db
from features.rapid.router import player
from features.rewards.service import DIAMONDS

router = APIRouter(prefix="/rf", tags=["squads"])

SQUADS = [
    {"id": "squad_rookie", "level": 1, "title": "Rookie Squad", "body": "Crimson, royal blue and white-gold. They dance for your first crown.", "wins": 1, "gems": None},
    {"id": "squad_gold", "level": 2, "title": "Golden Glam", "body": "Gold sequins, rhinestones and a sky full of fireworks.", "wins": 3, "gems": {"red": 8, "blue": 2}},
    {"id": "squad_royal", "level": 3, "title": "Royal Sapphire", "body": "Crystal-studded sapphire and silver, capes and tiaras.", "wins": 8, "gems": {"blue": 6, "emerald": 2}},
    {"id": "squad_legend", "level": 4, "title": "Kohinoor Legends", "body": "Diamond-studded white and white-gold with crystal crowns. The whole stage sparkles.", "wins": 15,
     "gems": {"emerald": 3, "gold": 2}},
]
BY_ID = {s["id"]: s for s in SQUADS}
ART = Path(__file__).resolve().parents[2] / "static" / "squad"
ART_NAME = re.compile(r"^squad[1-4]_(up|down|[abc][1-4])\.webp$")  # T1: cheer squad dancers (squadN_a1..c4) were 404


class SquadIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(max_length=24)


def vault_of(p: dict) -> dict:
    return {c: int((p.get("diamonds") or {}).get(c, 0)) for c in DIAMONDS}


def unlocked(p: dict) -> list:
    won, owned = p.get("cups_won", 0), set(p.get("owned") or [])
    return [s for s in SQUADS if won >= s["wins"] or s["id"] in owned]


def squad_of(p: dict) -> dict:
    """The squad that dances for this player: the one they picked if they still have it, else their best (Rookie before any)."""
    have = unlocked(p)
    pick = next((s for s in have if s["id"] == p.get("squad")), None) or (have[-1] if have else SQUADS[0])
    return {"id": pick["id"], "level": pick["level"], "title": pick["title"]}


async def state(uid: str) -> dict:
    p = await get_db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0}) or {}
    have, owned, won = {s["id"] for s in unlocked(p)}, set(p.get("owned") or []), p.get("cups_won", 0)
    return {"items": [{**s, "unlocked": s["id"] in have, "bought": s["id"] in owned, "need": max(0, s["wins"] - won)} for s in SQUADS],
            "equipped": squad_of(p)["id"], "squad": squad_of(p), "cups_won": won, "cups_real": min(p.get("cups_real", 0), won), "diamonds": vault_of(p)}


@router.get("/squads")
async def squads(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    return await state(await player(authorization, x_guest_id))


@router.post("/squads/buy")
async def buy(data: SquadIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    s = BY_ID.get(data.id)
    if not s or not s["gems"]:
        raise HTTPException(404, "This squad is not for sale.")
    gems = s["gems"]
    got = await get_db()["rf_profiles"].find_one_and_update(  # one conditional write: never charged twice, never without enough diamonds
        {"uid": uid, "owned": {"$ne": s["id"]}, "cups_won": {"$not": {"$gte": s["wins"]}}, **{f"diamonds.{c}": {"$gte": n} for c, n in gems.items()}},
        {"$inc": {k: v for c, n in gems.items() for k, v in ((f"diamonds.{c}", -n), (f"diamonds_spent.{c}", n))}, "$addToSet": {"owned": s["id"]}, "$set": {"squad": s["id"]}},
        return_document=ReturnDocument.AFTER)
    if not got:
        have = await get_db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0}) or {}
        if s["id"] in (have.get("owned") or []):
            raise HTTPException(409, "You already have this squad.")
        if have.get("cups_won", 0) >= s["wins"]:  # opened by cup wins: never charge diamonds for it
            raise HTTPException(409, "Your cup wins already opened this squad. Tap USE to pick it.")
        wallet = vault_of(have)
        short = ", ".join(f"{n - wallet.get(c, 0)} more {c.title()}" for c, n in gems.items() if wallet.get(c, 0) < n)
        raise HTTPException(409, f"Not enough diamonds. You need {short}. Win them in cups and Phoenix streaks.")
    return await state(uid)


@router.post("/squads/equip")
async def equip(data: SquadIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    s = BY_ID.get(data.id)
    p = await get_db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0}) or {}
    if not s or s not in unlocked(p):
        raise HTTPException(409, "Win more cups or buy this squad with diamonds first.")
    await get_db()["rf_profiles"].update_one({"uid": uid}, {"$set": {"squad": s["id"]}})
    return await state(uid)


@router.get("/art/{name}")
async def art(name: str):
    if not ART_NAME.match(name) or not (ART / name).is_file():
        raise HTTPException(404, "Not found.")
    return FileResponse(ART / name, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})
