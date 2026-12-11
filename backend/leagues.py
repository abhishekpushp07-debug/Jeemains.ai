"""Leagues and boards.

Friends League: you and your friends ranked by the week's XP (Monday to Sunday, IST); last week's top 3 collect coins.
Gang War board: the top 100 scorers of every Gang vs Gang battle ever played (no weekly table).
"""
import time
from bisect import bisect_left
from typing import Optional

from fastapi import APIRouter, Header, HTTPException

from exam_groups import Exam, require_active_exam
from gamify import crown_of, ist_week, level_of, week_ends_in
from shared_pass import SharedPass
from shop import equipped_of, safe_avatar
from social import blocked_uids, public_name
from jl_track import track_wallet

FRIEND_PRIZES = (150, 100, 50)
EMPTY = {"xp": 0, "wins": 0, "correct": 0, "matches": 0}
BOARD_SIZE = 100


def week_stats(p: dict, key: str) -> dict:
    """A player's totals for one league week (this week's, or last week's once the week has turned)."""
    for field in ("week_stats", "last_week"):
        s = p.get(field) or {}
        if s.get("week") == key:
            return {**EMPTY, **s}
    return {**EMPTY, "week": key}


def exam_week(p: dict, exam: str, key: str) -> dict:
    """A player's totals for one league week in one exam (Witcircle v6 part 3: leagues kept per exam). A week played
    before that has only the shared week, which was all JEE then."""
    weeks = p.get("league_weeks") or {}
    if any(key in (weeks.get(e) or {}) for e in weeks):
        return {**EMPTY, **((weeks.get(exam) or {}).get(key) or {}), "week": key}
    return week_stats(p, key) if exam == "JEE" else {**EMPTY, "week": key}


def claim_key(exam: str, week: str) -> str:
    return f"f:{week}" if exam == "JEE" else f"f:{exam}:{week}"


async def record_battle(db, d: dict, win: str):
    """A Gang War ended: both gangs' all-time record, counted once."""
    for side in ("a", "b"):
        result = "ties" if win == "tie" else "wins" if win == "team:" + side else "losses"
        await db.rf_gangs.update_one({"id": d["teams"][side]["id"]}, {"$inc": {result: 1}})


def make_router(db, rf_user):
    r = APIRouter(prefix="/rf/league")
    last_week = lambda: ist_week(time.time() - 7 * 86400)  # noqa: E731

    # ---------- Friends League ----------
    async def circle(uid):
        """Me and my friends."""
        hidden = await blocked_uids(db, uid)
        fids = [e["fid"] for e in await db.rf_friends.find({"uid": uid}, {"_id": 0, "fid": 1}).batch_size(500).to_list(500) if e["fid"] not in hidden]
        profs = await db.rf_profiles.find({"uid": {"$in": [uid, *fids]}}).batch_size(len(fids) + 1).to_list(len(fids) + 1)
        return profs if any(p["uid"] == uid for p in profs) else [*profs, {"uid": uid}]

    def table(profs, uid, value):
        ranked = sorted(profs, key=lambda p: (-value(p)[0], -value(p)[1], p["uid"]))
        return [{"rank": i + 1, "pid": p.get("pid"), "name": public_name(p), "avatar": safe_avatar(p.get("avatar")), "frame": equipped_of(p).get("frame"),
                 "level": level_of(p.get("xp", 0)), "xp": value(p)[0], "wins": value(p)[1], "you": p["uid"] == uid, "crown": crown_of(p)} for i, p in enumerate(ranked)]

    def weekly(profs, uid, key, exam):
        return table(profs, uid, lambda p: (exam_week(p, exam, key)["xp"], exam_week(p, exam, key)["wins"]))

    def friend_result(profs, uid, key, exam):
        """Last week's final table (players who scored), my row, and my prize: top 3 of a league with at least 3 active players."""
        rows = [x for x in weekly(profs, uid, key, exam) if x["xp"] > 0]
        mine = next((x for x in rows if x["you"]), None)
        return rows, mine, FRIEND_PRIZES[mine["rank"] - 1] if mine and mine["rank"] <= 3 and len(rows) >= 3 else 0

    @r.get("/friends")
    async def friends_league(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Me and my friends in this exam's league (JEE and NEET each have their own; coins are the same wallet)."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        profs = await circle(uid)
        last = last_week()
        rows, mine, prize = friend_result(profs, uid, last, exam)
        claimed = claim_key(exam, last) in (next(p for p in profs if p["uid"] == uid).get("league_claims") or [])
        neet = lambda p, k: ((p.get("exam_stats") or {}).get("NEET") or {}).get(k, 0)  # noqa: E731
        # All-time: NEET's own XP and wins; JEE's is everything else (older play has no exam mark, and it was all JEE).
        stat = lambda p, k: neet(p, k) if exam == "NEET" else max(p.get(k, 0) - neet(p, k), 0)  # noqa: E731
        return {"week": ist_week(), "ends_in": week_ends_in(), "friends": len(profs) - 1, "exam": exam, "items": weekly(profs, uid, ist_week(), exam)[:100],
                "all_time": table(profs, uid, lambda p: (stat(p, "xp"), stat(p, "wins")))[:100], "prizes": FRIEND_PRIZES,
                "last": {"week": last, "items": rows[:3], "rank": mine["rank"] if mine else None, "prize": prize, "claimed": claimed, "can_claim": bool(prize) and not claimed}}

    @r.post("/friends/claim")
    async def claim_friends(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        last = last_week()
        _, _, prize = friend_result(await circle(uid), uid, last, exam)
        if not prize:
            raise HTTPException(409, "No prize this time. Finish in the top 3 of a league with at least 3 active players.")
        key = claim_key(exam, last)
        p = await db.rf_profiles.find_one_and_update({"uid": uid, "league_claims": {"$ne": key}}, {"$inc": {"coins": prize}, "$addToSet": {"league_claims": key}}, return_document=True)
        if not p:
            raise HTTPException(409, "You already collected this prize.")
        track_wallet(uid, {"coins": prize}, "league_prize", key=f"league:{last}" if exam == "JEE" else f"league:{exam}:{last}")
        return {"coins": prize, "coins_total": p["coins"]}

    # ---------- Gang War board ----------
    totals = [{"$match": {"team_mode": True, "status": "finished"}}, {"$unwind": "$players"}, {"$match": {"players.bot": {"$ne": True}}},
              {"$group": {"_id": "$players.uid", "score": {"$sum": "$players.score"}, "matches": {"$sum": 1},
                          "wins": {"$sum": {"$cond": [{"$in": ["$players.uid", {"$ifNull": ["$winners", []]}]}, 1, 0]}}}}]
    order = {"$sort": {"score": -1, "wins": -1, "_id": 1}}

    async def read_standings(exam):
        """Every Gang War player's total in this exam's battles, in board order: (top rows, everyone's (-score, -wins) in
        order, totals by player). One pass over the battles every 20 s serves everybody, whatever their rank."""
        rows = await (await db.rf_duels.aggregate([{"$match": {**totals[0]["$match"], "exam": exam if exam == "NEET" else {"$ne": "NEET"}}}, *totals[1:], order], allowDiskUse=True)).to_list(None)
        return rows[:BOARD_SIZE], [(-x["score"], -x["wins"]) for x in rows], {x["_id"]: x for x in rows}

    standings = SharedPass(read_standings, keep=20, size=2)  # one board per exam (Witcircle v6 part 3)
    r.warm_standings = lambda: standings.get("JEE")  # the first pass runs right after a server starts

    @r.get("/gangwar")
    async def gang_war_board(exam: Optional[Exam] = None, x_rf_user: Optional[str] = Header(None)):
        """Everyone who played Gang vs Gang in this exam, ranked by the points they scored for their gang. Top 100, all time."""
        uid, exam = rf_user(x_rf_user), require_active_exam(exam)
        rows, keys, mine_of = await standings.get(exam)
        profs = {p["uid"]: p for p in await db.rf_profiles.find({"uid": {"$in": [x["_id"] for x in rows] + [uid]}}).to_list(len(rows) + 1)}
        items = [{"rank": i + 1, "pid": (profs.get(x["_id"]) or {}).get("pid"), "name": public_name(profs.get(x["_id"]) or {}), "avatar": safe_avatar((profs.get(x["_id"]) or {}).get("avatar")),
                  "frame": equipped_of(profs.get(x["_id"]) or {}).get("frame"), "level": level_of((profs.get(x["_id"]) or {}).get("xp", 0)),
                  "score": x["score"], "matches": x["matches"], "wins": x["wins"], "you": x["_id"] == uid, "crown": crown_of(profs.get(x["_id"]) or {})} for i, x in enumerate(rows)]
        me = next((x for x in items if x["you"]), None)
        if not me and uid in mine_of:  # outside the top 100: everyone with a higher score, or the same score and more wins, is ahead
            mine = mine_of[uid]
            me = {"rank": bisect_left(keys, (-mine["score"], -mine["wins"])) + 1, "score": mine["score"], "matches": mine["matches"], "wins": mine["wins"]}
        return {"items": items, "you": {k: me[k] for k in ("rank", "score", "matches", "wins")} if me else None, "size": BOARD_SIZE}

    return r
