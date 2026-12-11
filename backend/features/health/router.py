"""Pocket c: health."""
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from core.db import get_db

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"]
    app: str
    db: Literal["ok", "down"]
    time: str


@router.get("/health", response_model=Health)
async def health() -> Health:
    try:
        await get_db().command("ping")
        db = "ok"
    except Exception:  # the server still answers; the app never depends on this
        db = "down"
    return Health(status="ok", app="Wit Cards", db=db, time=datetime.now(timezone.utc).isoformat())
