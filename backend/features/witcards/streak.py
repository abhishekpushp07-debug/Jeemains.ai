"""Phase 34h Story streak: a day counts when the student sees at least 5 NEW Wit Cards in Chapter Stories (first time
seen, the 2-s rule), days on IST. Separate from Rapid Fire's streak.

Kept per account in `witcard_streak` {account_id, days: {"YYYY-MM-DD": new story cards that IST day}, best_floor}.
It is fed by the existing seen sync (POST /api/me/seen with `story: true`; only ids not seen before count, so a
re-sync never counts twice) and read at GET /api/witcards/streak/me. A guest keeps the same day counts on the phone;
on sign-up / sign-in the merge keeps the LONGER current run of the two (never adds them), and the better best.
A missed day simply ends the run (current 0); best is kept.
"""
from datetime import date, datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse

from core.db import get_db
from features.accounts.router import current as current_account

router = APIRouter()
GOAL = 5
IST = timezone(timedelta(hours=5, minutes=30))
COL = "witcard_streak"
DAY = timedelta(days=1)


def ist_today(now: Optional[datetime] = None) -> date:
    return (now or datetime.now(timezone.utc)).astimezone(IST).date()


def _done(days: dict, d: date) -> bool:
    return int(days.get(d.isoformat(), 0)) >= GOAL


def current_run(days: dict, today: date) -> int:
    """Today counts once done; until then the run is the one that ended yesterday (still safe today)."""
    d, n = (today if _done(days, today) else today - DAY), 0
    while _done(days, d):
        n, d = n + 1, d - DAY
    return n


def best_run(days: dict) -> int:
    best = run = 0
    prev: Optional[date] = None
    for k in sorted(k for k in days if _done(days, date.fromisoformat(k))):
        d = date.fromisoformat(k)
        run = run + 1 if prev is not None and d - prev == DAY else 1
        best, prev = max(best, run), d
    return best


def summary(days: dict, best_floor: int = 0, today: Optional[date] = None) -> dict:
    today = today or ist_today()
    cur = current_run(days, today)
    n = int(days.get(today.isoformat(), 0))
    last7 = [{"day": (today - i * DAY).isoformat(), "count": int(days.get((today - i * DAY).isoformat(), 0)), "done": _done(days, today - i * DAY)} for i in range(6, -1, -1)]
    return {"current": cur, "best": max(best_run(days), int(best_floor or 0), cur), "today_count": n, "today_done": n >= GOAL, "goal": GOAL, "last7": last7}


def clean_days(raw) -> dict:
    """A phone's day counts, checked: real dates (not in the future), small whole numbers, the last 400 days only."""
    out, today = {}, ist_today()
    for k, v in (raw or {}).items() if isinstance(raw, dict) else []:
        try:
            d, n = date.fromisoformat(str(k)), int(v)
        except (TypeError, ValueError):
            continue
        if today - timedelta(days=400) <= d <= today and n > 0:
            out[d.isoformat()] = min(n, 500)
    return out


def merged(acc_days: dict, acc_floor: int, guest_days: dict, today: date) -> tuple[dict, int]:
    """The longer current run wins (its days are kept); never the sum of both. Best keeps the better of the two."""
    floor = max(int(acc_floor or 0), best_run(acc_days), best_run(guest_days))
    if current_run(guest_days, today) > current_run(acc_days, today):
        return dict(guest_days), floor
    return dict(acc_days), floor


async def record_story_seen(db, account_id, new_count: int) -> dict:
    """Called by the seen sync with how many of the posted ids were seen for the first time."""
    if new_count > 0:
        await db[COL].update_one({"account_id": account_id}, {"$inc": {f"days.{ist_today().isoformat()}": new_count}}, upsert=True)
    doc = await db[COL].find_one({"account_id": account_id}) or {}
    return summary(doc.get("days", {}), doc.get("best_floor", 0))


async def merge_streak(db, account: dict, guest_id: str, payload: dict) -> dict:
    guest = clean_days(payload.get("story_days"))
    if not guest:
        return {"story_streak": "none"}
    doc = await db[COL].find_one({"account_id": account["_id"]}) or {}
    days, floor = merged(doc.get("days", {}), doc.get("best_floor", 0), guest, ist_today())
    await db[COL].update_one({"account_id": account["_id"]}, {"$set": {"days": days, "best_floor": floor}}, upsert=True)
    return {"story_streak": "merged", "current": current_run(days, ist_today())}


@router.get("/witcards/streak/me")
async def my_streak(authorization: Optional[str] = Header(None)):
    db = get_db()
    acc, _ = await current_account(db, authorization)
    if not acc:
        return JSONResponse(status_code=401, content={"detail": "Session ended"})
    doc = await db[COL].find_one({"account_id": acc["_id"]}) or {}
    return summary(doc.get("days", {}), doc.get("best_floor", 0))
