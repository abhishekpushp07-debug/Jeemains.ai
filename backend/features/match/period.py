"""Phase 140 (Match tuning v3): Boards + Cups periods follow the Match rules version.
Rules 3.0.0 (tuning 7: 300 s rounds, the wall at 40 %) opens a fresh period: its start is stored once (match_periods, $setOnInsert,
on the dclock, so the QA clock offset applies off production) the first time anything reads or writes it. Board rows of the period
carry the "@3" key suffix and period "3.0.0"; rows written before (no suffix, no period field) are never written again, so the old
period stays frozen. A league week that ended before the period started keeps its old frozen final and claim ref."""
from datetime import datetime

from core.db import get_db
from features.daily import clock as dclock
from features.match.engine.v2 import RULES_V2

CURRENT, SUFFIX, COL = RULES_V2, "@3", "match_periods"
_start: list = []


async def start_ts() -> float:
    if not _start:
        db = get_db()
        await db[COL].update_one({"_id": CURRENT}, {"$setOnInsert": {"start_ts": await dclock.now(), "rules_version": CURRENT}}, upsert=True)
        _start.append(float((await db[COL].find_one({"_id": CURRENT}))["start_ts"]))
    return _start[0]


def key(base: str) -> str:
    return base + SUFFIX


async def info() -> dict:
    ts = await start_ts()
    d = datetime.fromtimestamp(ts, dclock.IST)
    return {"rules_version": CURRENT, "start_ts": ts, "start_label": f"{d.day} {d.strftime('%b %Y')}"}
