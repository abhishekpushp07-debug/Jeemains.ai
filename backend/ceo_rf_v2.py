"""CEO data pipeline, Rapid Fire (10 Dec 2026): the summary in the CEO dashboard's own shape (jeelive.ceo.execution.v1).

GET /api/ceo/v2/rapid-fire/summary?from=YYYY-MM-DD&to=YYYY-MM-DD   (IST dates, both included, at most 366 days)
GET /api/ceo/v2/rapid-fire/compare?from=&to=                        (old /api/ceo/rapid/daily numbers beside the new)
Same CEO bearer key as every /api/ceo route, answers never stored (no-store). Read only.

Counted from FINISHED GAMES, never from rewards (the old daily numbers came from the reward ledger, where every All
India Rapid run of one day shares one label, so many students' runs counted as one game):
  solo    each solo sprint the server finished (rf_sessions status completed; offline sprints once accepted)
  duel    each match the server finished with a result (rf_duels status finished; a forfeit counts, cancelled,
          expired and unfinished never do): friend duel, quick match, practice vs bot, cup round, gang. Once per match.
  daily   each finished All India Rapid run: one per player, per exam, per IST day (rf_daily_plays status done)
A game counts when a real student or a guest finished it (games only TEST accounts played are left out).
People: distinct real students across the whole range (never a sum of days); website ids only, TEST names, practice bots,
guests and the uids in CEO_EXCLUDE_UIDS (owner/staff) left out. Guests are only counted as guest identities.
Days are IST midnight to IST midnight. Days before the oldest finished-game record are "unavailable" (null, never 0).
CEO_RF_V2=off switches both routes off (503, evidence_state unavailable) without a new app build.
"""
import os
import re
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Header, HTTPException, Query
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from ceo_api import IST, WEBSITE_ID_RE, _auth, _match_mode
from owner_panel import NO_STORE
from rf_guest import PREFIX as GUEST_PREFIX

CONTRACT = "jeelive.ceo.execution.v1"
SOURCE = "jlive_app"
MOST_DAYS = 366
IST_DAY = {"format": "%Y-%m-%d", "timezone": "+05:30"}
DETAIL = {"solo": "solo", "offline": "offline", "duel": "friend_duel", "quick": "quick", "rival": "practice_bot",
          "cup": "cup", "gang": "gang", "daily": "daily"}
GROUP = {"solo": "solo", "offline": "solo", "daily": "daily"}  # every other detail mode is a duel


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _envelope(state: str, data, coverage) -> dict:
    now = _now()
    return {"contract_version": CONTRACT, "source": SOURCE, "generated_at_utc": now, "data_as_of_utc": now,
            "coverage_start": coverage, "evidence_state": state, "data": data}


def _range(from_: str, to: str) -> list:
    try:
        end = datetime.strptime(to, "%Y-%m-%d") if to else datetime.now(IST).replace(tzinfo=None)
        start = datetime.strptime(from_, "%Y-%m-%d") if from_ else end - timedelta(days=29)
    except ValueError:
        raise HTTPException(400, "from and to are IST dates like 2026-12-10.", headers=NO_STORE)
    n = (end.date() - start.date()).days + 1
    if n < 1 or n > MOST_DAYS:
        raise HTTPException(400, f"from must be on or before to, and the range at most {MOST_DAYS} days.", headers=NO_STORE)
    return [(start + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n)]


def _bounds(days: list) -> tuple:
    start = datetime.strptime(days[0], "%Y-%m-%d").replace(tzinfo=IST)
    end = datetime.strptime(days[-1], "%Y-%m-%d").replace(tzinfo=IST) + timedelta(days=1)
    return start, end


def _ist(ts_field: str) -> dict:
    return {"$dateToString": {**IST_DAY, "date": {"$toDate": {"$multiply": [ts_field, 1000]}}}}


class _People:
    """Who a uid is: 'student' (counted as a person), 'guest' (a guest identity) or None (TEST, bot, owner/staff)."""

    def __init__(self, test_named: set):
        self.out = test_named | {u.strip() for u in os.environ.get("CEO_EXCLUDE_UIDS", "").split(",") if u.strip()}

    def kind(self, uid):
        if not isinstance(uid, str):
            return None
        if uid.startswith(GUEST_PREFIX):
            return "guest"
        return "student" if WEBSITE_ID_RE.match(uid) and uid not in self.out else None


async def finished_games(db, days: list) -> list:
    """Every finished game in the IST days: (day, detail mode, [human uids])."""
    start, end = _bounds(days)
    games = []
    iso = lambda t: t.astimezone(timezone.utc).isoformat(timespec="microseconds")
    async for r in await db.rf_sessions.aggregate([
            {"$match": {"status": "completed", "completed_at": {"$gte": iso(start), "$lt": iso(end)}}},
            {"$project": {"_id": 0, "uid": "$user_id", "offline": 1,
                          "day": {"$dateToString": {**IST_DAY, "date": {"$dateFromString": {"dateString": "$completed_at"}}}}}}],
            allowDiskUse=True):
        games.append((r["day"], "offline" if r.get("offline") else "solo", [r.get("uid")]))
    async for d in await db.rf_duels.aggregate([
            {"$match": {"status": "finished", "finished_ts": {"$gte": start.timestamp(), "$lt": end.timestamp()}}},
            {"$project": {"_id": 0, "mode": 1, "cup_id": 1, "team_mode": 1, "vs_bot": 1, "day": _ist("$finished_ts"),
                          "humans": {"$map": {"input": {"$filter": {"input": {"$ifNull": ["$players", []]}, "cond": {"$ne": ["$$this.bot", True]}}},
                                              "in": "$$this.uid"}}}}], allowDiskUse=True):
        games.append((d["day"], _match_mode("duel", d), d.get("humans") or []))
    async for p in db.rf_daily_plays.find({"status": "done", "test": {"$ne": True}, "day": {"$in": days}},
                                          {"_id": 0, "uid": 1, "day": 1}):
        games.append((p["day"], "daily", [p.get("uid")]))
    return games


async def coverage(db, cache: dict):
    """The IST day of the oldest finished-game record this server still keeps (it only ever moves later if old records
    are cleared, which this project never does), worked out once per server start."""
    if "day" not in cache:
        firsts = []
        s = await db.rf_sessions.find({"status": "completed"}, {"_id": 0, "created_at": 1}).sort("created_at", 1).limit(1).to_list(1)
        if s and s[0].get("created_at"):
            firsts.append(datetime.fromisoformat(str(s[0]["created_at"]).replace("Z", "+00:00")).astimezone(IST).strftime("%Y-%m-%d"))
        d = await db.rf_duels.find({"status": "finished"}, {"_id": 0, "created_ts": 1}).sort("created_ts", 1).limit(1).to_list(1)
        if d and d[0].get("created_ts"):
            firsts.append(datetime.fromtimestamp(d[0]["created_ts"], IST).strftime("%Y-%m-%d"))
        p = await db.rf_daily_plays.find({"status": "done"}, {"_id": 0, "day": 1}).sort("day", 1).limit(1).to_list(1)
        if p and p[0].get("day"):
            firsts.append(p[0]["day"])
        cache["day"] = min(firsts) if firsts else None
    return cache["day"]


async def summary(db, days: list, cache: dict) -> dict:
    cover = await coverage(db, cache)
    test_named = set(await db.rf_profiles.distinct("uid", {"name": {"$regex": "^TEST"}}))
    who = _People(test_named)
    today = datetime.now(IST).strftime("%Y-%m-%d")
    covered = [d for d in days if cover and cover <= d <= today]  # days still to come have no evidence yet (null)
    rows = {d: {"date": d, "players": set(), "games": 0, "guest_identities": set()} for d in covered}
    by_mode = {"solo": 0, "duel": 0, "daily": 0}
    detail = {m: 0 for m in DETAIL.values()}
    players, guests = set(), set()
    for day, mode, humans in (await finished_games(db, covered) if covered else []):
        kinds = [(u, who.kind(u)) for u in humans]
        if day not in rows or not any(k for _, k in kinds):
            continue
        row = rows[day]
        row["games"] += 1
        by_mode[GROUP.get(mode, "duel")] += 1
        detail[DETAIL[mode]] += 1
        for u, k in kinds:
            if k == "student":
                row["players"].add(u)
                players.add(u)
            elif k == "guest":
                row["guest_identities"].add(u)
                guests.add(u)
    by_day = [{"date": d, "players": len(rows[d]["players"]), "games": rows[d]["games"], "guest_identities": len(rows[d]["guest_identities"])}
              if d in rows else {"date": d, "players": None, "games": None, "guest_identities": None} for d in days]
    data = {"from": days[0], "to": days[-1], "unique_signed_in_players": len(players) if covered else None,
            "completed_games": sum(by_mode.values()) if covered else None,
            "unique_guest_identities": len(guests) if covered else None, "by_day": by_day,
            "by_mode": by_mode if covered else None, "by_mode_detail": detail if covered else None}
    state = "live" if covered and len(covered) == len(days) else "partial" if covered else "unavailable"
    return _envelope(state, data, cover)


async def old_daily(db, days: list) -> dict:
    """The current /api/ceo/rapid/daily numbers per day, worked out the same way (the reward ledger, real students)."""
    start, end = _bounds(days)
    test_named = await db.rf_profiles.distinct("uid", {"name": {"$regex": "^TEST"}})
    match = {"ts": {"$gte": start.timestamp(), "$lt": end.timestamp()}, "reward": {"$exists": True},
             "uid": {"$regex": WEBSITE_ID_RE.pattern, "$nin": test_named}}
    players = {r["_id"]: r["n"] async for r in await db.rf_awards.aggregate([
        {"$match": match}, {"$group": {"_id": {"d": _ist("$ts"), "u": "$uid"}}}, {"$group": {"_id": "$_id.d", "n": {"$sum": 1}}}], allowDiskUse=True)}
    games = {}
    async for r in await db.rf_awards.aggregate([
            {"$match": match}, {"$group": {"_id": "$ref", "d": {"$min": _ist("$ts")}}},
            {"$group": {"_id": {"d": "$d", "k": {"$arrayElemAt": [{"$split": ["$_id", ":"]}, 0]}}, "n": {"$sum": 1}}}], allowDiskUse=True):
        games.setdefault(r["_id"]["d"], {})[r["_id"]["k"]] = r["n"]
    return {d: {"players": players.get(d, 0), "games": sum(games.get(d, {}).get(k, 0) for k in ("solo", "duel", "daily")),
                "daily": games.get(d, {}).get("daily", 0)} for d in days}


def make_router(db) -> APIRouter:
    router = APIRouter(prefix="/ceo/v2/rapid-fire")
    cache: dict = {}

    def switched_off():
        return os.environ.get("CEO_RF_V2", "").strip().lower() == "off"

    @router.get("/summary")
    async def rf_summary(authorization: str = Header(default=""), from_: str = Query("", alias="from"), to: str = ""):
        """Rapid Fire players, games, guest identities, daily rows and modes (this file's top says how each is counted)."""
        _auth(authorization)
        days = _range(from_, to)
        if switched_off():
            return JSONResponse(_envelope("unavailable", None, None), status_code=503, headers=NO_STORE)
        try:
            return JSONResponse(await summary(db, days, cache), headers=NO_STORE)
        except PyMongoError:
            return JSONResponse(_envelope("unavailable", None, cache.get("day")), status_code=503, headers=NO_STORE)

    @router.get("/compare")
    async def rf_compare(authorization: str = Header(default=""), from_: str = Query("", alias="from"), to: str = ""):
        """Per day, the current /api/ceo/rapid/daily players and games beside the new summary's, and why they differ."""
        _auth(authorization)
        days = _range(from_, to)
        if switched_off():
            return JSONResponse(_envelope("unavailable", None, None), status_code=503, headers=NO_STORE)
        new = await summary(db, days, cache)
        old = await old_daily(db, days)
        rows = []
        for r in new["data"]["by_day"]:
            o = old[r["date"]]
            why = []
            if r["games"] is None:
                why.append("before coverage_start: the new summary has no finished-game records for this day")
            elif r["games"] != o["games"]:
                why.append("the old count merges every All India Rapid run of a day into one game per exam; the new counts "
                           "each player's run" if o["daily"] else "")
                why.append("the new count includes games only guests finished, and finished games with no reward paid")
            if r["players"] is not None and r["players"] != o["players"]:
                why.append("players: the new count takes everyone who finished a game, from the game records; the old one "
                           "only students who were paid a reward")
            rows.append({"date": r["date"], "old": {"players": o["players"], "games": o["games"]},
                         "new": {"players": r["players"], "games": r["games"]}, "why": [w for w in why if w]})
        return JSONResponse(_envelope(new["evidence_state"], {"from": days[0], "to": days[-1], "rows": rows}, new["coverage_start"]),
                            headers=NO_STORE)

    return router
