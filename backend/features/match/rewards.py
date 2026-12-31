"""Phase 97a (Match W8, REQ-9701..9709, 9723, 9724): what Match pays back. One app wallet, separate boards.

award_match() pays a verified Match game once (per uid + ref, the RF rf_awards unique index) into the shared rf_profiles wallet:
xp, coins and diamonds ($inc, upsert, exactly like RF's award). Level is the RF level_of(xp) (RF never stores a level field).
It NEVER writes rf_profiles.exam_stats.*, rf_week_stats, rf_day_stats, the streak, badges, sessions/wins or paid_refs: RF boards,
league, quests and streak stay exactly as they are. Match boards get their own collections (match_week_stats, match_exam_xp).

Anti-farming from day 1 (requirement): >= 20 s verified elapsed and >= 6 board-changing moves, daily XP/coin caps per IST day,
5 paid duels a day per human opponent, 10 paid practice-rival duels a day, the 3rd+ clear of the same level on the same IST day
pays 0, the RF reward_hold after a PIN reset. Every zero (or capped) payout records its reason for the result screen.
Diamonds: the Match phoenix run over consecutive verified clears (solo or duel) at 3/5/10/15/20; a failed round resets it; a
forfeit pays none (and resets it). Rewards pay only when the exam's portal flag is on or DEV_ROUTES=1 (REQ-9724)."""
import asyncio
import time
from typing import Optional

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from features.colleges import mode
from features.rewards.service import MILESTONES, ist_day, level_floor, level_of, reward_hold
from features.trophy.trophy import week_of

# calibrated 22 Dec (phase97/economy_calibration.md): the requirement's starting table x SCALE on XP, shape kept; coins as written
SCALE = 7.89  # CTO (d): Match median XP/min 60.2 v the RF student model 60.0 (ratio 1.00); phase97/economy_calibration.md
BASE = {"solo": {"attempt": 5, "clear": 20, "per_star": 10, "coins_per_star": 2},
        "duel": {"played": 20, "win": 60, "win_coins": 50},
        "rival": {"played": 10, "win": 20, "win_coins": 10}}


COIN_SCALE = 2.39  # coins/min (time-weighted mean; the Match median is 0) 14.02 v RF model 13.96 (ratio 1.00)


def build_pay(scale: float, coin_scale: float) -> dict:
    x = lambda v: max(5, int(5 * round(v * scale / 5)))  # noqa: E731
    c = lambda v: max(1, int(round(v * coin_scale)))  # noqa: E731
    return {"solo": {"attempt": x(5), "clear": x(20), "per_star": x(10), "coins_per_star": c(2)},
            "duel": {"played": x(20), "win": x(60), "win_coins": c(50)},
            "rival": {"played": x(10), "win": x(20), "win_coins": c(10)},
            "room": {"played": x(20), "first": x(60), "first_coins": c(40), "second": x(30), "second_coins": c(15)},
            "gangwar": {"played": x(20), "win": x(40), "win_coins": c(30)}}


PAY = build_pay(SCALE, COIN_SCALE)
CAPS = {"xp_day": 3600, "coins_day": 850,  # CTO: 60 min x the calibrated median rates (60.2 XP/min, 14.0 coins/min); see the doc
         "same_rival": 5, "practice": 10, "repeat_clears": 2, "min_ms": 20000, "min_moves": 6}
DAYS, RUNS, WEEK, EXAM_XP, PAYOUTS = "match_reward_days", "match_reward_runs", "match_week_stats", "match_exam_xp", "match_payouts"
REASONS = ("too short", "not verified", "daily cap", "same rival limit", "practice limit", "reward hold", "repeat clear limit", "forfeit", "rewards off",
           "too few players")


def amounts(kind: str, v: dict, won: Optional[bool]) -> tuple:
    """(xp, coins) of the table for one verified game, before caps. kind: solo | duel (human v human) | rival (practice rival)."""
    p = PAY[kind]
    if kind == "solo":
        return p["attempt"] + ((p["clear"] + p["per_star"] * v["stars"]) if v["cleared"] else 0), (p["coins_per_star"] * v["stars"] if v["cleared"] else 0)
    return p["played"] + (p["win"] if won else 0), (p["win_coins"] if won else 0)


def short(v: Optional[dict]) -> Optional[str]:
    if not v:
        return "not verified"
    return "too short" if v.get("elapsed_ms", 0) < CAPS["min_ms"] or v.get("moves", 0) < CAPS["min_moves"] else None


async def rewards_on(db, exam: Optional[str]) -> bool:
    if mode.dev_routes():
        return True
    from features.match.portal import portal_flags
    return bool((await portal_flags(db)).get(exam))


def zero(reason: str) -> dict:
    return {"paid": False, "xp": 0, "coins": 0, "diamonds": {}, "zero_reason": reason, "capped": False}


async def _day(db, uid: str, day: str, kind: str, xp: int, coins: int, counted: bool, opponent: Optional[str], level_key: Optional[str], cleared: bool) -> tuple:
    """compare-and-set on the student's IST-day ledger: (xp paid, coins paid, reason or None)"""
    _id = f"{uid}:{day}"
    for _ in range(50):
        d = await db[DAYS].find_one({"_id": _id}) or {}
        reason = None
        if counted and kind == "duel" and opponent and (d.get("vs") or {}).get(opponent, 0) >= CAPS["same_rival"]:
            reason = "same rival limit"
        elif counted and kind == "rival" and d.get("rival", 0) >= CAPS["practice"]:
            reason = "practice limit"
        elif counted and kind == "solo" and cleared and level_key and (d.get("clears") or {}).get(level_key, 0) >= CAPS["repeat_clears"]:
            reason = "repeat clear limit"
        if reason:
            return 0, 0, reason
        px, pc = min(xp, max(0, CAPS["xp_day"] - d.get("xp", 0))), min(coins, max(0, CAPS["coins_day"] - d.get("coins", 0)))
        inc = {"xp": px, "coins": pc, "games": 1, "v": 1}
        if counted:
            if kind == "duel" and opponent:
                inc[f"vs.{opponent}"] = 1
            if kind == "rival":
                inc["rival"] = 1
            if kind == "solo" and cleared and level_key:
                inc[f"clears.{level_key}"] = 1
        try:
            r = await db[DAYS].update_one({"_id": _id, "v": d.get("v", 0)} if d else {"_id": _id, "v": {"$exists": False}},
                                          {"$inc": inc, "$set": {"uid": uid, "day": day}}, upsert=not d)
        except DuplicateKeyError:
            continue
        if r.modified_count or r.upserted_id is not None:
            return px, pc, ("daily cap" if (px < xp or pc < coins) else None)
    raise RuntimeError("match day ledger contention")


async def _run(db, uid: str, v: Optional[dict], forfeit: bool, counts: bool) -> tuple:
    """the Match phoenix run: (diamonds won now, run after)"""
    if forfeit or (v and counts and not v["cleared"]):
        await db[RUNS].update_one({"_id": uid}, {"$set": {"run": 0}}, upsert=True)
        return {}, 0
    if not (v and counts and v["cleared"]):
        r = await db[RUNS].find_one({"_id": uid}) or {}
        return {}, r.get("run", 0)
    r = await db[RUNS].find_one_and_update({"_id": uid}, {"$inc": {"run": 1}}, upsert=True, return_document=ReturnDocument.AFTER)
    await db[RUNS].update_one({"_id": uid}, {"$max": {"best": r["run"]}})
    return {c: 1 for at, c in MILESTONES if r["run"] == at}, r["run"]


async def award_match(db, uid: str, ref: str, kind: str, exam: Optional[str], v: Optional[dict], won: Optional[bool] = None,
                      opponent: Optional[str] = None, level_key: Optional[str] = None, forfeit: bool = False, now: Optional[float] = None,
                      table: Optional[tuple] = None, reason: Optional[str] = None, gems: Optional[dict] = None, uncapped: bool = False) -> dict:
    """Pays one Match game once and returns the `reward` the result screen shows ("+40 XP · +4 coins" or the zero reason).
    ref: match:solo:<session> | match:duel:<duel id>. v: the server-verified result (rounds._verify / the duel seat's final)."""
    now = now or time.time()
    if not await rewards_on(db, exam):
        return zero("rewards off")
    try:
        await db["rf_awards"].insert_one({"uid": uid, "ref": ref, "ts": now, "src": "match"})
    except DuplicateKeyError:  # paid (or being paid) by another call: hand back what it paid
        for _ in range(50):
            prev = await db["rf_awards"].find_one({"uid": uid, "ref": ref}, {"_id": 0})
            if prev and prev.get("reward"):
                return prev["reward"]
            await asyncio.sleep(0.1)
        return {}
    day = ist_day(now)
    reason = reason or ("forfeit" if forfeit else None if kind in ("cup", "league") else short(v))  # rooms / gang wars pass "too few players"
    held = await reward_hold(db, uid, now)
    if held and not reason:
        reason = "reward hold"
    xp, coins = (0, 0) if reason else (table or amounts(kind, v, won))  # rooms / gang wars pass their row (place / side) as `table`
    if uncapped:  # cup and league prizes: RF pays them outside any daily ledger (RF has no daily cap), so Match mirrors that
        px, pc, lim = xp, coins, None
    else:
        px, pc, lim = await _day(db, uid, day, kind, xp, coins, not reason, opponent, level_key, bool(v and v.get("cleared")))
    reason = reason or lim
    if gems is not None:  # cup prize diamonds (RF cup_gems); the phoenix run is untouched
        gems, run = ({} if held else gems), (await db[RUNS].find_one({"_id": uid}) or {}).get("run", 0)
    else:
        gems, run = ({}, 0) if held else await _run(db, uid, v, forfeit, not short(v))
    if reason in ("same rival limit", "practice limit", "repeat clear limit"):
        gems = {}
    inc = {"xp": px, "coins": pc, **{f"diamonds.{c}": n for c, n in gems.items()}}
    p = await db["rf_profiles"].find_one_and_update({"uid": uid}, {"$inc": inc}, upsert=True, return_document=ReturnDocument.AFTER)
    if not held and kind not in ("cup", "league"):  # Match's own boards (97c reads them); RF boards are never touched
        from features.match.boards import is_test_player
        test = await is_test_player(uid, p.get("name"))
        week = week_of(now)
        from features.match import period  # phase 140: rows of the 3.0.0 period ("@3"); older rows stay frozen
        await period.start_ts()
        await db[WEEK].update_one({"_id": period.key(f"{uid}:{week}")}, {"$set": {"uid": uid, "week": week, "exam": exam, "test_player": test, "period": period.CURRENT},
                                                            "$inc": {"xp": px, "wins": int(bool(won)), "games": 1, "clears": int(bool(v and v.get("cleared") and not reason))}}, upsert=True)
        if exam:
            await db[EXAM_XP].update_one({"_id": period.key(f"{uid}:{exam}")}, {"$set": {"uid": uid, "exam": exam, "test_player": test, "period": period.CURRENT}, "$inc": {"xp": px, "wins": int(bool(won))}}, upsert=True)
    before, after = level_of(p.get("xp", 0) - px), level_of(p.get("xp", 0))
    reward = {"paid": bool(px or pc or gems), "xp": px, "coins": pc, "diamonds": gems, "zero_reason": reason if not (px or pc) else None,
              "capped": reason == "daily cap", "reason": reason, "run": run, "won": bool(won) if won is not None else None,
              "level_before": before, "level_after": after, "level_up": after > before, "xp_total": p.get("xp", 0), "coins_total": p.get("coins", 0),
              "level_floor": level_floor(after), "next_level_xp": level_floor(after + 1), "held_until": held}
    await db["rf_awards"].update_one({"uid": uid, "ref": ref}, {"$set": {"reward": reward}})
    await db[PAYOUTS].insert_one({"uid": uid, "ref": ref, "kind": kind, "exam": exam, "day": day, "ts": now, "table": table or (amounts(kind, v, won) if v and kind in ("solo", "duel", "rival") else (0, 0)),
                                  **{k: reward[k] for k in ("xp", "coins", "diamonds", "zero_reason", "capped", "reason", "run")}})
    return reward
