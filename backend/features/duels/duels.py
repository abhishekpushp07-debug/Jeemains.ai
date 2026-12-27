"""Phase 15 live matches (the old app's duels.py): Quick Match, friend duels by code, practice rival fill-in, server-timed
start/end/answer time, masked cards, in-order answers, tie-break by total time, forfeit, pay once per player ("duel:<id>").
One server process: live pushes go straight to this process's sockets; a heartbeat moves practice rivals and closes
matches whose time is up (players who never return are still paid)."""
import asyncio
import json
import logging
import random
import string
import time
import uuid
from datetime import datetime, timezone
from typing import List, Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Response, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument

from core.db import get_db
from features.store.look import look_of
from features.accounts.merge import register
from features.duels.gangs import record_war
from features.duels.social import are_friends, blocked_between, make_pid, profile
from features.rapid.router import (CARD_SECONDS, COUNTS, MAX_PICKS, Pick, cards_of, chapters_for, choose, label_of, normalise, player, pool,
                                   seen_cards)
from features.rewards.service import award, crown_of, level_of

log = logging.getLogger("duels")
router = APIRouter(prefix="/rf/duels", tags=["duels"])

WAIT_QUICK, WAIT_CODE = 120, 1800
MAX_PLAYERS = 5
ANSWER_CAP_S = CARD_SECONDS + 1  # 21 s (REQ-296)
CODE_CHARS = string.ascii_uppercase.replace("O", "").replace("I", "") + "23456789"
PACKED_AT = 40  # creates in flight at once before "The arena is packed!"

_FIRST = ("Aarav Vivaan Aditya Arjun Sai Reyansh Krishna Ishaan Shaurya Atharv Kabir Rudra Ayaan Dhruv Kian Advik Arnav Vihaan Yash Rohan "
          "Ananya Diya Aadhya Saanvi Myra Ira Anika Navya Pari Riya Kiara Sara Aanya Meera Tara Nisha Kavya Siya Avni Ishita "
          "Rahul Karan Nikhil Varun Aman Harsh Dev Parth Om Laksh Neha Pooja Sneha Shreya Tanvi Isha Mahi Zoya Aisha Fatima "
          "Imran Zaid Arham Rehan Faiz Simran Harleen Jaspreet Gurleen Manav Tejas Pranav Shiv Aryan Ritvik Lavanya Pallavi Trisha Ritika Bhavya "
          "Ganesh Murali Karthik Vignesh Lakshmi Divya Keerthi Abhinav Siddharth Anirudh").split()
_LAST = "S. K. M. R. P. A. V. D. G. N.".split()
RIVAL_NAMES = [f"{f} {l}" for f in _FIRST for l in _LAST]  # Wit Cards practice rivals (REQ-292)

sockets: dict = {}  # did -> {ws: {"uid", "sig", "deck"}}
HOOKS: list = []  # called (as tasks) when a match finishes: Knockout Cups move on at once
_tasks: list = []
_inflight = [0]


def entry_seconds(players: int) -> float:
    """A short entry show: 0.5 s build-up, 0.7 s per player, 1.0 s VS, 0.5 s FIGHT (2 players = 3.4 s)."""
    return round(0.5 + 0.7 * max(2, min(MAX_PLAYERS, players)) + 1.0 + 0.5, 2)


def start_fields(players: int, cards: int) -> dict:
    show = entry_seconds(players)
    start = time.time() + show + 0.6
    return {"status": "ready", "start_at": start, "entry_seconds": show, "ends_at": start + cards * (CARD_SECONDS + 2) + 30}


def scope_key(picks: list) -> str:
    return json.dumps(sorted([p["subject"], p.get("chapter") or ""] for p in picks))


_BAD_DUELS: set = set()


def _bad(did, e: Exception) -> bool:
    """P118: True (once) when a duel row is malformed: a data error (missing key, wrong type), never a passing Mongo or
    network problem. Malformed rows are skipped by this process from then on; anything else is retried next tick."""
    from pymongo.errors import PyMongoError
    if isinstance(e, PyMongoError) or not isinstance(e, (KeyError, TypeError, ValueError, AttributeError, IndexError)):
        return False
    if did in _BAD_DUELS:
        return False
    _BAD_DUELS.add(did)
    return True


async def seat(uid: str) -> dict:
    p = await profile(uid)
    now = time.time()
    return {"uid": uid, "pid": make_pid(uid), "name": p["name"], "level": level_of(p.get("xp", 0)), "crown": crown_of(p), **look_of(p), "answers": [], "score": 0, "ms": 0,
            "done": False, "seen_ts": now, "last_ts": None, "forfeit": False}


def make_bot(cards: int) -> dict:
    return {"uid": "bot-" + uuid.uuid4().hex[:10], "bot": True, "name": random.choice(RIVAL_NAMES), "avatar": random.randrange(8),
            "level": random.randint(3, 14), "answers": [], "score": 0, "ms": cards * CARD_SECONDS * 1000, "done": False,
            "pace": round(random.uniform(4.0, 6.5), 2), "acc": round(random.uniform(0.55, 0.8), 2), "gap": 1 + random.randrange(3),
            "streak": 0, "seen_ts": time.time(), "last_ts": None, "forfeit": False}


async def deal(uid: str, exam: str, picks: list, count: int) -> list:
    """The match deck; when the scope is too small for 50 or 100, the largest count that fits."""
    groups, chs = await pool(exam), chapters_for(exam)
    avoid = await seen_cards(uid, exam)
    for n in [count] + sorted((c for c in COUNTS if c < count), reverse=True):
        picked = choose(groups, picks, chs, n, avoid)
        if len(picked) >= n:
            return picked[:n]
    raise HTTPException(400, "This selection has too few cards for a match. Add another chapter.")


# ---------- results ----------
def team_scores(d: dict) -> dict:
    """Gang War: each side's best N scores count, N = the size of the smaller side, so 3 v 5 stays fair (REQ-367)."""
    sides = {t: sorted((p for p in d["players"] if p.get("team") == t), key=lambda p: (bool(p.get("forfeit")), -p["score"], p["ms"])) for t in ("a", "b")}
    n = min(len(sides["a"]), len(sides["b"]))
    return {t: {"score": sum(p["score"] for p in ps[:n]), "ms": sum(p["ms"] for p in ps[:n]), "counted": n, "players": len(ps)} for t, ps in sides.items()}


def ranking(d: dict) -> list:
    return sorted(d["players"], key=lambda p: (bool(p.get("forfeit")), -p["score"], p["ms"]))


def winner(d: dict):
    ps = d["players"]
    if len(ps) < 2:
        return None
    if d.get("team_mode"):  # the higher team score wins (then the faster); a side where everybody left cannot win
        ts = team_scores(d)
        gone = {t: all(p.get("forfeit") for p in ps if p.get("team") == t) for t in ("a", "b")}
        if gone["a"] != gone["b"]:
            return "team:b" if gone["a"] else "team:a"
        a, b = (ts["a"]["score"], -ts["a"]["ms"]), (ts["b"]["score"], -ts["b"]["ms"])
        return "tie" if a == b else "team:a" if a > b else "team:b"
    if len(ps) > 2:
        first, second = ranking(d)[:2]
        if first.get("forfeit"):
            return "tie"
        return "tie" if not second.get("forfeit") and (first["score"], first["ms"]) == (second["score"], second["ms"]) else first["uid"]
    a, b = ps
    if a.get("bot") or b.get("bot"):
        human, bot = (b, a) if a.get("bot") else (a, b)
        if human.get("forfeit"):
            return bot["uid"]
        if human["score"] != bot["score"]:
            return human["uid"] if human["score"] > bot["score"] else bot["uid"]
        return "tie"
    if a.get("forfeit") != b.get("forfeit"):
        return b["uid"] if a.get("forfeit") else a["uid"]
    if a["score"] != b["score"]:
        return a["uid"] if a["score"] > b["score"] else b["uid"]
    if a["ms"] != b["ms"]:  # REQ-300: equal score, the faster player takes it
        return a["uid"] if a["ms"] < b["ms"] else b["uid"]
    return "tie"


def tie_break(d: dict) -> bool:
    if d.get("team_mode"):
        ts = team_scores(d)
        return ts["a"]["score"] == ts["b"]["score"] and ts["a"]["ms"] != ts["b"]["ms"]
    if len(d["players"]) < 2 or any(p.get("bot") for p in d["players"]):
        return False
    a, b = ranking(d)[:2]
    return not (a.get("forfeit") or b.get("forfeit")) and a["score"] == b["score"] and a["ms"] != b["ms"]


async def simulate_bot(d: dict) -> dict:
    """The practice rival plays on its own clock; never lowers its score; held 1-3 behind a real player with 5+."""
    bot = next((p for p in d["players"] if p.get("bot")), None)
    if not bot or d["status"] != "ready":
        return d
    me = next(p for p in d["players"] if not p.get("bot"))
    if me.get("forfeit"):  # the player left: the rival stops where it was and the match can close
        if not bot["done"]:
            await get_db()["rf_duels"].update_one({"id": d["id"], "players.uid": bot["uid"]}, {"$set": {"players.$.done": True}})
            bot["done"] = True
        return d
    total = len(d["card_ids"])
    n = total if me["done"] else max(0, min(total, int((time.time() - d["start_at"]) / bot["pace"])))
    rng = random.Random(d["id"])
    runs = [rng.random() < bot["acc"] for _ in range(total)]
    hits = runs[:n]
    natural = max(bot["score"], sum(hits))
    if me["score"] >= 5 and natural >= me["score"]:
        score = bot["score"] if bot["score"] >= me["score"] else max(bot["score"], me["score"] - bot["gap"])
    else:
        score = natural
    if n != len(bot["answers"]) or score != bot["score"]:
        answers = [{"i": i, "outcome": "bot"} for i in range(n)]
        streak = next((k for k, h in enumerate(reversed(hits)) if not h), n) if score == sum(hits) else 0
        await get_db()["rf_duels"].update_one({"id": d["id"], "players.uid": bot["uid"]},
                                              {"$set": {"players.$.answers": answers, "players.$.score": score, "players.$.done": n >= total, "players.$.streak": streak}})
        bot.update(answers=answers, score=score, done=n >= total, streak=streak)
    return d


async def settle(d: dict) -> dict:
    db = get_db()
    d = await simulate_bot(d)
    now = time.time()
    if d["status"] == "waiting" and now - d["created_ts"] > (WAIT_QUICK if d["mode"] == "random" else WAIT_CODE):
        d = await db["rf_duels"].find_one_and_update({"id": d["id"], "status": "waiting"}, {"$set": {"status": "expired"}}, projection={"_id": 0},
                                                     return_document=ReturnDocument.AFTER) or d
    if d["status"] == "ready" and (now > d["ends_at"] or all(p["done"] for p in d["players"])):
        extra = {"team_scores": team_scores(d)} if d.get("team_mode") else {}
        flipped = await db["rf_duels"].find_one_and_update({"id": d["id"], "status": "ready"},
                                                           {"$set": {"status": "finished", "winner": winner(d), "tie_break": tie_break(d), "finished_ts": now, **extra}},
                                                           projection={"_id": 0}, return_document=ReturnDocument.AFTER)
        if flipped and flipped.get("team_mode"):  # only the request that closed the war counts it
            await record_war(flipped)
        if flipped and flipped.get("cup_id"):
            for hook in HOOKS:
                asyncio.create_task(hook(flipped))
        d = flipped or await db["rf_duels"].find_one({"id": d["id"]}, {"_id": 0})
    if d["status"] == "finished" and not d.get("paid"):
        await asyncio.gather(*(reward_for(d, p["uid"]) for p in d["players"] if not p.get("bot")))
        await db["rf_duels"].update_one({"id": d["id"]}, {"$set": {"paid": True}})
        d["paid"] = True
    return d


async def reward_for(d: dict, uid: str) -> dict:
    """Phase 14 award, once per player per match (ref duel:<id>). Leaving forfeits diamonds; a win needs 5+ correct."""
    me = next(p for p in d["players"] if p["uid"] == uid)
    outcomes = [a["outcome"] for a in me["answers"]] + ["skipped"] * max(0, len(d["card_ids"]) - len(me["answers"]))
    return await award(get_db(), uid, "duel:" + d["id"], "duel", outcomes, won=won_by(d, uid), diamonds_ok=not me.get("forfeit"), exam=d.get("exam"))


def won_by(d: dict, uid: str) -> bool:
    if d.get("team_mode"):
        me = next((p for p in d["players"] if p["uid"] == uid), {})
        return d.get("winner") == "team:" + str(me.get("team")) and not me.get("forfeit")
    return d.get("winner") == uid


async def reward_of(d: dict, uid: str):
    got = await get_db()["rf_awards"].find_one({"uid": uid, "ref": "duel:" + d["id"]}, {"_id": 0, "reward": 1})
    return (got or {}).get("reward")


def trailing(answers: list) -> int:
    n = 0
    for a in reversed(answers):
        if a.get("outcome") != "correct":
            break
        n += 1
    return n


async def render(d: dict, uid: str, reward=None, with_cards: bool = True) -> dict:
    reveal = d["status"] == "finished"
    cards = []
    if with_cards and d["status"] in ("ready", "finished"):
        for k, c in enumerate(await cards_of(d["card_ids"], d.get("links") or {}, d["exam"])):
            if not reveal:  # REQ-299: no key, explanation, formula or bank id until the match is over
                c = {key: v for key, v in c.items() if key not in ("answer", "explain", "formula", "formula_after", "id")} | {"id": f"{d['id'][:8]}-{k}"}
            cards.append(c)
    place = {p["uid"]: k + 1 for k, p in enumerate(ranking(d))}
    mine = next((p.get("team") for p in d["players"] if p["uid"] == uid), None)
    team = {"team_mode": True, "my_team": mine, "teams": {t: {**d["teams"][t], **(d.get("team_scores") or team_scores(d))[t]} for t in ("a", "b")},
            "winner_team": d["winner"][5:] if str(d.get("winner") or "").startswith("team:") else None} if d.get("team_mode") else {"team_mode": False}
    return {**team, "id": d["id"], "exam": d["exam"], "code": d.get("code"), "mode": d["mode"], "status": d["status"], "label": d.get("label"), "picks": d.get("picks"),
            "start_at": d.get("start_at"), "ends_at": d.get("ends_at"), "server_now": time.time(), "seconds_per_card": CARD_SECONDS,
            "entry_seconds": d.get("entry_seconds") or entry_seconds(len(d["players"])), "challenge_id": d.get("challenge_id"), "cup_id": d.get("cup_id"),
            "reward": reward, "winner": d.get("winner") if d.get("winner") in (None, "tie") else ("you" if d.get("winner") == uid else make_pid(d["winner"]) if not str(d.get("winner")).startswith("bot-") else "bot"),
            "you_won": won_by(d, uid), "tie_break": d.get("tie_break"), "total": len(d["card_ids"]), "vs_bot": bool(d.get("vs_bot")),
            "finished_at": datetime.fromtimestamp(d["finished_ts"], timezone.utc).isoformat() if d.get("finished_ts") else None,
            **({"cards": cards} if with_cards else {}),
            "players": [{"you": p["uid"] == uid, "bot": bool(p.get("bot")), "pid": None if p.get("bot") else p["pid"], "name": p["name"], "level": p.get("level", 1), "crown": p.get("crown"), "frame": p.get("frame"), "entry": p.get("entry"),
                         "avatar": p.get("avatar"), "answered": len(p["answers"]), "score": p["score"], "rank": place[p["uid"]], "team": p.get("team"), "done": p["done"],
                         "forfeit": bool(p.get("forfeit")), "streak": p.get("streak", 0) if p.get("bot") else trailing(p["answers"]),
                         **({"ms": p["ms"]} if reveal and not p.get("bot") else {}),
                         **({"answers": [{"i": a["i"], "outcome": a["outcome"], "choice": a.get("choice")} for a in p["answers"]]} if (reveal or p["uid"] == uid) and not p.get("bot") else {})}
                        for p in d["players"]]}


def sig_of(d: dict, reward) -> tuple:
    return (d["status"], d.get("start_at"), d.get("winner"), bool(reward),
            tuple((p["uid"], len(p["answers"]), p["score"], p["done"], bool(p.get("forfeit"))) for p in d["players"]))


async def push(d: dict) -> None:
    """Send each open socket of this match its view, only when something it shows changed (no cards after the first)."""
    for ws, meta in list(sockets.get(d["id"], {}).items()):
        try:
            reward = await reward_of(d, meta["uid"]) if d["status"] == "finished" else None
            sig = sig_of(d, reward)
            if sig == meta["sig"]:
                continue
            deck = "reveal" if d["status"] == "finished" else "hidden" if d["status"] == "ready" else None
            v = await render(d, meta["uid"], reward, with_cards=not (deck and meta["deck"] == deck))
            await asyncio.wait_for(ws.send_text(json.dumps(v)), timeout=5)
            meta["sig"], meta["deck"] = sig, deck
        except Exception:  # noqa: BLE001  (a dead phone loses its socket; it reconnects or polls)
            sockets.get(d["id"], {}).pop(ws, None)


async def changed(d: dict) -> None:
    if sockets.get(d["id"]):
        await push(d)


async def presence(d: dict, uid: str) -> None:
    """Waiting rooms only: Quick Match pairs with a host seen in the last 6 s (REQ-290)."""
    now = time.time()
    for p in d["players"]:
        if p["uid"] == uid and now - p.get("seen_ts", 0) > 1.5:
            p["seen_ts"] = now
            await get_db()["rf_duels"].update_one({"id": d["id"], "players.uid": uid}, {"$set": {"players.$.seen_ts": now}})


async def view(d: dict, uid: str) -> dict:
    if d["status"] == "waiting":
        await presence(d, uid)
    d = await settle(d)
    if uid not in [p["uid"] for p in d["players"]]:
        raise HTTPException(404, "Duel not found.")
    return await render(d, uid, await reward_of(d, uid) if d["status"] == "finished" else None)


async def owned(did: str, uid: str) -> dict:
    d = await get_db()["rf_duels"].find_one({"id": did, "players.uid": uid}, {"_id": 0})
    if not d:
        raise HTTPException(404, "Duel not found.")
    return d


async def seat_duel(exam: str, picks: list, uids: list, challenge_id: str, cards: int = 30, teams: Optional[dict] = None, team_of: Optional[dict] = None) -> str:
    """A match room started: 2 to 5 players seated at once (REQ-332)."""
    db = get_db()
    existing = await db["rf_duels"].find_one({"challenge_id": challenge_id}, {"id": 1})
    if existing:
        return existing["id"]
    picked = await deal(uids[0], exam, picks, cards)
    players = [await seat(u) for u in uids[:10 if teams else MAX_PLAYERS]]
    if teams:  # a Gang War: the host's gang is side a
        for k, pl in enumerate(players):
            pl["team"] = "a" if k == 0 else (team_of or {}).get(pl["uid"], "a")
    d = {"id": str(uuid.uuid4()), "code": None, "exam": exam, "mode": "friend", "picks": picks, "scope_key": scope_key(picks), "label": label_of(picks, exam),
         "card_ids": [i for i, _ in picked], "links": {i: ch for i, ch in picked}, "cards_n": len(picked), "players": players, "created_ts": time.time(),
         "request_ids": ["challenge:" + challenge_id], "challenge_id": challenge_id, **start_fields(len(players), len(picked)),
         **({"team_mode": True, "teams": teams} if teams else {})}
    await db["rf_duels"].insert_one(dict(d))
    return d["id"]


# ---------- background: rivals move, time runs out, everyone is paid ----------
async def heartbeat() -> None:
    db = get_db()
    tick = 0
    while True:
        await asyncio.sleep(0.5)
        tick += 1
        try:
            for did in [k for k, v in sockets.items() if v]:
                try:  # P118: one malformed duel must not stall every other live duel's tick
                    d = await db["rf_duels"].find_one({"id": did}, {"_id": 0})
                    if d:
                        if d["status"] == "waiting":  # a host waiting on a live socket stays visible to Quick Match
                            for meta in list(sockets.get(did, {}).values()):
                                await presence(d, meta["uid"])
                        await changed(await settle(d))
                except Exception as e:  # noqa: BLE001
                    if _bad(did, e) or did not in _BAD_DUELS:  # malformed: once; a passing Mongo problem: every time
                        log.warning("duel heartbeat %s: %r", did, e)
            if tick % 10 == 0:  # every 5 s: matches whose time is up (players gone) are closed and paid
                due = {"$or": [{"status": "ready", "ends_at": {"$lt": time.time()}}, {"status": "finished", "paid": {"$ne": True}},
                               {"status": "waiting", "created_ts": {"$lt": time.time() - WAIT_QUICK}, "mode": "random"}]}
                if _BAD_DUELS:  # malformed rows are left out of the query itself, so they can never fill the 200
                    due = {"$and": [due, {"id": {"$nin": list(_BAD_DUELS)}}]}
                async for d in db["rf_duels"].find(due, {"_id": 0}).limit(200):
                    try:
                        await settle(d)
                    except Exception as e:  # noqa: BLE001
                        if _bad(d.get("id"), e):
                            log.warning("duel settle %s: %r (malformed: skipped from now on in this process)", d.get("id"), e)
                        else:
                            log.warning("duel settle %s: %r (will retry)", d.get("id"), e)
        except Exception as e:  # noqa: BLE001
            log.warning("duel heartbeat: %s", e)


def ensure_live() -> None:
    if not _tasks or _tasks[0].done():
        _tasks[:] = [asyncio.create_task(heartbeat())]


# ---------- routes ----------
class DuelIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Literal["JEE", "NEET"]
    picks: List[Pick] = Field(min_length=1, max_length=MAX_PICKS)
    mode: Literal["random", "invite"]
    count: Literal[30, 50, 100] = 30
    request_id: str = Field(min_length=8, max_length=64)


class JoinIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=4, max_length=8)
    exam: Literal["JEE", "NEET"]


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    index: int = Field(ge=0, lt=100)
    choice: Optional[int] = Field(default=None, ge=0, le=3)
    outcome: Literal["answer", "skipped", "timed_out"]


@router.post("")
async def create(body: DuelIn, response: Response, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    # Phase 37a: a guest makes invite codes too
    ensure_live()
    db = get_db()
    mine = await db["rf_duels"].find_one({"request_ids": body.request_id, "players.uid": uid}, {"_id": 0})
    if mine:
        return await view(mine, uid)
    if _inflight[0] >= PACKED_AT:  # REQ-293
        response.headers["Retry-After"] = "3"
        raise HTTPException(503, "The arena is packed!", headers={"Retry-After": "3"})
    _inflight[0] += 1
    try:
        picks = normalise(body.picks, body.exam)
        if not picks:
            raise HTTPException(404, "Pick a chapter first.")
        key = scope_key(picks)
        if body.mode == "random":
            now = time.time()
            me = await seat(uid)
            match = await db["rf_duels"].find_one_and_update(
                {"exam": body.exam, "status": "waiting", "mode": "random", "scope_key": key, "cards_n": body.count, "created_ts": {"$gt": now - WAIT_QUICK},
                 "players.0.seen_ts": {"$gt": now - 6}, "players.uid": {"$ne": uid}, "players": {"$size": 1}},
                {"$push": {"players": me}, "$set": start_fields(2, body.count), "$addToSet": {"request_ids": body.request_id}},
                sort=[("created_ts", 1)], projection={"_id": 0}, return_document=ReturnDocument.AFTER)
            if match:
                await changed(match)
                return await view(match, uid)
        picked = await deal(uid, body.exam, picks, body.count)
        d = {"id": str(uuid.uuid4()), "code": "".join(random.choices(CODE_CHARS, k=6)) if body.mode == "invite" else None, "exam": body.exam, "mode": body.mode,
             "picks": picks, "scope_key": key, "label": label_of(picks, body.exam), "status": "waiting", "card_ids": [i for i, _ in picked],
             "links": {i: ch for i, ch in picked}, "cards_n": len(picked), "players": [await seat(uid)], "created_ts": time.time(), "request_ids": [body.request_id]}
        await db["rf_duels"].insert_one(dict(d))
        return await view(d, uid)
    finally:
        _inflight[0] -= 1


@router.post("/join")
async def join(body: JoinIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    # Phase 37a: a guest joins by code too
    ensure_live()
    db = get_db()
    code = body.code.strip().upper()
    existing = await db["rf_duels"].find_one({"code": code, "players.uid": uid}, {"_id": 0})
    if existing:
        if existing["exam"] != body.exam:
            raise HTTPException(409, f"This is a {existing['exam']} duel. Switch your arena exam to join.")
        return await view(existing, uid)
    inv = await db["rf_duels"].find_one({"code": code}, {"_id": 0, "exam": 1, "status": 1, "created_ts": 1, "players.uid": 1, "cards_n": 1})
    if not inv or inv["status"] != "waiting" or inv["created_ts"] <= time.time() - WAIT_CODE:
        raise HTTPException(404, "This code is invalid, already used, or expired.")
    host = inv["players"][0]["uid"]
    if inv["exam"] != body.exam:
        raise HTTPException(409, f"This is a {inv['exam']} duel. Switch your arena exam to join.")
    if not await are_friends(uid, host) or await blocked_between(uid, host):  # REQ-323: codes never make strangers rivals
        raise HTTPException(403, "Duel codes are only for friends. Add this player with their Friend Code first.")
    d = await db["rf_duels"].find_one_and_update({"code": code, "status": "waiting", "created_ts": {"$gt": time.time() - WAIT_CODE}, "players": {"$size": 1}},
                                                 {"$push": {"players": await seat(uid)}, "$set": start_fields(2, inv.get("cards_n") or 30)},
                                                 projection={"_id": 0}, return_document=ReturnDocument.AFTER)
    if not d:
        raise HTTPException(404, "This code is invalid, already used, or expired.")
    await changed(d)
    return await view(d, uid)


@router.get("")
async def mine(exam: Literal["JEE", "NEET"], authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Finished matches for Battles (REQ-304)."""
    uid = await player(authorization, x_guest_id)
    docs = await get_db()["rf_duels"].find({"players.uid": uid, "status": "finished", "exam": exam}, {"_id": 0, "card_ids": 0, "links": 0}).sort("finished_ts", -1).limit(50).to_list(50)
    items = []
    for d in docs:
        me = next(p for p in d["players"] if p["uid"] == uid)
        others = [p for p in ranking(d) if p["uid"] != uid]
        items.append({"id": d["id"], "label": d.get("label"), "mode": d["mode"], "vs_bot": bool(d.get("vs_bot")), "finished_at": datetime.fromtimestamp(d["finished_ts"], timezone.utc).isoformat(),
                      "verdict": "win" if d.get("winner") == uid else "tie" if d.get("winner") == "tie" else "loss", "score": me["score"], "total": d["cards_n"],
                      "place": next(k + 1 for k, p in enumerate(ranking(d)) if p["uid"] == uid), "players": len(d["players"]),
                      "vs": others[0]["name"] if len(others) == 1 else None, "their_score": others[0]["score"] if len(others) == 1 else None})
    return {"items": items}


MAX_WATCHERS = 100
watching: dict = {}  # did -> {uid: last look}


async def circle_of(uid: str) -> list:
    """Friends and gang mates, without anyone blocked either way (REQ-347)."""
    db = get_db()
    blocks, friends, gangs = await asyncio.gather(db["rf_blocks"].find({"$or": [{"uid": uid}, {"bid": uid}]}, {"_id": 0}).to_list(500),
                                                  db["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).to_list(500),
                                                  db["rf_gangs"].find({"members.uid": uid, "closed": {"$ne": True}}, {"_id": 0, "members.uid": 1}).to_list(10))
    hidden = {uid} | {b["bid"] for b in blocks} | {b["uid"] for b in blocks}
    return list(({f["fid"] for f in friends} | {m["uid"] for g in gangs for m in g["members"][:200]}) - hidden)


async def can_watch(d: dict, uid: str) -> bool:
    """A player, a friend of a human player, or a gang mate of a player (or of a warring gang) may watch; never if blocked."""
    uids = [p["uid"] for p in d["players"] if not p.get("bot")]
    if uid in uids:
        return True
    db = get_db()
    blocked = await db["rf_blocks"].find_one({"$or": [{"uid": uid, "bid": {"$in": uids}}, {"uid": {"$in": uids}, "bid": uid}]}, {"_id": 1})
    if blocked:
        return False
    if await db["rf_friends"].find_one({"uid": uid, "fid": {"$in": uids}}, {"_id": 1}):
        return True
    if d.get("cup_id") and await db["rf_cups"].find_one({"id": d["cup_id"], "$or": [{"spectators": uid}, {"players.uid": uid}]}, {"_id": 1}):
        return True  # a cup's watch code opens all of its matches (REQ-386)
    gangs = [t["id"] for t in (d.get("teams") or {}).values()]
    return bool(await db["rf_gangs"].find_one({"closed": {"$ne": True}, "members.uid": uid, "$or": [{"id": {"$in": gangs}}, {"members.uid": {"$in": uids}}]}, {"_id": 1}))


def watchers_of(did: str) -> int:
    now = time.time()
    return sum(1 for t in watching.get(did, {}).values() if now - t < 6)


@router.get("/live")
async def live_now(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """REQ-340: matches the circle is playing right now, to watch (the arena asks every 8 s). Never your own."""
    uid = await player(authorization, x_guest_id)
    uids, now = await circle_of(uid), time.time()
    if not uids:
        return {"items": []}
    docs = await get_db()["rf_duels"].find({"status": "ready", "ends_at": {"$gt": now}, "players.uid": {"$in": uids, "$ne": uid}},
                                           {"_id": 0, "id": 1, "label": 1, "start_at": 1, "cards_n": 1, "teams": 1, "team_mode": 1, "players.name": 1, "players.avatar": 1,
                                            "players.score": 1, "players.answers.i": 1, "players.team": 1, "players.ms": 1, "players.forfeit": 1, "players.last_ts": 1, "players.bot": 1}
                                           ).sort("start_at", -1).limit(20).to_list(20)
    # a match where nobody human has answered for 90 s is not "live" any more (players who just closed the app)
    docs = [d for d in docs if now - max([d["start_at"]] + [p.get("last_ts") or 0 for p in d["players"] if not p.get("bot")]) < 90][:8]
    out = []
    for d in docs:
        ts = team_scores(d) if d.get("team_mode") else None
        out.append({"id": d["id"], "label": d.get("label"), "started": d["start_at"] <= now, "total": d["cards_n"], "players_n": len(d["players"]),
                    "teams": [d["teams"][t]["name"] for t in ("a", "b")] if d.get("team_mode") else None,
                    "team_scores": [ts["a"]["score"], ts["b"]["score"]] if ts else None,
                    "players": [{"name": p["name"], "avatar": p.get("avatar"), "frame": p.get("frame"), "score": p["score"], "answered": len(p.get("answers") or [])} for p in d["players"][:5]]})
    return {"items": out}


@router.get("/{did}/watch")
async def watch(did: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Spectator mode (REQ-342–345): scores, progress, streaks and right/wrong dots. Never a card, option or answer."""
    uid = await player(authorization, x_guest_id)
    d = await get_db()["rf_duels"].find_one({"id": did}, {"_id": 0})
    if not d or d["status"] not in ("ready", "finished") or not await can_watch(d, uid):
        raise HTTPException(404, "This match is not open to watch.")
    if d["status"] == "ready" and uid not in [p["uid"] for p in d["players"]]:  # players are never counted as watchers
        seen, now = watching.setdefault(did, {}), time.time()
        if now - seen.get(uid, 0) >= 6 and watchers_of(did) >= MAX_WATCHERS:
            raise HTTPException(409, f"{MAX_WATCHERS} people are already watching this match. Try again in a moment.")
        seen[uid] = now
        if len(watching) > 2000:
            watching.clear()
    d = await settle(d)
    ts = (d.get("team_scores") or team_scores(d)) if d.get("team_mode") else None
    place = {p["uid"]: k + 1 for k, p in enumerate(ranking(d))}
    return {"spectator": True, "id": d["id"], "label": d.get("label"), "status": d["status"], "watchers": watchers_of(did), "start_at": d.get("start_at"), "ends_at": d.get("ends_at"),
            "server_now": time.time(), "total": len(d["card_ids"]), "tie": d.get("winner") == "tie", "team_mode": bool(d.get("team_mode")),
            "winner_team": d["winner"][5:] if str(d.get("winner") or "").startswith("team:") else None,
            "teams": {t: {**d["teams"][t], **ts[t]} for t in ("a", "b")} if ts else None,
            "players": [{"name": p["name"], "avatar": p.get("avatar"), "frame": p.get("frame"), "entry": p.get("entry"), "pid": None if p.get("bot") else p.get("pid"), "bot": bool(p.get("bot")), "level": p.get("level", 1), "crown": p.get("crown"), "score": p["score"], "answered": len(p["answers"]),
                         "rank": place[p["uid"]], "team": p.get("team"), "done": p["done"], "forfeit": bool(p.get("forfeit")),
                         "streak": p.get("streak", 0) if p.get("bot") else trailing(p["answers"]), "won": d["status"] == "finished" and won_by(d, p["uid"]),
                         "trail": [a["outcome"] == "correct" for a in p["answers"][-8:]] if not p.get("bot") else []} for p in d["players"]]}


@router.get("/{did}")
async def get(did: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    ensure_live()
    return await view(await owned(did, uid), uid)


@router.post("/{did}/bot")
async def vs_bot(did: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Nobody joined in 5-7 s (Quick Match) or "Start now" (code duel): a practice rival takes the seat (REQ-292, REQ-320)."""
    uid = await player(authorization, x_guest_id)
    own = await owned(did, uid)
    n = len(own["card_ids"])
    d = await get_db()["rf_duels"].find_one_and_update({"id": did, "status": "waiting", "players.0.uid": uid, "players": {"$size": 1}},
                                                       {"$push": {"players": make_bot(n)}, "$set": {**start_fields(2, n), "vs_bot": True, "code_used": True}},
                                                       projection={"_id": 0}, return_document=ReturnDocument.AFTER)
    if not d:
        d = await owned(did, uid)
        if d["status"] == "waiting":
            raise HTTPException(409, "This duel already has an opponent.")
    await changed(d)
    return await view(d, uid)


@router.post("/{did}/cancel")
async def cancel(did: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    await owned(did, uid)
    await get_db()["rf_duels"].update_one({"id": did, "status": "waiting", "players.0.uid": uid}, {"$set": {"status": "cancelled"}})
    return {"ok": True}


@router.post("/{did}/forfeit")
async def forfeit(did: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """REQ-301: leaving is a loss with no diamonds; the others see "{name} left."."""
    uid = await player(authorization, x_guest_id)
    await owned(did, uid)
    db = get_db()
    # a player who already answered every card just steps away: their finished result stands
    d = await db["rf_duels"].find_one_and_update({"id": did, "status": "ready", "players": {"$elemMatch": {"uid": uid, "done": False}}},
                                                 {"$set": {"players.$.done": True, "players.$.forfeit": True}},
                                                 projection={"_id": 0}, return_document=ReturnDocument.AFTER) or await owned(did, uid)
    await changed(await settle(d))
    return {"ok": True}


def reply(index: int, outcome: str, card: dict, score: int) -> dict:
    return {"index": index, "outcome": outcome, "answer": card["answer"], "explain": card.get("explain", ""), "formula": card.get("formula", ""), "score": score}


@router.post("/{did}/answer")
async def answer(did: str, body: AnswerIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    db = get_db()
    d = await owned(did, uid)
    me = next(p for p in d["players"] if p["uid"] == uid)
    if body.index >= len(d["card_ids"]):
        raise HTTPException(400, "Unknown card.")
    card = (await cards_of([d["card_ids"][body.index]], d.get("links") or {}, d["exam"]) or [None])[0]
    if not card:
        raise HTTPException(400, "Unknown card.")
    if body.index < len(me["answers"]):  # a resend: never re-scored
        return reply(body.index, me["answers"][body.index]["outcome"], card, me["score"])
    now = time.time()
    if d["status"] == "ready" and now > d["ends_at"]:
        d = await settle(d)
    if d["status"] != "ready" or now < d["start_at"] - 0.5 or me.get("forfeit"):
        raise HTTPException(409, "This duel is not accepting answers.")
    if body.index != len(me["answers"]):
        raise HTTPException(409, "Answer cards in order.")
    since = me.get("last_ts") or d["start_at"]  # REQ-296: the server measures the time, capped at 21 s
    server_ms = int(max(0.0, min(now - since, ANSWER_CAP_S)) * 1000)
    outcome = body.outcome if body.outcome != "answer" else ("correct" if body.choice == card["answer"] else "incorrect")
    inc = 1 if outcome == "correct" else 0
    got = await db["rf_duels"].find_one_and_update(
        {"id": did, "status": "ready", "ends_at": {"$gte": now}, "players": {"$elemMatch": {"uid": uid, "answers": {"$size": body.index}, "forfeit": {"$ne": True}}}},
        {"$push": {"players.$.answers": {"i": body.index, "choice": body.choice if body.outcome == "answer" else None, "outcome": outcome, "ms": server_ms}},
         "$inc": {"players.$.score": inc, "players.$.ms": server_ms}, "$set": {"players.$.done": body.index + 1 >= len(d["card_ids"]), "players.$.last_ts": now}},
        projection={"_id": 0}, return_document=ReturnDocument.AFTER)
    if not got:
        cur = await owned(did, uid)
        mine_now = next(p for p in cur["players"] if p["uid"] == uid)
        if body.index < len(mine_now["answers"]):
            return reply(body.index, mine_now["answers"][body.index]["outcome"], card, mine_now["score"])
        raise HTTPException(409, "This duel is not accepting answers.")
    await changed(await settle(got))
    return reply(body.index, outcome, card, me["score"] + inc)


@router.websocket("/{did}/ws")
async def live(ws: WebSocket, did: str):
    """Live pushes (REQ-295). The first frame carries the sign-in token or guest id, never the URL; "p" pings keep it open."""
    await ws.accept()
    try:
        hello = json.loads(await asyncio.wait_for(ws.receive_text(), timeout=8))
        uid = await player(("Bearer " + hello["token"]) if hello.get("token") else None, hello.get("guest"))
        d = await get_db()["rf_duels"].find_one({"id": did, "players.uid": uid}, {"_id": 0})
    except Exception:  # noqa: BLE001
        d = None
    if not d:
        try:
            await ws.close(code=4404)
        except RuntimeError:
            pass
        return
    ensure_live()
    sockets.setdefault(did, {})[ws] = {"uid": uid, "sig": None, "deck": None}
    await push(await settle(d))
    try:
        while True:
            await asyncio.wait_for(ws.receive_text(), timeout=60)
            if d["status"] == "waiting":
                cur = await get_db()["rf_duels"].find_one({"id": did}, {"_id": 0})
                if cur and cur["status"] == "waiting":
                    await presence(cur, uid)
    except (asyncio.TimeoutError, WebSocketDisconnect, RuntimeError):
        pass
    finally:
        conns = sockets.get(did, {})
        conns.pop(ws, None)
        if not conns:
            sockets.pop(did, None)


async def merge_duels(db, account: dict, guest_id: str, payload: dict) -> dict:
    """A guest's Quick Matches move to the new account (their rewards move with the Phase 14 merger)."""
    g, a = f"g:{guest_id}", f"a:{account['_id']}"
    res = await db["rf_duels"].update_many({"players.uid": g}, {"$set": {"players.$[p].uid": a, "players.$[p].pid": make_pid(a)}}, array_filters=[{"p.uid": g}])
    return {"duels": res.modified_count}


register("duels", merge_duels)


async def ensure_indexes(db) -> None:
    await db["rf_duels"].create_index("id", unique=True)
    await db["rf_duels"].create_index([("status", 1), ("mode", 1), ("exam", 1), ("scope_key", 1), ("cards_n", 1), ("created_ts", 1)])
    await db["rf_duels"].create_index("code", sparse=True)
    await db["rf_duels"].create_index([("players.uid", 1), ("status", 1), ("finished_ts", -1)])
    await db["rf_duels"].create_index("challenge_id", sparse=True)
