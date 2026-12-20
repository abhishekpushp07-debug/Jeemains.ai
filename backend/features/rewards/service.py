"""Phase 14: rewards, Weak Topic Sprint, Revision cards and the Practice Rival — the old app's rules and numbers
(gamify.py, revision.py, duels.py), on our own sprints. One profile per player uid ("a:<account>" / "g:<guest>").
Every round pays once: the ref is recorded in the same atomic write as the money (pay_once), and only the call that
closed the round pays at all."""
import asyncio
import math
import random
import time
from datetime import datetime, timedelta, timezone
from typing import Optional

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

IST = timezone(timedelta(hours=5, minutes=30))
BADGES = {
    "first_sprint": ("First Sprint", "Finished your first Rapid Fire session"),
    "first_win": ("First Blood", "Won your first duel"),
    "streak_3": ("On Fire", "3-day Rapid Fire streak"),
    "streak_7": ("Unstoppable", "7-day Rapid Fire streak"),
    "streak_30": ("Legend", "30-day Rapid Fire streak"),
    "sharpshooter": ("Sharpshooter", "90%+ accuracy in a 30-card run"),
    "perfect": ("Flawless", "Every card correct in a session of 10+"),
    "duelist_10": ("Duelist", "Played 10 duels"),
    "champion_10": ("Champion", "Won 10 duels"),
    "cup_champion": ("Cup Champion", "Won a knockout cup"),
}
MILESTONES = ((3, "red"), (5, "blue"), (10, "emerald"), (15, "gold"), (20, "kohinoor"))
DIAMONDS = tuple(c for _, c in MILESTONES)
NO_ANSWER = "Answer at least one card to earn XP, coins and keep your streak alive."


def level_of(xp: int) -> int:
    return int(math.sqrt(max(0, xp) / 100)) + 1


def level_floor(level: int) -> int:
    return (level - 1) ** 2 * 100


def ist_day(ts: Optional[float] = None) -> str:
    return datetime.fromtimestamp(ts if ts is not None else time.time(), IST).strftime("%Y-%m-%d")


def phoenix(outcomes: list) -> tuple:
    """Diamonds won and the longest streak in one round. Wrong, timed-out and skipped cards restart the count."""
    won, streak, best = {}, 0, 0
    for o in outcomes:
        streak = streak + 1 if o == "correct" else 0
        best = max(best, streak)
        for at, colour in MILESTONES:
            if streak == at:
                won[colour] = won.get(colour, 0) + 1
    return won, best


def streak_after(p: dict, now: float, freeze_ok: bool = True) -> tuple:
    """(streak, uses a freeze) for a played round. A freeze covers exactly one missed IST day."""
    today, yday, before = ist_day(now), ist_day(now - 86400), ist_day(now - 2 * 86400)
    last, streak = p.get("last_day"), p.get("streak", 0)
    if last == today:
        return streak, False
    if last == yday:
        return streak + 1, False
    if freeze_ok and last == before and p.get("freezes", 0) > 0:
        return streak + 1, True
    return 1, False


def shown_streak(p: dict, now: Optional[float] = None) -> int:
    now = now or time.time()
    return p.get("streak", 0) if p.get("last_day") in (ist_day(now), ist_day(now - 86400)) else 0


def payout(kind: str, correct: int, total: int, answered: int, won: Optional[bool]) -> tuple:
    """(xp, coins, won) — gamify.award's formula. A win needs at least 5 correct."""
    acc = correct / answered if answered else 0
    perfect = total >= 10 and correct == total
    if won and correct < 5:
        won = False
    xp = correct * 10 + (25 if acc >= 0.8 and answered >= 10 else 0) + (50 if perfect else 0) + (60 if won else 20 if kind == "duel" and answered else 10 if kind == "bot" else 0)
    coins = (correct * 2 if kind != "bot" else correct) + (50 if won else 0) + (30 if perfect else 0)
    return xp, coins, bool(won)


def crown_of(p: dict) -> Optional[dict]:
    """The champion's crown next to a player's name: every Knockout Cup they won, and how many of those beat real players."""
    won = p.get("cups_won", 0)
    return {"won": won, "real": min(p.get("cups_real", 0), won)} if won else None


def public_profile(p: dict) -> dict:
    lvl = level_of(p.get("xp", 0))
    return {"xp": p.get("xp", 0), "level": lvl, "level_floor": level_floor(lvl), "next_level_xp": level_floor(lvl + 1), "coins": p.get("coins", 0),
            "played_today": p.get("last_day") == ist_day(time.time()), "streak": shown_streak(p), "best_streak": p.get("best_streak", 0), "freezes": p.get("freezes", 0), "sessions": p.get("sessions", 0),
            "rival_games": p.get("rival_games", 0), "wins": p.get("wins", 0), "best_phoenix": p.get("best_phoenix", 0), "crown": crown_of(p),
            "diamonds": {c: int((p.get("diamonds") or {}).get(c, 0)) for c in DIAMONDS},
            "badges": [{"id": b, "title": t, "body": body, "earned": b in p.get("badges", [])} for b, (t, body) in BADGES.items()]}


async def award(db, uid: str, ref: str, kind: str, outcomes: list, won: Optional[bool] = None, diamonds_ok: bool = True, now: Optional[float] = None,
                exam: Optional[str] = None) -> dict:
    """Pays one round once (per uid + ref) and returns the reward the result shows. kind: solo | bot."""
    now = now or time.time()
    correct = sum(o == "correct" for o in outcomes)
    answered = sum(o in ("correct", "incorrect") for o in outcomes)
    total = len(outcomes)
    try:
        await db["rf_awards"].insert_one({"uid": uid, "ref": ref, "ts": now})
    except DuplicateKeyError:  # paid (or being paid) by another call: hand back what it paid
        for _ in range(30):
            prev = await db["rf_awards"].find_one({"uid": uid, "ref": ref}, {"_id": 0})
            if prev and prev.get("reward"):
                return prev["reward"]
            await asyncio.sleep(0.1)
        return {}
    p = await db["rf_profiles"].find_one({"uid": uid}) or {}
    xp, coins, won = payout(kind, correct, total, answered, won)
    played = answered > 0
    if not played:
        xp, coins = 0, 0  # REQ-243: an all-skip round pays nothing
    gems, best_run = phoenix(outcomes)
    gems = gems if diamonds_ok and played else {}
    held = await reward_hold(db, uid, now)
    if held and kind == "duel":  # root (Phase 71): 24 h after a PIN reset, battle rewards are held
        xp, coins, gems, won = 0, 0, {}, False
    used_freeze = False
    if played:
        streak, used_freeze = streak_after(p, now)
        if used_freeze:  # spend the freeze only if no other round spent it a moment ago
            spent = await db["rf_profiles"].update_one({"uid": uid, "freezes": {"$gt": 0}, "last_day": p.get("last_day")}, {"$inc": {"freezes": -1}, "$set": {"last_day": ist_day(now - 86400)}})
            if not spent.modified_count:
                used_freeze = False
                p = await db["rf_profiles"].find_one({"uid": uid}) or {}
                streak, _ = streak_after(p, now, freeze_ok=False)
    else:
        streak = shown_streak(p, now)
    inc = {"xp": xp, "coins": coins, "cards_correct": correct, **{f"diamonds.{c}": n for c, n in gems.items()}}
    if kind == "solo" and played:
        inc["sessions"] = 1
    if kind == "bot":
        inc["rival_games"] = 1
        inc["wins"] = 1 if won else 0
    sets = {"streak": streak, "last_day": ist_day(now)} if played and p.get("last_day") != ist_day(now) else {}
    update = {"$inc": inc, "$max": {"best_streak": streak, "best_phoenix": best_run}, **({"$set": sets} if sets else {})}
    try:
        fresh = await db["rf_profiles"].find_one_and_update({"uid": uid, "paid_refs": {"$ne": ref}}, {**update, "$push": {"paid_refs": {"$each": [ref], "$slice": -40}}},
                                                            upsert=True, return_document=ReturnDocument.AFTER)
    except DuplicateKeyError:
        fresh = None
    p = fresh or await db["rf_profiles"].find_one({"uid": uid}) or {}
    acc = correct / answered if answered else 0
    have = set(p.get("badges", []))
    rules = {"first_sprint": p.get("sessions", 0) >= 1, "first_win": p.get("wins", 0) >= 1, "streak_3": streak >= 3, "streak_7": streak >= 7, "streak_30": streak >= 30,
             "sharpshooter": answered >= 25 and acc >= 0.9, "perfect": total >= 10 and correct == total}
    new = [b for b, ok in rules.items() if ok and b not in have]
    if new:
        await db["rf_profiles"].update_one({"uid": uid}, {"$addToSet": {"badges": {"$each": new}}})
    before, after = level_of(p.get("xp", 0) - xp), level_of(p.get("xp", 0))
    reward = {"xp": xp, "coins": coins, "streak": streak, "freeze_used": used_freeze, "level_before": before, "level_after": after, "level_up": after > before,
              "xp_total": p.get("xp", 0), "coins_total": p.get("coins", 0), "level_floor": level_floor(after), "next_level_xp": level_floor(after + 1),
              "played": played, "diamonds": gems, "phoenix_streak": best_run, "won": won, "note": None if played else NO_ANSWER,
              "new_badges": [{"id": b, "title": BADGES[b][0], "body": BADGES[b][1]} for b in new]}
    if held:
        reward["note"], reward["held_until"] = HELD_NOTE, held
    await db["rf_awards"].update_one({"uid": uid, "ref": ref}, {"$set": {"reward": reward}})
    await db["rf_day_stats"].update_one({"_id": f"{uid}:{ist_day(now)}"}, {"$inc": {  # daily quests and Diamond Rush (Phase 20), counted once per paid round
        "sprints": int(kind == "solo" and played and not ref.startswith("daily:")), "correct": correct, "wins": int(won is True), "gems": sum(gems.values())}}, upsert=True)
    from features.trophy.trophy import count_round  # Phase 21: the All India XP board and the Friends League week
    if not held:  # ... and nothing counts on the leaderboards (All India XP board, Friends League)
        await count_round(db, uid, exam, xp, bool(won), correct, played and kind == "duel")
    return reward


HELD_NOTE = "Your PIN was reset in the last 24 h, so leaderboard and battle rewards are on hold until then."


async def reward_hold(db, uid: str, now: float) -> Optional[str]:
    """ISO time the post-reset hold ends, if this account is in one (root, Phase 71: PIN reset = number + new PIN, so a reset
    by someone else can't cash in on the leaderboards or battles straight away)."""
    if not uid.startswith("a:"):
        return None
    from bson import ObjectId
    key = uid[2:]
    acc = await db["accounts"].find_one({"_id": ObjectId(key) if ObjectId.is_valid(key) else key}, {"rewards_hold_until": 1})
    until = (acc or {}).get("rewards_hold_until")
    if not until:
        return None
    if until.tzinfo is None:
        until = until.replace(tzinfo=timezone.utc)
    return until.isoformat() if until.timestamp() > now else None


async def merge_rewards(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Guest -> account, once (the merge registry guarantees once): XP, coins, diamonds and counters add up; the streak
    keeps the better of the two (with its last day)."""
    g = await db["rf_profiles"].find_one({"uid": f"g:{guest_id}"})
    if not g:
        return {"rewards": False}
    a = await db["rf_profiles"].find_one({"uid": f"a:{account['_id']}"}) or {}
    inc = {k: g.get(k, 0) for k in ("xp", "coins", "cards_correct", "sessions", "rival_games", "wins") if g.get(k)}
    inc.update({f"diamonds.{c}": n for c, n in (g.get("diamonds") or {}).items() if n})
    sets = {}
    if shown_streak(g) > shown_streak(a):
        sets = {"streak": g.get("streak", 0), "last_day": g.get("last_day")}
    await db["rf_profiles"].update_one({"uid": f"a:{account['_id']}"}, {"$inc": inc, "$max": {"best_streak": g.get("best_streak", 0), "best_phoenix": g.get("best_phoenix", 0)},
                                                                        "$addToSet": {"badges": {"$each": g.get("badges", [])}}, **({"$set": sets} if sets else {})}, upsert=True)
    await db["rf_profiles"].update_one({"uid": f"g:{guest_id}"}, {"$set": {"merged_into": str(account["_id"]), "xp": 0, "coins": 0, "diamonds": {}, "streak": 0, "sessions": 0}})
    return {"rewards": True}


# ---------- weak subtopics and revision (revision.py) ----------
MIN_MISSES, MAX_TOPICS = 2, 8


async def card_marks(db, uid: str, exam: str) -> dict:
    """card id -> {misses, tries, latest, chapter, topic, chapter_id} from the player's finished rounds (oldest first)."""
    marks: dict = {}
    async for s in db["rf_sessions"].find({"user_id": uid, "exam": exam, "status": "completed"}, {"_id": 0, "results": 1, "links": 1}).sort("completed_at", 1).limit(400):
        for r in s.get("results") or []:
            if r["outcome"] == "skipped":
                continue
            m = marks.setdefault(r["card_id"], {"misses": 0, "tries": 0, "latest": None, "chapter": r.get("chapter", ""), "topic": r.get("topic") or r.get("chapter", ""),
                                                "chapter_id": (s.get("links") or {}).get(r["card_id"], "")})
            m["tries"] += 1
            m["misses"] += r["outcome"] in ("incorrect", "timed_out")
            m["latest"] = r["outcome"]
    return marks


async def weak_topics(db, uid: str, exam: str) -> list:
    topics: dict = {}
    for cid, m in (await card_marks(db, uid, exam)).items():
        t = topics.setdefault((m["chapter_id"], m["topic"]), {"chapter": m["chapter"], "chapter_id": m["chapter_id"], "topic": m["topic"], "misses": 0, "tries": 0, "weak_ids": []})
        t["misses"] += m["misses"]
        t["tries"] += m["tries"]
        if m["misses"] and m["latest"] != "correct":
            t["weak_ids"].append(cid)
    ranked = sorted((t for t in topics.values() if t["weak_ids"]), key=lambda t: (-t["misses"], -t["misses"] / t["tries"], t["topic"]))
    often = [t for t in ranked if t["misses"] >= MIN_MISSES and len(t["weak_ids"]) >= 2]
    return (often if len(often) >= 3 else ranked)[:MAX_TOPICS]


async def weak_chapters(db, uid: str, exam: str) -> list:
    rows: dict = {}
    marks = await card_marks(db, uid, exam)
    for cid, m in sorted(marks.items(), key=lambda x: (-x[1]["misses"], x[0])):
        if m["misses"] and m["latest"] != "correct":
            row = rows.setdefault(m["chapter_id"], {"chapter": m["chapter"], "chapter_id": m["chapter_id"], "misses": 0, "card_ids": []})
            row["misses"] += m["misses"]
            row["card_ids"].append(cid)
    out = sorted(rows.values(), key=lambda r: (-r["misses"], r["chapter"]))[:150]
    return [{**r, "remaining": len(r["card_ids"]), "card_ids": r["card_ids"][:30]} for r in out]


# ---------- Practice Rival (duels.py vs_bot) ----------
def make_bot() -> dict:
    return {"pace": round(random.uniform(4.0, 6.5), 2), "acc": round(random.uniform(0.55, 0.8), 2), "seed": random.randrange(1 << 30), "gap": 1 + random.randrange(3)}


def bot_scores(bot: dict, mine: list) -> list:
    """The rival's score after each card (n = 1..len(mine)), with the rubber band: once the student has 5+ correct and
    the bot would catch up, it is held 1–3 behind. `mine` is the student's outcome per card."""
    s, runs = bot["seed"] & 0xFFFFFFFF, []
    for _ in mine:  # the same tiny LCG as the app (src/rapid/api.ts botScores), so the live bar and the result agree
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        runs.append(s / 4294967296 < bot["acc"])
    score, out, me = 0, [], 0
    for n, o in enumerate(mine, start=1):
        me += o == "correct"
        natural = max(score, sum(runs[:n]))
        score = (score if score >= me else max(score, me - bot["gap"])) if me >= 5 and natural >= me else natural
        out.append(score)
    return out


def rival_hits(bot: dict, total: int, seconds: float) -> int:
    """How many of its first n = floor(seconds / pace) cards the rival got right (the same hits as bot_scores)."""
    n = total if seconds == float("inf") else max(0, min(total, int(seconds / bot["pace"])))
    s, hits = bot["seed"] & 0xFFFFFFFF, 0
    for _ in range(n):
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        hits += s / 4294967296 < bot["acc"]
    return hits


def rival_after(bot: dict, total: int, seconds: float, me: int, prev: int) -> int:
    """the old app's simulate_bot: never lower than prev; held 1-3 behind once the student has 5+ and the rival would catch up."""
    natural = max(prev, rival_hits(bot, total, seconds))
    if me >= 5 and natural >= me:
        return prev if prev >= me else max(prev, me - bot["gap"])
    return natural
