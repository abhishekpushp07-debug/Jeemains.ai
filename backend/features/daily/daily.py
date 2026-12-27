"""All India Rapid (Phase 19; the old app's daily.py rules on Wit Cards' own cards): the same 45 cards for every student of an
exam each IST day (JEE: 15 Physics, 15 Chemistry, 15 Maths; NEET: 15 Physics, 15 Chemistry, 15 Biology; 15 different chapters
each, interleaved), 20 s a card, one try, one board.

The server deals one card at a time and keeps the clock: the answer key never reaches the phone before a card is answered,
a card can never be read before its turn, and the time on the board is the server's. Cards used on an earlier day never
come back; diagram cards, retired cards and duplicate prompts are never dealt. The run is paid once (Phase 14 award, ref
"daily:{exam}:{day}") and its wrong / timed-out cards go to Revision cards. Test players have their own board."""
import asyncio
import hashlib
import random
import time
from datetime import datetime
from typing import Literal, Optional

from bson import ObjectId
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.daily.clock import IST, day_before, day_ends, day_of, now as clock, qa_on
from features.rapid.router import chapters_for, gives_away, player, pool
from features.duels.social import make_pid
from features.store.look import look_of
from features.rewards.service import award, crown_of, level_of

router = APIRouter(prefix="/rf/daily", tags=["daily"])
AFTER = ReturnDocument.AFTER
SUBJECTS = {"JEE": ("Physics", "Chemistry", "Mathematics"), "NEET": ("Physics", "Chemistry", "Biology")}
PER_SUBJECT = 15
TOTAL = 45
CARD_SECONDS = 20
GRACE = 2.5  # seconds for the network, both ways
START_IN = 3.0  # the 3-2-1 before the first card
REVEAL = {"correct": 1.0, "incorrect": 2.4, "timed_out": 2.4, "skipped": 0.3}  # the next card shows after this
BOARD_TTL = 2.0  # the live board is read again at most every 2 s per server
Exam = Literal["JEE", "NEET"]
NOT_READY = "Today's All India Rapid is not ready yet. Please try again in a minute."


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Exam = "JEE"
    i: int = Field(ge=0, lt=TOTAL)
    choice: Optional[int] = Field(default=None, ge=0, le=3)
    skip: bool = False


class Start(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Exam = "JEE"


def db():
    return get_db()


_tests: dict = {}


QA_GUESTS = ("t19", "t20", "t21", "qa", "load118-")  # P118: the load-test guests are synthetic


async def is_test(uid: str) -> bool:
    """Test accounts (is_test) and QA guests ("t19…", "t20…", "t21…", "qa…") play on the test board, never on the real one."""
    if uid not in _tests:
        if len(_tests) > 5000:
            _tests.clear()
        if uid.startswith("g:"):
            _tests[uid] = uid[2:].startswith(QA_GUESTS)
        else:
            aid = uid[2:]
            doc = await db()["accounts"].find_one({"_id": ObjectId(aid)} if ObjectId.is_valid(aid) else {"_id": aid}, {"is_test": 1})
            _tests[uid] = bool((doc or {}).get("is_test"))
    return _tests[uid]


# ---------- the day's deck ----------
_decks: dict = {}  # "exam:day" -> (card ids, cards by id): a dealt deck never changes
_locks: dict = {}


async def deal(exam: str, day: str) -> list:
    key = f"{exam}:{day}"
    have = await db()["rf_daily"].find_one({"_id": key})
    if have:
        return have["card_ids"]
    qa = await qa_on() and day != day_of(time.time())  # a QA-clock day never uses up cards for the real days (and QA days never repeat among themselves)
    used = set(await db()["rf_daily"].distinct("card_ids", {"exam": exam, "day": {"$lt": day}, **({} if qa else {"qa": {"$ne": True}})}))  # never a card from an earlier day
    diagrams = set(await db()["content_cards"].distinct("id", {"diagram": {"$nin": [None, False, ""]}}))
    groups, chs = await pool(exam), chapters_for(exam)  # served cards only: retired cards are not in the pool
    rng = random.Random(hashlib.sha256(key.encode()).hexdigest())
    lanes, prompts = [], set()
    for subject in SUBJECTS[exam]:
        by_chapter = {}
        for ch in sorted(k for k, v in chs.items() if v["subject"] == subject):
            rows = sorted((cid, fp) for cid, fp, *_ in groups.get(ch, []) if cid not in used and cid not in diagrams)
            rng.shuffle(rows)
            if rows:
                by_chapter[ch] = rows
        chapters = sorted(by_chapter)
        rng.shuffle(chapters)
        picked: list = []
        while len(picked) < PER_SUBJECT and any(by_chapter.values()):  # one card from each of 15 chapters (more only if a subject runs short)
            for ch in chapters:
                while by_chapter[ch] and len(picked) < PER_SUBJECT:
                    cid, fp = by_chapter[ch].pop()
                    if fp not in prompts and cid not in {c for c, _ in picked}:
                        prompts.add(fp)
                        picked.append((cid, ch))
                        break
        lanes.append(picked)
    if any(len(lane) < PER_SUBJECT for lane in lanes):
        return []
    order = [lane[k] for k in range(PER_SUBJECT) for lane in lanes]  # Physics, Chemistry, Maths / Biology, ...
    doc = {"_id": key, "exam": exam, "day": day, "qa": qa, "card_ids": [c for c, _ in order], "links": {c: ch for c, ch in order}, "ts": time.time()}
    try:
        await db()["rf_daily"].insert_one(doc)
    except DuplicateKeyError:  # another request dealt this day at the same moment: everyone plays that one
        return (await db()["rf_daily"].find_one({"_id": key}))["card_ids"]
    return doc["card_ids"]


async def deck(exam: str, day: str) -> list:
    key = f"{exam}:{day}"
    if key in _decks:
        return _decks[key][0]
    async with _locks.setdefault(key, asyncio.Lock()):
        if key not in _decks:
            ids = await deal(exam, day)
            if not ids:
                return []
            row = await db()["rf_daily"].find_one({"_id": key})
            docs = {d["id"]: d for d in await db()["content_cards"].find({"id": {"$in": ids}}, {"_id": 0}).to_list(TOTAL)}
            chs = chapters_for(exam)
            cards = {cid: {**docs[cid], "subject": chs[row["links"][cid]]["subject"], "chapter": chs[row["links"][cid]]["name"], "chapter_id": row["links"][cid]} for cid in ids}
            if len(_decks) > 64:
                _decks.clear()
            _decks[key] = (ids, cards)
    return _decks[key][0]


async def dealt(exam: str, day: str) -> tuple:
    if not await deck(exam, day):
        raise HTTPException(503, NOT_READY)
    return _decks[f"{exam}:{day}"]


def public(card: dict, i: int) -> dict:
    """What the phone may see before answering: no id, no key, no explanation (and no formula that gives the answer away)."""
    return {"i": i, "subject": card["subject"], "chapter": card["chapter"], "topic": card.get("topic") or "", "prompt": card["prompt"],
            "options": list(card["options"])[:4], "formula": "" if gives_away(card) else (card.get("formula") or "")}


# ---------- the board ----------
_boards: dict = {}  # (exam, day, test) -> (read at, players, top rows with uid)


def default_name(exam: str) -> str:
    return f"{exam} Aspirant"


async def board(exam: str, day: str, test: bool) -> tuple:
    k = (exam, day, test)
    hit = _boards.get(k)
    if hit and time.monotonic() - hit[0] < BOARD_TTL:
        return hit[1], hit[2]
    q = {"exam": exam, "day": day, "test": test, "status": "done"}
    players = await db()["rf_daily_plays"].count_documents(q)
    plays = await db()["rf_daily_plays"].find(q, {"_id": 0, "uid": 1, "correct": 1, "ms": 1}).sort([("correct", -1), ("ms", 1), ("finished_ts", 1)]).limit(100).to_list(100)
    profs = {x["uid"]: x for x in await db()["rf_profiles"].find({"uid": {"$in": [x["uid"] for x in plays]}}, {"_id": 0, "uid": 1, "name": 1, "pid": 1, "avatar": 1, "equipped": 1, "xp": 1,
                                                                                                                 "cups_won": 1, "cups_real": 1}).to_list(100)}
    rows = [{"rank": n + 1, "uid": x["uid"], "name": profs.get(x["uid"], {}).get("name") or default_name(exam), "pid": profs.get(x["uid"], {}).get("pid") or make_pid(x["uid"]),
             **look_of(profs.get(x["uid"], {})), "level": level_of(profs.get(x["uid"], {}).get("xp", 0)), "crown": crown_of(profs.get(x["uid"], {})),
             "correct": x["correct"], "ms": x["ms"]} for n, x in enumerate(plays)]
    if len(_boards) > 200:
        _boards.clear()
    _boards[k] = (time.monotonic(), players, rows)
    return players, rows


async def rank_of(p: Optional[dict], rows: list) -> Optional[int]:
    """Exact place: more correct first, then less total time, then the earlier finish (REQ-425)."""
    if not p or p.get("status") != "done":
        return None
    on_board = next((row["rank"] for row in rows if row["uid"] == p["uid"]), None)
    if on_board:
        return on_board
    return 1 + await db()["rf_daily_plays"].count_documents({
        "exam": p["exam"], "day": p["day"], "test": p.get("test", False), "status": "done",
        "$or": [{"correct": {"$gt": p["correct"]}}, {"correct": p["correct"], "ms": {"$lt": p["ms"]}},
                {"correct": p["correct"], "ms": p["ms"], "finished_ts": {"$lt": p["finished_ts"]}}]})


def shown(rows: list, uid: str, limit: int) -> list:
    return [{k: v for k, v in row.items() if k != "uid"} | {"you": row["uid"] == uid} for row in rows[:limit]]


async def play_of(uid: str, exam: str, day: str) -> Optional[dict]:
    return await db()["rf_daily_plays"].find_one({"exam": exam, "day": day, "uid": uid}, {"_id": 0})


async def result(p: dict, uid: str) -> dict:
    players, rows = await board(p["exam"], p["day"], p.get("test", False))
    rank = await rank_of(p, rows)
    misses = sum(x["outcome"] != "correct" and not (x["outcome"] == "skipped" and not x["ms"]) for x in p.get("rows") or [])  # sealed cards are not misfires
    return {"misses": misses, "correct": p["correct"], "total": len(p.get("rows") or []) or TOTAL, "ms": p["ms"], "rank": rank, "players": max(players, rank or 1),
            "reward": p.get("reward"), "day": p["day"], "exam": p["exam"]}


def ref_of(p: dict) -> str:
    return f"daily:{p['exam']}:{p['day']}"


async def settle(p: dict, uid: str, now: float) -> dict:
    """The run is over: pay it once by the Phase 14 rules, put its misses in Revision cards, take a place on the board."""
    _boards.pop((p["exam"], p["day"], p.get("test", False)), None)
    ids, cards = await dealt(p["exam"], p["day"])
    outcomes = [x["outcome"] for x in p["rows"]]
    reward = None
    if any(o in ("correct", "incorrect") for o in outcomes):  # REQ-421: a run with at least one answer is paid
        reward = await award(db(), uid, ref_of(p), "solo", outcomes, now=now, exam=p["exam"])
        await db()["rf_daily_plays"].update_one({"exam": p["exam"], "day": p["day"], "uid": uid}, {"$set": {"reward": reward}})
        p["reward"] = reward
    rows = [{**x, "chapter": cards[x["card_id"]]["chapter"], "topic": cards[x["card_id"]].get("topic") or ""} for x in p["rows"]]
    n = lambda k: sum(x["outcome"] == k for x in rows)  # noqa: E731
    answered = n("correct") + n("incorrect")
    iso = datetime.fromtimestamp(now, IST).isoformat()
    try:  # Revision cards read finished rounds: the daily run is one of them (wrong and timed-out cards)
        await db()["rf_sessions"].insert_one({"id": f"{ref_of(p)}:{uid}", "user_id": uid, "request_id": ref_of(p), "exam": p["exam"], "mode": "daily", "picks": [],
                                              "label": "All India Rapid", "card_ids": ids, "links": {c: cards[c]["chapter_id"] for c in ids}, "status": "completed",
                                              "results": rows, "summary": {"total": len(rows), "correct": n("correct"), "incorrect": n("incorrect"), "skipped": n("skipped"),
                                                                           "timed_out": n("timed_out"), "answered": answered, "score": n("correct"),
                                                                           "accuracy": round(100 * n("correct") / answered, 1) if answered else None, "revise_topics": []},
                                              "created_at": iso, "completed_at": iso})
    except DuplicateKeyError:
        pass
    return await result(p, uid)


async def move(p: dict, uid: str, ids: list, choice: Optional[int], outcome: str, ms: int, now: float) -> Optional[dict]:
    """Record card i once (the filter on i makes a double tap or a retry harmless) and deal the next one."""
    last = p["i"] + 1 >= len(ids)
    row = {"card_id": ids[p["i"]], "outcome": outcome, "choice": choice, "ms": ms}
    update = {"$push": {"rows": row}, "$inc": {"correct": int(outcome == "correct"), "ms": ms, "i": 1},
              "$set": {"served_ts": None if last else now + REVEAL[outcome], **({"status": "done", "finished_ts": now} if last else {})}}
    after = await db()["rf_daily_plays"].find_one_and_update({"exam": p["exam"], "day": p["day"], "uid": uid, "i": p["i"], "status": "playing"}, update,
                                                             projection={"_id": 0}, return_document=AFTER)
    if after and after["status"] == "done":
        await settle(after, uid, now)
    return after


async def current(p: dict, uid: str) -> dict:
    """The card on screen now. A card left past 22.5 s (the app was closed) counts as timed out, then the next is dealt."""
    while p["status"] == "playing":
        now = await clock()
        ids, cards = await dealt(p["exam"], p["day"])
        if p.get("served_ts") is None:
            p = await db()["rf_daily_plays"].find_one_and_update({"exam": p["exam"], "day": p["day"], "uid": uid, "i": p["i"], "served_ts": None, "status": "playing"},
                                                                 {"$set": {"served_ts": now + START_IN}}, projection={"_id": 0}, return_document=AFTER) or await play_of(uid, p["exam"], p["day"])
            continue
        if now <= p["served_ts"] + CARD_SECONDS + GRACE:
            return {"status": "playing", "i": p["i"], "total": len(ids), "seconds": CARD_SECONDS, "correct": p["correct"], "card": public(cards[ids[p["i"]]], p["i"]),
                    "show_in_ms": max(0, round((p["served_ts"] - now) * 1000)), "left_ms": round(max(0, min(CARD_SECONDS, p["served_ts"] + CARD_SECONDS - now)) * 1000), "day": p["day"]}
        p = await move(p, uid, ids, None, "timed_out", CARD_SECONDS * 1000, now) or await play_of(uid, p["exam"], p["day"])
    return {"status": "done", "result": await result(p, uid)}


# ---------- routes ----------
@router.get("")
async def status(exam: Exam = "JEE", authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """The arena card and the pop-up: today's state, how many have played, the top three, and yesterday's champions."""
    uid = await player(authorization, x_guest_id)
    now = await clock()
    test, day = await is_test(uid), day_of(now)
    p = await play_of(uid, exam, day)
    players, rows = await board(exam, day, test)
    _, yrows = await board(exam, day_before(day), test)
    you = {"status": "new"}
    if p:
        you = {"status": p["status"], "i": p["i"], "correct": p["correct"], "ms": p["ms"], "rank": await rank_of(p, rows)}
    ready = bool(await deck(exam, day))
    return {"exam": exam, "day": day, "total": TOTAL, "seconds": CARD_SECONDS, "ends_in": max(0, round(day_ends(day) - now)), "ready": ready,
            "players": players, "top": shown(rows, uid, 3), "yesterday": shown(yrows, uid, 3), "you": you}


@router.post("/start")
async def start(data: Start, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """One try a day. Opening it again carries on from the card on screen (its clock kept running)."""
    uid = await player(authorization, x_guest_id)
    now = await clock()
    day = day_of(now)
    if not await deck(data.exam, day):
        raise HTTPException(503, NOT_READY)
    try:
        await db()["rf_daily_plays"].insert_one({"exam": data.exam, "day": day, "uid": uid, "test": await is_test(uid), "status": "playing", "i": 0, "served_ts": None,
                                                 "rows": [], "correct": 0, "ms": 0, "started_ts": now})
    except DuplicateKeyError:
        pass  # the one try of the day: carry on with it
    return await current(await play_of(uid, data.exam, day), uid)


@router.post("/answer")
async def answer(data: Answer, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    now = await clock()
    p = await play_of(uid, data.exam, day_of(now))
    if not p or (p["status"] == "done" and now - p["finished_ts"] > 600):  # a run that began before midnight can still finish
        p = await db()["rf_daily_plays"].find_one({"exam": data.exam, "day": day_of(now - 600), "uid": uid, "status": "playing"}, {"_id": 0}) or p
    if not p:
        raise HTTPException(404, "Start today's All India Rapid first.")
    if p["status"] == "done":
        return {"status": "done", "result": await result(p, uid)}
    if data.i != p["i"] or p.get("served_ts") is None:
        if data.i > p["i"]:
            raise HTTPException(409, "Answer the card on screen first.")
        return await current(p, uid)  # a retry of a card already counted: show where the run really is
    ids, cards = await dealt(p["exam"], p["day"])
    if now < p["served_ts"]:  # an answer before the card is even on screen does not count
        return await current(p, uid)
    card = cards[ids[p["i"]]]
    took = max(0.0, now - p["served_ts"])
    if took > CARD_SECONDS + GRACE or (data.choice is None and not data.skip):
        outcome, ms = "timed_out", CARD_SECONDS * 1000
    elif data.choice is None:
        outcome, ms = "skipped", max(1, min(CARD_SECONDS * 1000, round(took * 1000)))
    else:
        outcome, ms = ("correct" if data.choice == int(card["answer"]) else "incorrect"), min(CARD_SECONDS * 1000, round(took * 1000))
    after = await move(p, uid, ids, data.choice if outcome in ("correct", "incorrect") else None, outcome, ms, now)
    if not after:  # the same card arrived twice at once: the first one counted
        return await current(await play_of(uid, p["exam"], p["day"]), uid)
    out = {"outcome": outcome, "answer": int(card["answer"]), "explain": card.get("explain") or "", "formula": card.get("formula") or "", "ms": ms, "correct": after["correct"]}
    if after["status"] == "done":
        return {**out, "status": "done", "result": await result(after, uid)}
    return {**out, "status": "playing", "i": after["i"], "total": len(ids), "seconds": CARD_SECONDS, "card": public(cards[ids[after["i"]]], after["i"]),
            "show_in_ms": round(REVEAL[outcome] * 1000), "left_ms": CARD_SECONDS * 1000, "day": p["day"]}


@router.post("/finish")
async def finish(data: Start, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Leave early: the cards not answered count as skipped, and the score goes on the board."""
    uid = await player(authorization, x_guest_id)
    now = await clock()
    p = await db()["rf_daily_plays"].find_one({"exam": data.exam, "uid": uid, "day": {"$in": [day_of(now), day_of(now - 600)]}}, {"_id": 0}, sort=[("day", -1)])
    if not p:
        raise HTTPException(404, "Start today's All India Rapid first.")
    if p["status"] == "playing":
        ids, _ = await dealt(p["exam"], p["day"])
        seen = p.get("served_ts") is not None and now >= p["served_ts"]  # the card on screen was reached: it shows in Misfires, the rest stay sealed
        rows = [{"card_id": ids[k], "outcome": "skipped", "choice": None, "ms": max(1, min(CARD_SECONDS * 1000, round((now - p["served_ts"]) * 1000))) if k == p["i"] and seen else 0}
                for k in range(p["i"], len(ids))]
        after = await db()["rf_daily_plays"].find_one_and_update({"exam": p["exam"], "day": p["day"], "uid": uid, "status": "playing"},
                                                                 {"$push": {"rows": {"$each": rows}}, "$set": {"i": len(ids), "status": "done", "finished_ts": now, "served_ts": None}},
                                                                 projection={"_id": 0}, return_document=AFTER)
        if after:
            return {"status": "done", "result": await settle(after, uid, now)}
        p = await play_of(uid, p["exam"], p["day"])
    return {"status": "done", "result": await result(p, uid)}


@router.get("/board")
async def leaderboard(exam: Exam = "JEE", day: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
                      authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    day = day or day_of(await clock())
    players, rows = await board(exam, day, await is_test(uid))
    p = await play_of(uid, exam, day)
    you = {"status": p["status"], "correct": p["correct"], "ms": p["ms"], "rank": await rank_of(p, rows)} if p else {"status": "new"}
    return {"exam": exam, "day": day, "total": TOTAL, "players": players, "items": shown(rows, uid, 100), "you": you}


@router.get("/misses")
async def misses(exam: Exam = "JEE", day: Optional[str] = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
                 authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Misfires: the cards of the student's own finished run that were not answered right. Cards never reached stay sealed:
    all of India plays the same cards today, so their answers must not leave the server through a student who quits at card 1."""
    uid = await player(authorization, x_guest_id)
    p = await play_of(uid, exam, day or day_of(await clock()))
    if not p or p["status"] != "done":
        raise HTTPException(404, "Finish this All India Rapid round first.")
    _, cards = await dealt(exam, p["day"])
    items, sealed = [], 0
    for i, row in enumerate(p["rows"]):
        if row["outcome"] == "correct":
            continue
        card = cards.get(row["card_id"])
        if not card or (row["outcome"] == "skipped" and not row["ms"]):  # filled in by Finish: it was never on screen
            sealed += 1
            continue
        items.append({**public(card, i), "formula": card.get("formula") or "", "outcome": row["outcome"], "choice": row["choice"], "answer": int(card["answer"]),
                      "explain": card.get("explain") or ""})
    return {"day": p["day"], "total": len(p["rows"]), "correct": p["correct"], "items": items, "sealed": sealed}


async def ensure_indexes(d) -> None:
    await d["rf_daily"].create_index([("exam", 1), ("day", 1)])
    await d["rf_daily_plays"].create_index([("exam", 1), ("day", 1), ("uid", 1)], unique=True)
    await d["rf_daily_plays"].create_index([("exam", 1), ("day", 1), ("test", 1), ("status", 1), ("correct", -1), ("ms", 1), ("finished_ts", 1)])
    await d["rf_sessions"].create_index("id", unique=True, name="sid")
