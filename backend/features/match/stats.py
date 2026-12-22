"""Phase 99a (REQ-9907): GET /api/match/v1/stats/levels: how Match levels actually play, per exam / subject / level band.

From verified solo rounds only (rules 2.0.0 sessions whose finish the server replayed: `verified.stars` is set). Per band of
10 levels (L1-10, L11-20, ...): rounds, clear rate, average stars, average round time and time-outs per round. A band is
shown only with >= 20 verified rounds. No personal fields: no player ids, names or counts of players. Test / QA players
(match_exam_xp.test_player: RF's rule plus the tscheck guests, features/match/boards.py) are left out, and so is any player
the boards do not know. Only exams whose Match portal is open (the same gate as every Match route). Cached 10 min per process.
"""
import time
from fastapi import APIRouter

from core.db import get_db
from features.match import identity
from features.match.store import CHAPTERS, SESSIONS

router = APIRouter(prefix="/stats", tags=["match-v1-stats"])
MIN_ROUNDS = 20
TTL_S = 600
_cache: dict = {"at": 0.0, "body": None}


def band_of(level: int) -> str:
    lo = (max(1, int(level)) - 1) // 10 * 10 + 1
    return f"L{lo}-{lo + 9}"


async def compute(db=None) -> dict:
    from features.match.duels.api import _gate
    db = db if db is not None else get_db()
    chapters = {c["chapter_id"]: c async for c in db[CHAPTERS].find({}, {"_id": 0, "chapter_id": 1, "exam": 1, "subject": 1})}
    xp = [x async for x in db["match_exam_xp"].find({}, {"_id": 0, "uid": 1, "test_player": 1})]
    real = {identity.mp_of(x["uid"]) for x in xp if not x.get("test_player")} - {identity.mp_of(x["uid"]) for x in xp if x.get("test_player")}
    rows = db[SESSIONS].aggregate([
        {"$match": {"status": "finished", "verified.stars": {"$exists": True}, "revise": {"$ne": True}}},
        {"$project": {"_id": 0, "player_id": 1, "chapter_id": 1, "level": "$config.level", "cleared": "$verified.cleared", "stars": "$verified.stars",
                      "elapsed": "$verified.elapsed_ms", "timeouts": {"$size": {"$ifNull": ["$verified.timeouts", []]}}}}])
    open_exam: dict = {}
    acc: dict = {}
    async for r in rows:
        ch = chapters.get(r.get("chapter_id"))
        if not ch or r.get("player_id") not in real or r.get("level") is None:
            continue
        ex = ch["exam"]
        if ex not in open_exam:
            open_exam[ex] = await _gate(ex)
        if not open_exam[ex]:
            continue
        a = acc.setdefault((ex, ch["subject"], band_of(r["level"])), {"rounds": 0, "cleared": 0, "stars": 0, "ms": 0, "timeouts": 0})
        a["rounds"] += 1
        a["cleared"] += 1 if r.get("cleared") else 0
        a["stars"] += r.get("stars") or 0
        a["ms"] += r.get("elapsed") or 0
        a["timeouts"] += r.get("timeouts") or 0
    bands = [{"exam": ex, "subject": subj, "band": band, "rounds": a["rounds"], "clear_rate": round(a["cleared"] / a["rounds"], 3),
              "avg_stars": round(a["stars"] / a["rounds"], 2), "avg_time_s": round(a["ms"] / a["rounds"] / 1000, 1),
              "timeouts_per_round": round(a["timeouts"] / a["rounds"], 2)}
             for (ex, subj, band), a in acc.items() if a["rounds"] >= MIN_ROUNDS]
    bands.sort(key=lambda b: (b["exam"], b["subject"], int(b["band"][1:].split("-")[0])))
    return {"min_rounds": MIN_ROUNDS, "bands": bands}


EXAMPLE = {"min_rounds": 20, "generated_at": 1797957299, "bands": [{"exam": "JEE", "subject": "Physics", "band": "L1-10", "rounds": 240, "clear_rate": 0.82,
                                                                    "avg_stars": 2.1, "avg_time_s": 34.5, "timeouts_per_round": 0.31}]}


@router.get("/levels", summary="How Match levels play: per exam / subject / 10-level band (clear rate, stars, time, time-outs); bands with >= 20 verified rounds; cached 10 min",
            responses={200: {"content": {"application/json": {"example": EXAMPLE}}}})
async def levels():
    now = time.time()
    if _cache["body"] is None or now - _cache["at"] > TTL_S:
        body = await compute()
        _cache.update(at=now, body={**body, "generated_at": int(now)})
    return _cache["body"]
