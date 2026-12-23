"""Phase 21 Trophy Room boards (copied from the reference leagues.py, gamify.py /leaderboard and cups.py /cups/champions).

- All India XP board: practice XP per exam (exam_stats.{exam}.xp). Test players are on their own test board, never the real one.
- Friends League: you and your friends ranked by the week's XP, then wins (Monday 00:00 to Sunday 23:59 IST, on the daily
  clock so QA can jump to next Monday). Last week's top 3 collect 150 / 100 / 50 coins when at least 3 players scored, once.
- Gang War legends: everyone who played Gang vs Gang, all time, by points scored for their gang (bots excluded), then wins.
- Champions Wall: tonight's (from start) or last night's (until doors open) Cup Night champions, real players only.
The reference has no tiers, divisions or promotion, so neither do we."""
import asyncio
import time
from bisect import bisect_left
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Header, HTTPException
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.cups.clock import DOORS_SECONDS, ist_time, tonight
from features.cups.squads import squad_of
from features.daily import clock as dclock
from features.daily.daily import is_test
from features.duels.social import MAX_FRIENDS, card, name_of
from features.rapid.router import player
from features.rewards.service import level_of

router = APIRouter(prefix="/rf", tags=["trophy"])
FRIEND_PRIZES = (150, 100, 50)
BOARD_SIZE = 100
EXAMS = ("JEE", "NEET")


def db():
    return get_db()


def week_of(ts: float) -> str:
    """The league week (Monday to Sunday, IST) a moment falls in."""
    year, week, _ = datetime.fromtimestamp(ts, dclock.IST).isocalendar()
    return f"{year}-W{week:02d}"


def week_ends_in(ts: float) -> int:
    now = datetime.fromtimestamp(ts, dclock.IST)
    monday = (now + timedelta(days=7 - now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    return max(0, int((monday - now).total_seconds()))


async def count_round(d, uid: str, exam: Optional[str], xp: int, won: bool, correct: int, duel: bool) -> None:
    """Called once per paid round (rewards.award): the exam's XP board and this week's league totals."""
    test = await is_test(uid)
    if exam in EXAMS:
        await d["rf_profiles"].update_one({"uid": uid}, {"$inc": {f"exam_stats.{exam}.xp": xp, f"exam_stats.{exam}.wins": int(won)}, "$set": {"test_player": test}})
    week = week_of(await dclock.now())
    await d["rf_week_stats"].update_one({"_id": f"{uid}:{week}"}, {"$set": {"uid": uid, "week": week}, "$inc": {"xp": xp, "wins": int(won), "correct": correct, "matches": int(duel)}}, upsert=True)


async def pids_of(uids: set) -> set:
    return {p["pid"] async for p in db()["rf_profiles"].find({"uid": {"$in": list(uids)}}, {"pid": 1}) if p.get("pid")} if uids else set()


async def hidden_for(uid: str) -> set:
    return {b["bid"] async for b in db()["rf_blocks"].find({"uid": uid}, {"bid": 1})} | {b["uid"] async for b in db()["rf_blocks"].find({"bid": uid}, {"uid": 1})}


async def named(profs: list) -> list:
    """A player with no game name yet shows their account (or guest) name, never a placeholder."""
    for p in profs:
        if not p.get("name"):
            p["name"] = await name_of(p["uid"])
    return profs


def row(p: dict, rank: int, uid: str, **extra) -> dict:
    c = card(p)
    return {"rank": rank, "pid": c["pid"], "name": p.get("name") or f"Guest · {c['pid'][1:5]}", "avatar": c["avatar"], "frame": c["frame"], "crown": c["crown"], "you": p["uid"] == uid, **extra}


# ---------- All India XP board ----------
_board: dict = {}


@router.get("/trophy/board")
async def xp_board(exam: str = "JEE", authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    if exam not in EXAMS:
        raise HTTPException(422, "Unknown exam.")
    test, field = await is_test(uid), f"exam_stats.{exam}.xp"
    q = {field: {"$gt": 0}, "test_player": test}
    key = (exam, test)
    hit = _board.get(key)
    if not hit or time.time() - hit[0] > 15:  # one read every 15 s serves everybody
        rows = await db()["rf_profiles"].find(q, {"_id": 0}).sort([(field, -1), ("uid", 1)]).limit(BOARD_SIZE).to_list(BOARD_SIZE)
        _board[key] = hit = (time.time(), rows)
    hidden = await hidden_for(uid)
    stats = lambda p: (p.get("exam_stats") or {}).get(exam) or {}  # noqa: E731
    shown = await named([dict(p) for p in hit[1] if p["uid"] not in hidden])
    items = [row(p, i + 1, uid, xp=stats(p).get("xp", 0), level=level_of(stats(p).get("xp", 0)), wins=stats(p).get("wins", 0)) for i, p in enumerate(shown)]
    me = await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0, "exam_stats": 1}) or {}
    xp = stats(me).get("xp", 0)
    rank = next((x["rank"] for x in items if x["you"]), None)
    if not rank and xp > 0:  # outside the top 100: everyone with more XP, then the ones level with you whose id sorts first
        rank = 1 + await db()["rf_profiles"].count_documents({**q, field: {"$gt": xp}}) + await db()["rf_profiles"].count_documents({"test_player": test, field: xp, "uid": {"$lt": uid}})
    return {"exam": exam, "items": items, "you": {"rank": rank, "xp": xp, "level": level_of(xp)} if rank else None, "test_board": test}


# ---------- Friends League ----------
async def hidden_before(uid: str, before: float) -> set:
    q = {"ts": {"$lt": before}}
    return {b["bid"] async for b in db()["rf_blocks"].find({"uid": uid, **q}, {"bid": 1})} | {b["uid"] async for b in db()["rf_blocks"].find({"bid": uid, **q}, {"uid": 1})}


async def circle(uid: str, before: Optional[float] = None) -> list:
    """Me and my friends (up to 500), blocked players taken out. `before`: the circle as it stood at that moment
    (friendships made before it, including ones ended later; only blocks made before it)."""
    if before:
        hidden = await hidden_before(uid, before)
        fids = [e["fid"] async for e in db()["rf_friends"].find({"uid": uid, "ts": {"$lt": before}}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS)]
        fids += [e["fid"] async for e in db()["rf_friends_ended"].find({"uid": uid, "ts": {"$lt": before}, "ended_ts": {"$gte": before}}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS)]
        fids = [f for f in dict.fromkeys(fids) if f not in hidden][:MAX_FRIENDS]
    else:
        hidden = await hidden_for(uid)
        fids = [e["fid"] async for e in db()["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS) if e["fid"] not in hidden]
    profs = await db()["rf_profiles"].find({"uid": {"$in": [uid, *fids]}}, {"_id": 0}).to_list(len(fids) + 1)
    return await named(profs if any(p["uid"] == uid for p in profs) else [*profs, {"uid": uid}])


async def week_start_real() -> float:
    """The real moment this league week began (Monday 00:00 IST on the daily clock, which QA may have moved)."""
    v = await dclock.now()
    d = datetime.fromtimestamp(v, dclock.IST)
    start = (d - timedelta(days=d.weekday())).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    return start - (v - time.time())


async def final_of(uid: str, last: str) -> dict:
    """Last week's result, frozen the first time it is read: friends added after the week ended never count, and
    unfriending or blocking someone afterwards cannot move you up the podium."""
    key = f"{uid}:{last}"
    got = await db()["rf_league_final"].find_one({"_id": key})
    if got:
        return got
    rows, mine, prize = await last_result(await circle(uid, before=await week_start_real()), uid, last)
    doc = {"_id": key, "items": rows[:3], "rank": mine["rank"] if mine else None, "prize": prize, "players": len(rows), "ts": time.time()}
    try:
        await db()["rf_league_final"].insert_one(doc)
    except DuplicateKeyError:
        return await db()["rf_league_final"].find_one({"_id": key})
    return doc


async def weekly(profs: list, uid: str, week: str) -> list:
    ws = {w["uid"]: w async for w in db()["rf_week_stats"].find({"_id": {"$in": [f"{p['uid']}:{week}" for p in profs]}})}
    val = lambda p: ((ws.get(p["uid"]) or {}).get("xp", 0), (ws.get(p["uid"]) or {}).get("wins", 0))  # noqa: E731
    ranked = sorted(profs, key=lambda p: (-val(p)[0], -val(p)[1], p["uid"]))
    return [row(p, i + 1, uid, xp=val(p)[0], wins=val(p)[1], level=level_of(p.get("xp", 0))) for i, p in enumerate(ranked)]


def all_time(profs: list, uid: str) -> list:
    ranked = sorted(profs, key=lambda p: (-p.get("xp", 0), -p.get("wins", 0), p["uid"]))
    return [row(p, i + 1, uid, xp=p.get("xp", 0), wins=p.get("wins", 0), level=level_of(p.get("xp", 0))) for i, p in enumerate(ranked)]


async def last_result(profs: list, uid: str, last: str):
    """Last week's final table (players who scored), my row and my prize: top 3 of a league with at least 3 active players."""
    rows = [x for x in await weekly(profs, uid, last) if x["xp"] > 0]
    mine = next((x for x in rows if x["you"]), None)
    return rows, mine, FRIEND_PRIZES[mine["rank"] - 1] if mine and mine["rank"] <= 3 and len(rows) >= 3 else 0


@router.get("/league/friends")
async def friends_league(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    now = await dclock.now()
    week, last = week_of(now), week_of(now - 7 * 86400)
    profs = await circle(uid)
    fin = await final_of(uid, last)
    hidden_pids = await pids_of(await hidden_for(uid))  # someone you block later leaves the podium picture (rank and prize stay)
    fin = {**fin, "items": [x for x in fin["items"] if x["you"] or x["pid"] not in hidden_pids]}
    claimed = bool(await db()["rf_claims"].find_one({"_id": f"{uid}:league:{last}"}, {"_id": 1}))
    return {"week": week, "ends_in": week_ends_in(now), "friends": len(profs) - 1, "items": (await weekly(profs, uid, week))[:BOARD_SIZE],
            "all_time": all_time(profs, uid)[:BOARD_SIZE], "prizes": FRIEND_PRIZES,
            "last": {"week": last, "items": fin["items"], "rank": fin["rank"], "prize": fin["prize"], "claimed": claimed, "can_claim": bool(fin["prize"]) and not claimed}}


@router.post("/league/friends/claim")
async def claim_friends(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    last = week_of(await dclock.now() - 7 * 86400)
    prize = (await final_of(uid, last))["prize"]
    if not prize:
        raise HTTPException(409, "No prize this time. Finish in the top 3 of a league with at least 3 active players.")
    try:  # once ever per week: the claim is its own document, then the coins move
        await db()["rf_claims"].insert_one({"_id": f"{uid}:league:{last}", "ts": time.time()})
    except DuplicateKeyError:
        raise HTTPException(409, "You already collected this prize.")
    p = await db()["rf_profiles"].find_one_and_update({"uid": uid}, {"$inc": {"coins": prize}}, upsert=True, return_document=True)
    return {"coins": prize, "coins_total": p.get("coins", prize)}


# ---------- Gang War legends ----------
_wars: dict = {}
_wars_lock = asyncio.Lock()
TOTALS = [{"$match": {"team_mode": True, "status": "finished"}},
          # Phase 102: carry only the fields the totals read (a finished battle also holds its whole question log)
          {"$project": {"_id": 0, "winner": 1, "players.uid": 1, "players.score": 1, "players.bot": 1, "players.team": 1, "players.forfeit": 1}},
          {"$unwind": "$players"}, {"$match": {"players.bot": {"$ne": True}}},
          {"$group": {"_id": "$players.uid", "score": {"$sum": "$players.score"}, "matches": {"$sum": 1},
                      "wins": {"$sum": {"$cond": [{"$and": [{"$eq": [{"$concat": ["team:", {"$ifNull": ["$players.team", ""]}]}, "$winner"]}, {"$ne": ["$players.forfeit", True]}]}, 1, 0]}}}},
          {"$sort": {"score": -1, "wins": -1, "_id": 1}}]


@router.get("/league/gangwar")
async def gang_war_board(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    # one pass over the battles every 20 s serves everybody; test players get their own board. Phase 102: one pass at a
    # time - requests arriving while it runs wait for it and share it (no pile-up of identical aggregates)
    if time.time() - _wars.get("ts", 0) > 20:
        await _refresh_wars()  # one aggregate at a time; the requests waiting on it then share its result
    top, keys, mine_of = _wars[await is_test(uid)]
    hidden = await hidden_for(uid)
    top = [x for x in top if x["_id"] not in hidden][:BOARD_SIZE]
    profs = {p["uid"]: p async for p in db()["rf_profiles"].find({"uid": {"$in": [x["_id"] for x in top]}}, {"_id": 0})}
    shown = await named([profs.get(x["_id"]) or {"uid": x["_id"]} for x in top])
    items = [row(p, i + 1, uid, score=x["score"], matches=x["matches"], wins=x["wins"], level=level_of(p.get("xp", 0))) for i, (p, x) in enumerate(zip(shown, top))]
    me = next((x for x in items if x["you"]), None)
    if not me and uid in mine_of:
        m = mine_of[uid]
        me = {"rank": bisect_left(keys, (-m["score"], -m["wins"])) + 1, "score": m["score"], "matches": m["matches"], "wins": m["wins"]}
    return {"items": items, "you": {k: me[k] for k in ("rank", "score", "matches", "wins")} if me else None, "size": BOARD_SIZE}


# ---------- Champions Wall ----------

async def _refresh_wars():
    async with _wars_lock:
        if time.time() - _wars.get("ts", 0) > 20:
            rows = await db()["rf_duels"].aggregate(TOTALS, allowDiskUse=True).to_list(None)
            fresh = {"ts": time.time()}
            for t in (False, True):
                mine = [x for x in rows if await is_test(x["_id"]) == t]
                fresh[t] = (mine[:BOARD_SIZE + 50], [(-x["score"], -x["wins"]) for x in mine], {x["_id"]: x for x in mine})
            _wars.clear()
            _wars.update(fresh)

@router.get("/cups/champions")
async def champions(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """The last Cup Night's champions (real players only), shown until the next night's doors open."""
    uid = await player(authorization, x_guest_id)
    now = time.time()
    t = await tonight(now)
    if now >= t["start"]:  # tonight's cups, as their champions are crowned
        show, until = t["base"], (await tonight(now + 86400))["doors"]
    elif now < t["doors"]:  # last night's, until tonight's doors open
        show, until = (await tonight(now - 86400))["base"], t["doors"]
    else:
        return {"day": None, "tonight": False, "items": [], "until_ts": t["start"], "time_label": t["time_label"]}
    docs = await db()["rf_cups"].find({"night": show, "status": "finished"}, {"_id": 0, "id": 1, "night_no": 1, "size": 1, "champion": 1, "title_no": 1,
                                                                           "players.uid": 1, "players.bot": 1}).to_list(100)
    won = [(c, c.get("champion")) for c in docs if any(p["uid"] == c.get("champion") and not p.get("bot") for p in c["players"])]
    hidden, test = await hidden_for(uid), await is_test(uid)
    won = [(c, u) for c, u in won if await is_test(u) == test]  # test champions only on test phones, like the boards
    profiles = {p["uid"]: p async for p in db()["rf_profiles"].find({"uid": {"$in": [u for _, u in won]}}, {"_id": 0})}
    await named(list(profiles.values()))
    items = []
    for c, u in sorted(won, key=lambda w: w[0].get("night_no") or 0):
        if u in profiles and u not in hidden:
            sq = squad_of(profiles[u])
            items.append({"cup_id": c["id"], "no": c.get("night_no"), "size": c["size"], "real_players": sum(not p.get("bot") for p in c["players"]),
                          "title_no": c.get("title_no") or 0, "you": u == uid, "squad": {"id": sq["id"], "level": sq["level"], "title": sq["title"]},
                          **{k: v for k, v in card(profiles[u]).items() if k in ("pid", "name", "avatar", "frame", "level", "crown")}})
    return {"day": show, "tonight": show == t["base"], "items": items[:12], "count": len(items), "until_ts": until, "time_label": t["time_label"],
            "doors_seconds": DOORS_SECONDS, "next_label": ist_time(t["start"] if now < t["start"] else (await tonight(now + 86400))["start"])}


async def backfill() -> None:
    """Update-only, once: XP earned before Phase 21 counts on the board of the exam the player studies (never overwrites)."""
    async for p in db()["rf_profiles"].find({"xp": {"$gt": 0}, "exam_stats": {"$exists": False}}, {"uid": 1, "xp": 1, "wins": 1, "exam": 1}):
        exam = p.get("exam") if p.get("exam") in EXAMS else "JEE"
        await db()["rf_profiles"].update_one({"uid": p["uid"], "exam_stats": {"$exists": False}},
                                             {"$set": {f"exam_stats.{exam}": {"xp": p["xp"], "wins": p.get("wins", 0)}, "test_player": await is_test(p["uid"])}})


async def ensure_indexes(d) -> None:
    for e in EXAMS:
        await d["rf_profiles"].create_index([("test_player", 1), (f"exam_stats.{e}.xp", -1), ("uid", 1)])
    await d["rf_week_stats"].create_index([("uid", 1), ("week", 1)])
    await d["rf_friends_ended"].create_index([("uid", 1), ("ts", 1)])
    await backfill()
    await d["rf_profiles"].update_many({"uid": {"$regex": "^g:(t19|t20|t21|qa)"}, "test_player": {"$ne": True}}, {"$set": {"test_player": True}})
