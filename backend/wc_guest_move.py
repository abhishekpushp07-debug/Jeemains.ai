"""A guest's play moves to the student's account at sign-in (Witcircle v6, part 3 pocket 16; owner, 12 Dec 2026:
"Sign-in karte hi guest ka NEET khel uske account mein chala jaye, aur guest ke coins se dhokhadhadi na ho sake").

Only a Witcircle build asks (an old JEELIVE build keeps its fresh start at sign-in). The phone sends the guest's secret
(rf_guest.py; only its SHA-256 is on the server) with the signed-in student's own grant.

Against fraud:
- The secret proves this phone played as that guest. Every coin, diamond and XP of a guest was worked out by the server
  from the answer key (rf_guest.py), so there is nothing else to trust.
- A guest moves once, into one account; and an account takes one guest, ever (two unique keys in wc_guest_moves). Many
  guests made on one phone can never be poured into one account.
- What moves is capped: COIN_CAP coins (counting the price of any shop item and streak freeze the guest bought, so
  coins cannot be laundered through the shop) and GEM_CAP diamonds of each colour. Of the league only this week moves:
  a finished week is never re-ranked. A guest's day's quests already claimed stay claimed
  on the account, so no quest pays twice. The account's own reward refs make the credit itself happen once.
- The guest stops: its secret no longer brings it back (the phone gets a new guest after a sign-out) and its grants end.

Nothing is deleted. Both profiles are kept as they were in wc_guest_moves; the guest's rounds, revision cards, daily
plays and rewards are moved to the account (each marked moved_from), except a record the account already has for the
same thing (the same day's daily, say), which stays with the guest. The guest's own counters go to zero, so its play is
never counted twice on a board. No expiry is added.
"""
import logging
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

import rf_guest
import witcircle
from gamify import ist_day, ist_week, pay_once
from rf_access import forget_grants, token_digest
from shop import SHOP_BY_ID, AVATAR_BY_ID

COIN_CAP = 2000  # a strong guest earns a few hundred; the most any guest here ever held was 184 (12 Dec 2026)
GEM_CAP = 20  # per colour
COUNTERS = ("xp", "cards_correct", "wins", "duels", "sessions", "rival_games")
FREEZE = "streak_freeze"  # bought again and again for coins: moved inside the coin cap, like any shop item (iteration 210)
MOVED = "Guest ka khel aapke account mein aa gaya."
logger = logging.getLogger("jeelive")


class MoveIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    secret: str = Field(min_length=40, max_length=64)


async def ensure_indexes(db):
    await db.wc_guest_moves.create_index("to", unique=True)


def _price(item_id: str) -> tuple:
    item = SHOP_BY_ID.get(item_id) or AVATAR_BY_ID.get(item_id) or {}
    return item.get("price", 0) or 0, item.get("gems") or {}


def credit(guest: dict, account: dict, today: str, week: str) -> tuple:
    """(the update for the account, what it gives): the guest's play within the caps."""
    inc = {k: guest.get(k, 0) for k in COUNTERS if guest.get(k, 0) > 0}
    for exam, stats in (guest.get("exam_stats") or {}).items():
        for k, v in stats.items():
            if isinstance(v, (int, float)) and v > 0:
                inc[f"exam_stats.{exam}.{k}"] = v
    # Only this week's league play: a finished week is already ranked (and may be claimed), so it is never re-ranked
    # with play the account did not do (iteration 210).
    for exam, weeks in (guest.get("league_weeks") or {}).items():
        for k, v in (weeks.get(week) or {}).items():
            if isinstance(v, (int, float)) and v > 0:
                inc[f"league_weeks.{exam}.{week}.{k}"] = v
    if (guest.get("week_stats") or {}).get("week") == week:
        for k in ("xp", "wins", "correct", "matches"):
            if guest["week_stats"].get(k, 0) > 0:
                inc[f"week_stats.{k}"] = guest["week_stats"][k]
    day = guest.get("day_stats") or {}
    if day.get("day") == today:
        for k in ("sprints", "correct", "wins", "gems"):
            if day.get(k, 0) > 0:
                inc[f"day_stats.{k}"] = day[k]
    # Shop items the account lacks, cheapest first, inside the caps; then the coins and diamonds left inside them.
    coins_left, gems_left = COIN_CAP, {}
    have, items = set(account.get("owned") or []), []
    for item in sorted(set(guest.get("owned") or []) - have, key=lambda i: _price(i)[0]):
        price, gems = _price(item)
        if price <= coins_left and all(n <= GEM_CAP - gems_left.get(c, 0) for c, n in gems.items()):
            items.append(item)
            coins_left -= price
            for c, n in gems.items():
                gems_left[c] = gems_left.get(c, 0) + n
    price = (SHOP_BY_ID.get(FREEZE) or {}).get("price", 0) or 1
    freezes = min(max(int(guest.get("freezes", 0) or 0), 0), coins_left // price)
    if freezes:
        inc["freezes"] = freezes
        coins_left -= freezes * price
    coins = min(max(guest.get("coins", 0), 0), coins_left)
    if coins:
        inc["coins"] = coins
    diamonds = {}
    for c, n in (guest.get("diamonds") or {}).items():
        give = min(max(n, 0), GEM_CAP - gems_left.get(c, 0))
        if give > 0:
            diamonds[c] = give
            inc[f"diamonds.{c}"] = give
    update = {"$inc": inc} if inc else {}
    adds = {}
    if guest.get("badges"):
        adds["badges"] = {"$each": list(guest["badges"])}
    if items:
        adds["owned"] = {"$each": items}
    if day.get("day") == today and (day.get("claimed") or day.get("rush")):
        if day.get("claimed"):
            adds["day_stats.claimed"] = {"$each": list(day["claimed"])}
        if day.get("rush"):
            adds["day_stats.rush"] = {"$each": list(day["rush"])}
    if adds:
        update["$addToSet"] = adds
    maxes = {k: guest[k] for k in ("best_streak", "best_phoenix") if guest.get(k, 0) > 0}
    if maxes:
        update["$max"] = maxes
    gives = {"xp": max(guest.get("xp", 0), 0), "coins": coins, "coins_kept_with_guest": max(guest.get("coins", 0), 0) - coins,
             "diamonds": diamonds, "items": items, "freezes": freezes, "freezes_kept_with_guest": max(int(guest.get("freezes", 0) or 0), 0) - freezes,
             "badges": len(guest.get("badges") or [])}
    return update, gives


async def _stop_guest(db, gid: str):
    """The guest's grants end now (they would have ended within 15 minutes anyway); its secret brings it back no more."""
    now = datetime.now(timezone.utc)
    await db.rf_access.update_many({"uid": gid, "expires_at": {"$gt": now}}, {"$set": {"expires_at": now}})
    forget_grants(gid)


def worth_moving(guest: dict) -> bool:
    return any((guest.get(k) or 0) > 0 for k in ("xp", "coins", "cards_correct", "sessions", "duels")) or bool(guest.get("diamonds"))


async def _roll(db, uid: str, today: str, week: str):
    """The account's day and week totals start at today / this week first, as gamify.award does."""
    try:
        await db.rf_profiles.update_one({"uid": uid, "day_stats.day": {"$ne": today}},
                                        {"$set": {"day_stats": {"day": today, "sprints": 0, "correct": 0, "wins": 0, "claimed": [], "gems": 0, "rush": []}}}, upsert=True)
    except DuplicateKeyError:
        pass
    await db.rf_profiles.update_one({"uid": uid, "week_stats.week": {"$ne": week}}, [{"$set": {
        "last_week": {"$cond": [{"$gt": ["$week_stats.week", None]}, "$week_stats", {"$ifNull": ["$last_week", "$$REMOVE"]}]},
        "week_stats": {"$literal": {"week": week, "xp": 0, "wins": 0, "correct": 0, "matches": 0}}}}])


async def _streak(db, uid: str, guest: dict, account: dict, today: str, yday: str):
    """The longer streak that is still alive (played today or yesterday) is the account's streak."""
    alive = lambda p: p.get("streak", 0) if p.get("last_day") in (today, yday) else 0  # noqa: E731
    if alive(guest) > alive(account):
        await db.rf_profiles.update_one({"uid": uid, "last_day": account.get("last_day")}, {"$set": {"streak": alive(guest), "last_day": guest["last_day"]}})


async def _rekey(db, coll: str, field: str, gid: str, uid: str) -> tuple:
    """Every record of the guest becomes the account's, except one the account already has (a unique key says so)."""
    moved = kept = 0
    async for d in db[coll].find({field: gid}, {"_id": 1}):
        try:
            res = await db[coll].update_one({"_id": d["_id"], field: gid}, {"$set": {field: uid, "moved_from": gid}})
            moved += res.modified_count
        except DuplicateKeyError:
            kept += 1
    return moved, kept


async def move(db, uid: str, secret: str) -> dict:
    if rf_guest.is_guest(uid):
        raise HTTPException(403, "Sign in first.")
    g = await db.rf_guests.find_one({"digest": token_digest(secret)}) if rf_guest._SECRET.match(secret) else None
    if not g:
        return {"moved": False, "why": "unknown"}
    gid, now = g["_id"], datetime.now(timezone.utc)
    if g.get("moved_to") and g["moved_to"] != uid:
        return {"moved": False, "why": "moved_elsewhere"}
    guest = await db.rf_profiles.find_one({"uid": gid}, {"_id": 0}) or {}
    done = await db.wc_guest_moves.find_one({"_id": gid})
    if done and done.get("state") == "done":
        return {"moved": done["to"] == uid, "already": True, **({"gives": done.get("gives")} if done["to"] == uid else {})}
    if not done:
        if not worth_moving(guest):
            return {"moved": False, "why": "nothing_to_move"}
        account = await db.rf_profiles.find_one({"uid": uid}, {"_id": 0}) or {}
        try:
            await db.wc_guest_moves.insert_one({"_id": gid, "to": uid, "guest_n": g.get("n"), "state": "moving", "at": now,
                                                "before": {"guest": guest, "account": account}})
        except DuplicateKeyError:
            again = await db.wc_guest_moves.find_one({"_id": gid})
            if not again or again["to"] != uid:
                return {"moved": False, "why": "account_has_one" if not again else "moved_elsewhere"}
            done = again
        await db.rf_guests.update_one({"_id": gid, "moved_to": {"$exists": False}}, {"$set": {"moved_to": uid, "moved_at": now}})
        await _stop_guest(db, gid)  # at once, so the guest earns nothing more while its play is being moved
    elif done["to"] != uid:
        return {"moved": False, "why": "moved_elsewhere"}
    record = await db.wc_guest_moves.find_one({"_id": gid})
    guest, account = record["before"]["guest"], record["before"]["account"]
    today, week, yday = ist_day(), ist_week(), ist_day(time.time() - 86400)
    update, gives = credit(guest, account, today, week)
    await _roll(db, uid, today, week)
    if update and not record.get("credited"):
        # Once: the account's reward ref (paid in the same write) and this record's mark, also after a crash half-way.
        await pay_once(db, uid, f"guest-move:{gid}", update)
        await db.wc_guest_moves.update_one({"_id": gid}, {"$set": {"credited": True}})
    await _streak(db, uid, guest, account, today, yday)
    zero = {k: 0 for k in ("xp", "coins", "freezes", *COUNTERS)}
    await db.rf_profiles.update_one({"uid": gid, "moved_to": {"$exists": False}}, {"$set": {
        **zero, "diamonds": {}, "exam_stats": {}, "league_weeks": {}, "owned": [], "badges": [], "streak": 0,
        "week_stats": {"week": week, "xp": 0, "wins": 0, "correct": 0, "matches": 0},
        "day_stats": {"day": today, "sprints": 0, "correct": 0, "wins": 0, "claimed": [], "gems": 0, "rush": []},
        "moved_to": uid, "moved_at": now}})
    records = {}
    for coll, field in (("rf_sessions", "user_id"), ("rf_learning_events", "uid"), ("rf_daily_plays", "uid"), ("rf_awards", "uid")):
        records[coll] = await _rekey(db, coll, field, gid, uid)
    if not await db.wc_types.find_one({"_id": uid}):
        t = await db.wc_types.find_one({"_id": gid}, {"_id": 0})
        if t:
            try:
                await db.wc_types.insert_one({**t, "_id": uid, "moved_from": gid})
            except DuplicateKeyError:
                pass
    await _stop_guest(db, gid)
    await db.wc_guest_moves.update_one({"_id": gid}, {"$set": {"state": "done", "done_at": datetime.now(timezone.utc), "gives": gives,
                                                               "records": {k: {"moved": m, "kept_with_guest": k_} for k, (m, k_) in records.items()}}})
    logger.info("guest %s moved to an account: %s", g.get("n"), gives)
    return {"moved": True, "gives": gives, "message": MOVED}


def make_router(db, rf_user):
    r = APIRouter(prefix="/rf")

    @r.post("/guest/move")
    async def guest_move(body: MoveIn, request: Request, x_rf_user: str | None = Header(None)):
        if not witcircle.is_witcircle(request):  # an old JEELIVE build: signing in stays a fresh start
            return {"moved": False, "why": "old_build"}
        return await move(db, rf_user(x_rf_user), body.secret)

    return r
