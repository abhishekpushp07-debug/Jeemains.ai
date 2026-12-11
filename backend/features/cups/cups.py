"""Phase 18 Knockout Cups and Cup Night (the old app's cups.py rules and copy, on Wit Cards' own matches).

Open Cup: 4, 8 or 16 seats, anyone; practice rivals take the seats nobody filled after a 40 s lobby. Friends Cup: the host's
friends or one of their gangs, 300 s lobby; the host may start early and empty seats become byes. Every match is 15 cards,
every round starts for everyone at the same moment, the next round 10 s after the last match of the previous one is decided.
A draw goes to the player who did not leave, then a real player over a practice rival, then the faster total time. The cup
pays once per player (ref "cup:{id}"); a sweep pays whatever a stopped server left unpaid. Every cup has a 6-letter watch
code for up to 100 people. Cup Night: every day at 8 pm IST, doors from 7 pm; a background tick draws it with no app open.
"""
import asyncio
import logging
import random
import secrets
import time
import uuid
from typing import List, Literal, Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.cups.squads import squad_of
from features.duels import duels
from features.duels.social import account_uid, by_pid, profile
from features.rapid.router import MAX_PICKS, Pick, label_of, normalise, player
from features.store.look import look_of
from features.rewards.service import crown_of, level_of

log = logging.getLogger("cups")
router = APIRouter(prefix="/rf/cups", tags=["cups"])
AFTER = ReturnDocument.AFTER

CUP_CARDS = 15
LOBBY_SECONDS = {"open": 40, "private": 300}
BREAK_SECONDS = 10  # between two rounds, so winners can catch their breath
ACTIVE = ["open", "live"]
ROUND_NAMES = {1: "Final", 2: "Semi-finals", 4: "Quarter-finals", 8: "Round of 16"}
SHOWN = ("pid", "name", "avatar", "frame", "entry", "level", "crown")
MAX_SPECTATORS = 100
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
NIGHT_LEAD = 30  # seconds between the 8 pm draw and round 1, so everybody can get to their match
CUP_GEMS = {4: ({"red": 3}, {"red": 1}), 8: ({"red": 3, "blue": 2}, {"red": 2}), 16: ({"blue": 3, "emerald": 1}, {"blue": 1, "red": 2})}


def cup_gems(c: dict, humans: int, place: int) -> dict:
    if humans <= 1:  # practice rivals only: one red diamond for the champion
        return {"red": 1} if place == 1 else {}
    size = max([s for s in CUP_GEMS if s <= len(c["players"])] or [4])
    g = dict(CUP_GEMS[size][place - 1])
    if c.get("night"):  # REQ-397: Cup Night's bonus
        bonus = {"gold": 1, "emerald": 1} if place == 1 else {"blue": 1}
        g = {k: g.get(k, 0) + bonus.get(k, 0) for k in {*g, *bonus}}
    return g


def db():
    return get_db()


async def pay_once(uid: str, ref: str, update: dict) -> Optional[dict]:
    """Applies `update` once per ref: the ref is recorded in the same atomic write, so a retry never pays twice."""
    try:
        return await db()["rf_profiles"].find_one_and_update({"uid": uid, "paid_refs": {"$ne": ref}}, {**update, "$push": {"paid_refs": {"$each": [ref], "$slice": -40}}},
                                                             upsert=True, return_document=AFTER)
    except DuplicateKeyError:
        return None


# ---------- seats ----------
async def seat(uid: str) -> dict:
    p = await profile(uid)
    return {"uid": uid, "pid": p["pid"], "name": p["name"], **look_of(await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0, "avatar": 1, "equipped": 1}) or {}), "level": level_of(p.get("xp", 0)), "crown": crown_of(p), "ts": time.time()}


def rival_seat() -> dict:
    return {"uid": "bot-" + uuid.uuid4().hex[:10], "bot": True, "pid": None, "name": random.choice(duels.RIVAL_NAMES), "avatar": random.randrange(8),
            "level": random.randint(3, 14), "crown": None, "acc": round(random.uniform(0.5, 0.75), 2), "pace": round(random.uniform(4.0, 6.5), 2)}


async def fresh(cid: str):
    return await db()["rf_cups"].find_one({"id": cid}, {"_id": 0})


async def seat_match(c: dict, rnd: int, m: int, a: str, b: str, seats: dict) -> str:
    """One cup match: 15 cards, the real players and any practice rival, starting with everybody else in the round."""
    key = f"cup:{c['id']}:{rnd}:{m}"
    got = await db()["rf_duels"].find_one({"challenge_id": key}, {"id": 1})
    if got:
        return got["id"]
    humans = [u for u in (a, b) if not seats[u].get("bot")]
    picked = await duels.deal(humans[0], c["exam"], c["picks"], CUP_CARDS)
    players = [await duels.seat(u) for u in humans]
    for u in (a, b):
        s = seats[u]
        if s.get("bot"):
            bot = duels.make_bot(CUP_CARDS)
            bot.update(uid=u, name=s["name"], avatar=s.get("avatar"), level=s.get("level", 5), acc=s["acc"], pace=s["pace"])
            players.append(bot)
    delay = BREAK_SECONDS if rnd else NIGHT_LEAD if c.get("night") else 2
    times = duels.start_fields(len(players), len(picked))
    times["start_at"] += delay
    times["ends_at"] += delay
    d = {"id": str(uuid.uuid4()), "code": None, "exam": c["exam"], "mode": "cup", "picks": c["picks"], "scope_key": c["scope_key"], "label": c["label"],
         "card_ids": [i for i, _ in picked], "links": {i: ch for i, ch in picked}, "cards_n": len(picked), "players": players, "created_ts": time.time(),
         "request_ids": [key], "challenge_id": key, "cup_id": c["id"], "cup_round": rnd, "vs_bot": any(p.get("bot") for p in players), **times}
    await db()["rf_duels"].insert_one(dict(d))
    return d["id"]


async def fill(c: dict, rnd: int, pairs: list):
    """Seat every match of a round. Safe to run twice: matches are found again by their cup, round and number."""
    seats = {p["uid"]: p for p in c["players"]}

    async def one(m, a, b):
        row = {"a": a, "b": b, "winner": None, "duel_id": None, "score": None}
        humans = [u for u in (a, b) if u and not seats[u].get("bot")]
        if not a or not b:  # a bye
            row["winner"] = a or b
        elif not humans:  # two practice rivals: decided at once
            rng = random.Random(f"{c['id']}:{rnd}:{m}")
            score = [rng.randint(6, 13), rng.randint(6, 13)]
            row.update(winner=a if score[0] >= score[1] else b, score=score)
        else:
            row["duel_id"] = await seat_match(c, rnd, m, a, b, seats)
        return row

    matches = await asyncio.gather(*(one(m, a, b) for m, (a, b) in enumerate(pairs)))
    return await db()["rf_cups"].find_one_and_update({"id": c["id"]}, {"$set": {f"rounds.{rnd}": list(matches)}}, projection={"_id": 0}, return_document=AFTER)


async def build(c: dict, rnd: int, pairs: list, was: dict):
    got = await db()["rf_cups"].find_one_and_update({"id": c["id"], **was}, {"$set": {"round": rnd, "pairs": pairs, "built_ts": time.time()}}, projection={"_id": 0}, return_document=AFTER)
    return await fill(got, rnd, pairs) if got else await fresh(c["id"])


async def begin(c: dict):
    """The lobby closes: practice rivals fill an Open Cup, the draw is made and round 1 starts."""
    rivals = [rival_seat() for _ in range(c["size"] - len(c["players"]))] if c["kind"] == "open" else []
    taken = {p["name"] for p in c["players"]}
    free = [n for n in duels.RIVAL_NAMES if n not in taken]
    random.shuffle(free)
    for r, name in zip(rivals, free):  # never two practice rivals with the same name in one cup
        r["name"] = name
    players = list(c["players"]) + rivals
    random.Random(c["id"]).shuffle(players)
    n = 2
    while n < len(players):
        n *= 2
    slots = [p["uid"] for p in players] + [None] * (n - len(players))
    pairs, now = [[slots[i], slots[n - 1 - i]] for i in range(n // 2)], time.time()
    got = await db()["rf_cups"].find_one_and_update({"id": c["id"], "status": "open", "players": {"$size": len(c["players"])}},
                                                    {"$set": {"players": players, "size": n, "started_ts": now, "status": "live", "round": 0, "pairs": pairs, "built_ts": now}},
                                                    projection={"_id": 0}, return_document=AFTER)
    return await fill(got, 0, pairs) if got else await fresh(c["id"])  # no update: somebody joined or left this very moment


def decide(d: dict, row: dict) -> tuple:
    """Who goes through (REQ-381): the match winner; a draw goes to the one who did not leave, then a real player over a
    practice rival, then the faster total time."""
    ps = {p["uid"]: p for p in d["players"]}
    a, b = ps[row["a"]], ps[row["b"]]
    win = d.get("winner") if d.get("winner") in ps else min((a, b), key=lambda p: (bool(p.get("forfeit")), bool(p.get("bot")), p["ms"]))["uid"]
    return win, [a["score"], b["score"]]


async def finish(c: dict, champion: str):
    seats = {p["uid"]: p for p in c["players"]}
    humans = [p for p in c["players"] if not p.get("bot")]
    final = c["rounds"][-1][0]
    runner = final["b"] if final["a"] == champion else final["a"]
    prizes = {}
    if not seats[champion].get("bot"):
        prizes[champion] = 30 + 40 * (len(humans) - 1)
    if runner and not seats[runner].get("bot") and len(humans) > 2:
        prizes[runner] = 15 * (len(humans) - 1)
    gems = {u: g for u, g in ((champion, cup_gems(c, len(humans), 1)), (runner, cup_gems(c, len(humans), 2))) if u and g and not seats[u].get("bot")}
    got = await db()["rf_cups"].find_one_and_update({"id": c["id"], "status": "live"}, {"$set": {"status": "finished", "champion": champion, "prizes": prizes, "gems": gems,
                                                                                                "finished_ts": time.time(), "payout": "pending"}},
                                                    projection={"_id": 0}, return_document=AFTER)
    return await pay_cup(got) if got else await fresh(c["id"])


async def pay_cup(c: dict) -> dict:
    """Coins, diamonds and the crown for the champion and runner-up, each exactly once (pay_once): a cup whose server
    stopped half-way is simply paid again by the sweep and whoever was paid already is skipped."""
    humans = [p for p in c["players"] if not p.get("bot")]
    champion, prizes, gems = c["champion"], c.get("prizes") or {}, c.get("gems") or {}
    for uid in dict.fromkeys([*prizes, *gems]):
        won = uid == champion and uid in prizes
        inc = {"coins": prizes.get(uid, 0), **{f"diamonds.{colour}": n for colour, n in gems.get(uid, {}).items()},
               **({"cups_won": 1, **({"cups_real": 1} if len(humans) > 1 else {})} if won else {})}
        p = await pay_once(uid, "cup:" + c["id"], {"$inc": inc, **({"$addToSet": {"badges": "cup_champion"}} if won else {})})
        if won and not c.get("title_no"):  # this was the champion's title number N, for the crown celebration
            p = p or await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0, "cups_won": 1, "cups_real": 1})
            if p:
                c["title_no"] = p.get("cups_won", 1)
                await db()["rf_cups"].update_one({"id": c["id"], "players.uid": uid}, {"$set": {"title_no": c["title_no"], "players.$.crown": crown_of(p)}})  # the new crown, in this cup too
    await db()["rf_cups"].update_one({"id": c["id"]}, {"$unset": {"payout": ""}})
    c.pop("payout", None)
    return c


async def resume_payouts() -> None:
    """Cups that finished more than 30 s ago and are still marked unpaid: their server stopped while paying."""
    async for c in db()["rf_cups"].find({"payout": "pending", "finished_ts": {"$lt": time.time() - 30}}, {"_id": 0}).limit(200):
        await pay_cup(c)


async def settle(c: dict):
    """Move the cup on when its moment has come: start it, record finished matches, seat the next round, crown the champion."""
    now = time.time()
    if c["status"] == "open":
        full, late = len(c["players"]) >= c["size"], now > c["expires_ts"]
        if full or c.get("go") or (late and (c["kind"] == "open" or len(c["players"]) >= 2)):
            return await begin(c)
        if late:
            return await db()["rf_cups"].find_one_and_update({"id": c["id"], "status": "open"}, {"$set": {"status": "expired"}}, projection={"_id": 0}, return_document=AFTER) or c
        return c
    if c["status"] != "live":
        return c
    rnd = c["round"]
    if len(c.get("rounds") or []) <= rnd:  # still being seated (or a server stopped half-way: seat it again)
        return await fill(c, rnd, c["pairs"]) if now - c["built_ts"] > 8 else c
    changed = False
    for m, row in enumerate(c["rounds"][rnd]):
        if row["winner"] or not row["duel_id"]:
            continue
        d = await db()["rf_duels"].find_one({"id": row["duel_id"]}, {"_id": 0})
        d = await duels.settle(d) if d else None
        if d and d["status"] == "finished":
            win, score = decide(d, row)
            await db()["rf_cups"].update_one({"id": c["id"], f"rounds.{rnd}.{m}.winner": None}, {"$set": {f"rounds.{rnd}.{m}.winner": win, f"rounds.{rnd}.{m}.score": score}})
            changed = True
    if changed:
        c = await fresh(c["id"])
    winners = [row["winner"] for row in c["rounds"][rnd]]
    if c["status"] != "live" or c["round"] != rnd or not all(winners):
        return c
    if len(winners) == 1:
        return await finish(c, winners[0])
    return await build(c, rnd + 1, [winners[i:i + 2] for i in range(0, len(winners), 2)], {"status": "live", "round": rnd})


async def on_match_end(d: dict) -> None:
    c = await fresh(d["cup_id"])
    if c:
        try:
            await settle(c)
        except Exception as e:  # noqa: BLE001 - the cup tick tries again within a second
            log.warning("cup after match: %s", e)


duels.HOOKS.append(on_match_end)


async def view(c: dict, uid: str) -> dict:
    c = await settle(c)
    now, rounds, rnd = time.time(), c.get("rounds") or [], c.get("round", -1)
    idx = {p["uid"]: i for i, p in enumerate(c["players"])}
    current = rounds[rnd] if c["status"] == "live" and 0 <= rnd < len(rounds) else []
    ids = [m["duel_id"] for m in current if m["duel_id"] and not m["winner"]]
    live = {d["id"]: d for d in await db()["rf_duels"].find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "start_at": 1, "players.uid": 1, "players.score": 1}).to_list(8)} if ids else {}
    out = {u for rd in rounds for m in rd if m["winner"] for u in (m["a"], m["b"]) if u and u != m["winner"]}

    def match(m):
        d = live.get(m["duel_id"])
        score = {p["uid"]: p["score"] for p in d["players"]} if d else {}
        return {"a": idx.get(m["a"]), "b": idx.get(m["b"]), "winner": idx.get(m["winner"]), "score": m["score"] or ([score.get(m["a"], 0), score.get(m["b"], 0)] if d else None),
                "duel_id": m["duel_id"], "live": bool(d) and d["start_at"] <= now, "starts_in": max(0, round(d["start_at"] - now)) if d else 0, "mine": uid in (m["a"], m["b"])}

    mine = next((m for m in current if uid in (m["a"], m["b"]) and m["duel_id"] and not m["winner"]), None)
    host = c["host_uid"] == uid
    title_no, my_crown = 0, None
    if c["status"] == "finished" and c.get("champion") == uid:  # every cup you win: the crown celebration, with your title count
        title_no = c.get("title_no") or await db()["rf_cups"].count_documents({"champion": uid, "status": "finished", "finished_ts": {"$lte": c.get("finished_ts", now)}})
        my_crown = crown_of(await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0, "cups_won": 1, "cups_real": 1}) or {})
    invited = []
    if host and c["kind"] == "private" and c["status"] == "open" and c.get("invites"):  # the host sees who was invited and who is in
        profs = await db()["rf_profiles"].find({"uid": {"$in": c["invites"][:40]}}, {"_id": 0}).to_list(40)
        invited = sorted([{"pid": p.get("pid"), "name": p.get("name") or "Player", "level": level_of(p.get("xp", 0)), "crown": crown_of(p), "joined": p["uid"] in idx} for p in profs],
                         key=lambda p: not p["joined"])
    return {"id": c["id"], "kind": c["kind"], "status": c["status"], "label": c["label"], "exam": c["exam"], "picks": c["picks"], "size": c["size"], "cards": CUP_CARDS,
            "code": c.get("code"), "spectators": len(c.get("spectators") or []), "max_spectators": MAX_SPECTATORS,
            "spectating": uid not in idx and uid in (c.get("spectators") or []), "round": rnd, "is_host": host, "joined": uid in idx, "invited": uid in c.get("invites", []),
            "expires_in": max(0, round(c["expires_ts"] - now)), "can_start": host and c["status"] == "open" and c["kind"] == "private" and len(c["players"]) >= 2,
            "players": [{**{k: p.get(k) for k in SHOWN}, "bot": bool(p.get("bot")), "you": p["uid"] == uid, "out": p["uid"] in out} for p in c["players"]],
            "rounds": [{"name": ROUND_NAMES.get(len(rd), f"Round {k + 1}"), "matches": [match(m) for m in rd]} for k, rd in enumerate(rounds)],
            "my_duel": mine["duel_id"] if mine else None, "champion": idx.get(c.get("champion")), "prize": (c.get("prizes") or {}).get(uid, 0),
            "gems_won": (c.get("gems") or {}).get(uid, {}), "invited_players": invited, "first_title": title_no == 1, "title_no": title_no, "my_crown": my_crown,
            "real_players": sum(not p.get("bot") for p in c["players"]), "night": c.get("night"), "night_no": c.get("night_no"), "server_now": now}


async def open_for(cid: str, uid: str) -> dict:
    """A cup this player may look at: they play in it, were invited, follow it with its code, or are friends with someone playing."""
    c = await fresh(cid)
    uids = [p["uid"] for p in (c or {}).get("players", []) if not p.get("bot")]
    if not c or not (uid in uids or uid in c.get("invites", []) or uid in (c.get("spectators") or [])
                     or await db()["rf_friends"].find_one({"uid": uid, "fid": {"$in": uids}}, {"_id": 1})):
        raise HTTPException(404, "Cup not found.")
    return c


async def insert(c: dict) -> dict:
    """Store a new cup with a watch code nobody else has."""
    for _ in range(5):
        c["code"] = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        try:
            await db()["rf_cups"].insert_one(c)
            c.pop("_id", None)
            return c
        except DuplicateKeyError:
            c.pop("_id", None)
    raise HTTPException(503, "Could not open the cup. Please try again.")


async def night_guard_lazy(uid: str) -> None:
    from features.cups.night import night_guard  # Cup Night lives in night.py, which builds on this module
    await night_guard(uid)


def scope_fields(picks: list, exam: str, label: Optional[str] = None) -> dict:
    return {"exam": exam, "picks": picks, "scope_key": duels.scope_key(picks), "label": label or label_of(picks, exam)}


# ---------- routes: cups ----------
class CupCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["open", "private"]
    size: Literal[4, 8, 16] = 4
    exam: Literal["JEE", "NEET"] = "JEE"
    picks: List[Pick] = Field(min_length=1, max_length=MAX_PICKS)
    pids: List[str] = Field(default_factory=list, max_length=15)
    gang_id: Optional[str] = Field(default=None, max_length=16)


class CupWatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(max_length=12)


class ExamIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Literal["JEE", "NEET"] = "JEE"


@router.get("")
async def mine(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Your last 10 cups, newest first, and friends cups you are invited to."""
    uid = await player(authorization, x_guest_id)
    proj = {"_id": 0, "id": 1, "label": 1, "size": 1, "status": 1, "kind": 1, "champion": 1, "night": 1, "players.uid": 1, "players.name": 1, "prizes": 1, "gems": 1,
            "created_ts": 1, "host_uid": 1, "expires_ts": 1}
    docs = await db()["rf_cups"].find({"players.uid": uid, "status": {"$in": ["open", "live", "finished"]}}, proj).sort("created_ts", -1).limit(10).to_list(10)
    asked = await db()["rf_cups"].find({"invites": uid, "status": "open", "players.uid": {"$ne": uid}, "expires_ts": {"$gt": time.time()}}, proj).sort("created_ts", -1).limit(5).to_list(5)
    name = lambda c, u: next((p["name"] for p in c["players"] if p["uid"] == u), None)  # noqa: E731
    return {"items": [{"id": c["id"], "label": c["label"], "size": c["size"], "status": c["status"], "kind": c["kind"], "players": len(c["players"]), "won": c.get("champion") == uid,
                       "champion": name(c, c.get("champion")), "prize": (c.get("prizes") or {}).get(uid, 0), "gems_won": (c.get("gems") or {}).get(uid, {}), "night": bool(c.get("night"))}
                      for c in docs],
            "invites": [{"id": c["id"], "label": c["label"], "size": c["size"], "players": len(c["players"]), "host": name(c, c["host_uid"]),
                         "expires_in": max(0, round(c["expires_ts"] - time.time()))} for c in asked]}


@router.post("/watch")
async def watch(data: CupWatch, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Follow a cup with its watch code: its bracket and every live match. Up to 100 people per cup (REQ-386)."""
    uid = await player(authorization, x_guest_id)
    code = "".join(ch for ch in data.code.upper() if ch.isalnum())
    if len(code) != 6:
        raise HTTPException(400, "Enter the cup’s 6-letter watch code.")
    c = await db()["rf_cups"].find_one({"code": code, "status": {"$in": ["open", "live", "finished"]}}, {"_id": 0})
    if not c:
        raise HTTPException(404, "No cup has this code. Check it and try again.")
    if uid in [p["uid"] for p in c["players"]] or uid in c.get("invites", []) or uid in (c.get("spectators") or []):
        return await view(c, uid)
    got = await db()["rf_cups"].find_one_and_update({"id": c["id"], "spectators": {"$ne": uid}, f"spectators.{MAX_SPECTATORS - 1}": {"$exists": False}},
                                                    {"$push": {"spectators": uid}}, projection={"_id": 0}, return_document=AFTER)
    if not got:
        got = await fresh(c["id"])
        if uid not in (got.get("spectators") or []):
            raise HTTPException(409, f"{MAX_SPECTATORS} people are already watching this cup.")
    return await view(got, uid)


async def check_scope(uid: str, exam: str, picks: list) -> None:
    try:
        await duels.deal(uid, exam, picks, CUP_CARDS)
    except HTTPException:
        raise HTTPException(400, f"Pick more chapters: a cup match needs {CUP_CARDS} cards.")


@router.post("")
async def create(data: CupCreate, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await (player if data.kind == "open" else account_uid)(authorization, x_guest_id)
    now = time.time()
    active = await db()["rf_cups"].find_one({"players.uid": uid, "status": {"$in": ACTIVE}}, {"_id": 0})
    active = await settle(active) if active else None
    if active and active["status"] in ACTIVE:
        raise HTTPException(409, "Finish the cup you are in first.")
    await night_guard_lazy(uid)
    picks = normalise(data.picks, data.exam)
    if not picks:
        raise HTTPException(400, "Pick your subjects first: tap the ribbon above.")
    await check_scope(uid, data.exam, picks)
    scope, me = scope_fields(picks, data.exam), await seat(uid)
    invites, gang_id = [], None
    if data.kind == "open":  # REQ-370: the oldest open cup of this size and scope with a seat, else a new one
        c = await db()["rf_cups"].find_one_and_update({"kind": "open", "night": None, "status": "open", "size": data.size, "exam": data.exam, "scope_key": scope["scope_key"],
                                                       "expires_ts": {"$gt": now + 3}, "players.uid": {"$ne": uid}, f"players.{data.size - 1}": {"$exists": False}},
                                                      {"$push": {"players": me}}, sort=[("created_ts", 1)], projection={"_id": 0}, return_document=AFTER)
        if c:
            return await view(c, uid)
    else:
        hidden = {b["bid"] for b in await db()["rf_blocks"].find({"uid": uid}, {"_id": 0, "bid": 1}).to_list(500)} | \
                 {b["uid"] for b in await db()["rf_blocks"].find({"bid": uid}, {"_id": 0, "uid": 1}).to_list(500)}
        targets = []
        for pid in data.pids:
            try:
                targets.append((await by_pid(pid))["uid"])
            except HTTPException:
                raise HTTPException(403, "Add this player with their Friend Code first.")
        friends = {f["fid"] for f in await db()["rf_friends"].find({"uid": uid, "fid": {"$in": targets}}, {"_id": 0, "fid": 1}).to_list(len(targets) or 1)}
        if uid in targets or hidden & set(targets) or set(targets) - friends:
            raise HTTPException(403, "Add this player with their Friend Code first.")
        if data.gang_id:
            gang = await db()["rf_gangs"].find_one({"id": data.gang_id, "members.uid": uid, "closed": {"$ne": True}}, {"_id": 0})
            if not gang:
                raise HTTPException(404, "Gang not found.")
            gang_id = gang["id"]
            targets += [m["uid"] for m in sorted(gang["members"], key=lambda m: -m["ts"]) if m["uid"] != uid and m["uid"] not in hidden][:40]
        invites = list(dict.fromkeys(targets))
        if not invites:
            raise HTTPException(400, "Pick friends or a gang for your cup.")
    c = {"id": str(uuid.uuid4()), "kind": data.kind, "size": data.size, "host_uid": uid, **scope, "status": "open", "created_ts": now, "night": None,
         "expires_ts": now + LOBBY_SECONDS[data.kind], "gang_id": gang_id, "invites": invites, "players": [me], "spectators": [], "rounds": [], "round": -1}
    return await view(await insert(c), uid)


@router.get("/cabinet")
async def cabinet(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """REQ-403: the Trophy Cabinet: crown, cup stats, latest titles and the Cheer Squad level."""
    uid = await player(authorization, x_guest_id)
    p = await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0}) or {}
    played = await db()["rf_cups"].count_documents({"players.uid": uid, "status": "finished"})
    won = p.get("cups_won", 0)
    titles = await db()["rf_cups"].find({"champion": uid, "status": "finished"}, {"_id": 0, "id": 1, "label": 1, "size": 1, "night": 1, "night_no": 1, "finished_ts": 1,
                                                                                  "title_no": 1, "players.bot": 1}).sort("finished_ts", -1).limit(5).to_list(5)
    return {"crown": crown_of(p), "cups_won": won, "cups_real": min(p.get("cups_real", 0), won), "cups_played": played, "win_rate": round(100 * won / played) if played else 0,
            "squad": squad_of(p), "titles": [{"id": c["id"], "label": c["label"], "size": c["size"], "night": bool(c.get("night")), "title_no": c.get("title_no") or 0,
                                               "real_players": sum(not x.get("bot") for x in c["players"]), "finished_ts": c.get("finished_ts")} for c in titles]}


# ---------- routes: one cup ----------
@router.get("/{cid}")
async def get(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    return await view(await open_for(cid, uid), uid)


@router.post("/{cid}/join")
async def join(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    c = await fresh(cid)
    if not c or (c["kind"] == "private" and uid not in c["invites"] and uid != c["host_uid"]):
        raise HTTPException(404, "This cup is for invited friends.")
    if await db()["rf_cups"].find_one({"players.uid": uid, "status": {"$in": ACTIVE}, "id": {"$ne": cid}}, {"_id": 1}):
        raise HTTPException(409, "Finish the cup you are in first.")
    await night_guard_lazy(uid)
    got = await db()["rf_cups"].find_one_and_update({"id": cid, "status": "open", "expires_ts": {"$gt": time.time()}, "players.uid": {"$ne": uid}, f"players.{c['size'] - 1}": {"$exists": False}},
                                                    {"$push": {"players": await seat(uid)}}, projection={"_id": 0}, return_document=AFTER)
    if not got:
        got = await fresh(cid)
        if not any(p["uid"] == uid for p in got["players"]):
            raise HTTPException(409, "This cup is full or has already started.")
    return await view(got, uid)


@router.post("/{cid}/leave")
async def leave(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    c = await db()["rf_cups"].find_one({"id": cid, "players.uid": uid}, {"_id": 0})
    if not c:
        raise HTTPException(404, "Cup not found.")
    if c["status"] != "open":
        raise HTTPException(409, "The cup has started. Leaving a match now counts as a loss.")
    rest = [p for p in c["players"] if p["uid"] != uid]
    if c["host_uid"] == uid and (c["kind"] == "private" or not rest):
        await db()["rf_cups"].update_one({"id": cid, "status": "open"}, {"$set": {"status": "cancelled"}})
    else:
        await db()["rf_cups"].update_one({"id": cid, "status": "open"}, {"$pull": {"players": {"uid": uid}}, **({"$set": {"host_uid": rest[0]["uid"]}} if c["host_uid"] == uid else {})})
    return {"ok": True}


@router.post("/{cid}/start")
async def start(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    c = await db()["rf_cups"].find_one({"id": cid, "host_uid": uid}, {"_id": 0})
    if not c or c["kind"] != "private":  # an Open Cup starts when its seats fill or its timer ends
        raise HTTPException(403, "Only the player who opened the cup can start it.")
    if c["status"] == "open" and len(c["players"]) < 2:
        raise HTTPException(409, "Wait for at least one friend to join.")
    await db()["rf_cups"].update_one({"id": cid, "status": "open"}, {"$set": {"go": True}})
    return await view(await fresh(cid), uid)


# ---------- background ----------
_task: list = []


async def loop() -> None:
    """Every second: lobbies that ended start, live rounds move on; every 3 s Cup Night's tick; every minute the payout sweep."""
    tick = 0
    while True:
        await asyncio.sleep(1)
        tick += 1
        try:
            now = time.time()
            async for c in db()["rf_cups"].find({"$or": [{"status": "live"}, {"status": "open", "expires_ts": {"$lt": now}}]}, {"_id": 0}).limit(300):
                await settle(c)
            if tick % 3 == 0:
                from features.cups.night import night_tick
                await night_tick()
            if tick % 60 == 0:
                await resume_payouts()
        except Exception:  # noqa: BLE001 - a bad tick must never stop the next one
            log.exception("cup tick failed")


def start_loop() -> None:
    if not _task or _task[0].done():
        _task[:] = [asyncio.create_task(loop())]


async def ensure_indexes(d) -> None:
    await d["rf_cups"].create_index("id", unique=True)
    await d["rf_cups"].create_index("code", unique=True, partialFilterExpression={"code": {"$type": "string"}})
    await d["rf_cups"].create_index([("players.uid", 1), ("status", 1)])
    await d["rf_cups"].create_index([("status", 1), ("expires_ts", 1)])
    await d["rf_cups"].create_index([("night", 1), ("night_no", 1)])
    await d["rf_cups"].create_index([("invites", 1), ("status", 1)])
    await d["rf_night_seats"].create_index([("night", 1), ("group", 1)])
    await d["rf_notices"].create_index([("uid", 1), ("kind", 1), ("done", 1)])
    await d["rf_duels"].create_index("challenge_id", sparse=True)
