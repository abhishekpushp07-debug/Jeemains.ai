"""Phase 97c (Match W8, REQ-9720..9722, Q-9707): the Match Friends League and the Match All India board, on match_* collections.
League: the IST week (RF week_of: Monday 00:00 to Sunday 23:59, on the RF QA-shiftable dclock), ranked by weekly Match XP then wins
from match_week_stats (uid:week). Your circle (you + the shared friends list) is frozen for the week the first time it is read in
that week (match_league_circle uid:week); last week's standings are frozen in match_league_final on first read after the boundary.
Fewer than 3 active players -> empty state. Last week's top 3 claim 150 / 100 / 50 coins once (ref match:league:<week>; a second claim
is refused); like RF's claim, outside any daily ledger. All India: top 100 by cumulative Match XP per exam (match_exam_xp), plus your
own rank; test/QA players see only the test board and real players only real ones (RF's test_player rule); cached 20 s like RF."""
import time
from typing import Literal, Optional

from fastapi import APIRouter, Header

from core.db import get_db
from features.daily import clock as dclock
from features.daily.daily import is_test
from features.match import identity, period, rewards
from features.match.duels import api as D
from features.trophy.trophy import week_of

router = APIRouter(prefix="/boards", tags=["match-v1-boards"])
PRIZES, MIN_ACTIVE, CACHE_S = (150, 100, 50), 3, 20
_cache: dict = {}


async def circle(uid: str, week: str) -> list:
    db = get_db()
    row = await db["match_league_circle"].find_one({"_id": f"{uid}:{week}"})
    if row:
        return row["uids"]
    uids = sorted({uid, *await identity.friends(uid)})
    await db["match_league_circle"].update_one({"_id": f"{uid}:{week}"}, {"$setOnInsert": {"uids": uids, "uid": uid, "week": week, "ts": time.time()}}, upsert=True)
    return (await db["match_league_circle"].find_one({"_id": f"{uid}:{week}"}))["uids"]


async def _old(week: str) -> bool:
    """phase 140: a week that ended before the 3.0.0 period started reads (and stays) in the old, frozen period"""
    return week < week_of(await period.start_ts())


def _sfx(old: bool) -> str:
    return "" if old else period.SUFFIX


async def standings(uid: str, week: str) -> dict:
    uids = await circle(uid, week)
    sfx = _sfx(await _old(week))
    st = {d["uid"]: d async for d in get_db()["match_week_stats"].find({"_id": {"$in": [f"{u}:{week}{sfx}" for u in uids]}})}
    names = await identity.names(uids)
    rows = sorted(({"uid": u, "name": (names.get(u) or {}).get("name") or "Player", "xp": st.get(u, {}).get("xp", 0), "wins": st.get(u, {}).get("wins", 0)} for u in uids),
                  key=lambda r: (-r["xp"], -r["wins"], r["name"]))
    active = sum(1 for r in rows if r["xp"] > 0)
    for i, r in enumerate(rows):
        r.update(rank=i + 1, you=r["uid"] == uid, prize=PRIZES[i] if i < 3 and active >= MIN_ACTIVE and r["xp"] > 0 else 0)
    return {"week": week, "active": active, "empty": active < MIN_ACTIVE, "rows": [{k: v for k, v in r.items() if k != "uid"} for r in rows],
            "me": next(({k: v for k, v in r.items() if k != "uid"} for r in rows if r["uid"] == uid), None)}


async def final_of(uid: str, week: str) -> dict:
    db = get_db()
    fid = f"{uid}:{week}{_sfx(await _old(week))}"
    f = await db["match_league_final"].find_one({"_id": fid}, {"_id": 0})
    if not f:
        f = {**await standings(uid, week), "uid": uid, "frozen_ts": time.time()}
        await db["match_league_final"].update_one({"_id": fid}, {"$setOnInsert": f}, upsert=True)
        f = await db["match_league_final"].find_one({"_id": fid}, {"_id": 0})
    return f


async def _ref(week: str) -> str:
    return f"match:league:{week}{_sfx(await _old(week))}"


@router.get("/league", summary="This week's Match Friends League (weekly Match XP, then wins) and last week's frozen final + your prize")
async def league(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if not (await D._gate("JEE") or await D._gate("NEET")):
        return D.err(404, "not_available", "Match boards are not open yet")
    now = await dclock.now()
    last = await final_of(who["uid"], week_of(now - 7 * 86400))
    claimed = await get_db()["rf_awards"].find_one({"uid": who["uid"], "ref": await _ref(last["week"])}) is not None
    return {"this_week": await standings(who["uid"], week_of(now)), "last_week": {k: v for k, v in last.items() if k != "uid"},
            "prize": (last["me"] or {}).get("prize", 0), "claimed": claimed, "period": await period.info()}


@router.post("/league/claim", summary="Collect last week's top-3 prize (150 / 100 / 50 coins) once")
async def claim(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if not (await D._gate("JEE") or await D._gate("NEET")):
        return D.err(404, "not_available", "Match boards are not open yet")
    last = await final_of(who["uid"], week_of(await dclock.now() - 7 * 86400))
    prize = (last["me"] or {}).get("prize", 0)
    if not prize:
        return D.err(409, "no_prize", "No prize this time. Finish in the top 3 of a league with at least 3 active players.")
    ref = await _ref(last["week"])
    if await get_db()["rf_awards"].find_one({"uid": who["uid"], "ref": ref}):
        return D.err(409, "already_claimed", "You already collected this prize.")
    r = await rewards.award_match(get_db(), who["uid"], ref, "league", None, None, table=(0, prize), gems={}, uncapped=True)
    if not r or r.get("zero_reason") == "rewards off":
        return D.err(409, "already_claimed" if r == {} else "not_available", "You already collected this prize." if r == {} else "Match rewards are not open yet")
    if (await get_db()["match_payouts"].count_documents({"uid": who["uid"], "ref": ref})) > 1:
        return D.err(409, "already_claimed", "You already collected this prize.")
    return {"coins": r["coins"], "coins_total": r["coins_total"], "week": last["week"]}


MATCH_TEST_PREFIX = "tscheck"


async def is_test_player(uid: str, name: str | None = None) -> bool:
    """Match boards only (match_exam_xp, match_week_stats): RF's test rule, plus guests whose id or display name starts with "tscheck"
    (the tester's guests). RF's own rule (features.daily.daily.is_test) is unchanged."""
    if await is_test(uid):
        return True
    if uid.startswith("g:") and uid[2:].lower().startswith(MATCH_TEST_PREFIX):
        return True
    if name is None:
        name = ((await identity.names([uid])).get(uid) or {}).get("name") or ""
    return name.strip().lower().startswith(MATCH_TEST_PREFIX)


@router.get("/all-india", summary="Top 100 by cumulative Match XP for the exam, plus your own rank (cached 20 s)")
async def all_india(exam: Literal["JEE", "NEET"] = "JEE", authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if not await D._gate(exam):
        return D.err(404, "not_available", "Match boards are not open for this exam yet")
    test = await is_test_player(who["uid"])
    k = (exam, test, period.CURRENT)
    if k not in _cache or time.monotonic() - _cache[k][0] > CACHE_S:
        q = {"exam": exam, "xp": {"$gt": 0}, "test_player": test, "period": period.CURRENT}  # phase 140: this period's XP only
        top = [d async for d in get_db()["match_exam_xp"].find(q, {"_id": 0, "uid": 1, "xp": 1, "wins": 1}).sort([("xp", -1), ("uid", 1)]).limit(100)]
        names = await identity.names([d["uid"] for d in top])
        _cache[k] = (time.monotonic(), [{"rank": i + 1, "name": (names.get(d["uid"]) or {}).get("name") or "Player", "xp": d["xp"], "wins": d.get("wins", 0), "_uid": d["uid"]}
                                        for i, d in enumerate(top)])
    rows = _cache[k][1]
    mine = await get_db()["match_exam_xp"].find_one({"_id": period.key(f"{who['uid']}:{exam}")}) or {}
    xp = mine.get("xp", 0)
    q = {"exam": exam, "xp": {"$gt": 0}, "test_player": test, "period": period.CURRENT}
    rank = (1 + await get_db()["match_exam_xp"].count_documents({**q, "xp": {"$gt": xp}}) + await get_db()["match_exam_xp"].count_documents({**q, "xp": xp, "uid": {"$lt": who["uid"]}})) if xp else None
    return {"exam": exam, "top": [{**{k_: v for k_, v in r.items() if k_ != "_uid"}, "you": r["_uid"] == who["uid"]} for r in rows],
            "me": {"rank": rank, "xp": xp, "wins": mine.get("wins", 0)}, "cached_s": CACHE_S, "period": await period.info()}


async def backfill_test_players(db) -> dict:
    """one-off (97 tester leftovers): mark Match board rows of "tscheck" guests as test players; RF rows are never touched"""
    out = {}
    for col in ("match_exam_xp", "match_week_stats"):
        n = 0
        for uid in await db[col].distinct("uid", {"test_player": {"$ne": True}}):
            if await is_test_player(uid):
                n += (await db[col].update_many({"uid": uid, "test_player": {"$ne": True}}, {"$set": {"test_player": True}})).modified_count
        out[col] = n
    return out
