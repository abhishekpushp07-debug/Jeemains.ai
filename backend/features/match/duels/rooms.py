"""Phase 97b (Match W8, REQ-9710..9714): Match rooms (3-5 seats) and Gang War (up to 5 a side), backend.
One collection, match_rooms (kind room | gangwar); 1v1 duels (match_duels) are untouched. Everything a duel does per seat is reused
from duels/api.py: one server-made rules-2.0.0 RoundConfig + config hash for every seat, the start_at countdown lead, the v2 replay of
each seat's checkpoint/finish against that config, progress (2/s) with an in-memory WS fan-out to every seat and watcher.
Rooms rank cleared > score > stars > lower elapsed (equal keys share a place; a forfeit ranks last). Gang War: the side score is the
mean verified score of its seated members (a non-finisher counts as their checkpoint, or 0); ties -> more members cleared -> tie;
W/L/T goes to match_gang_record only (rf_gangs is read, never written). Payouts (refs match:room:<id> / match:gangwar:<id>) need
>= 2 humans who played to the end, else "too few players". Gated like duels (portal flag or DEV_ROUTES)."""
import asyncio
import json
import secrets
import time
import uuid
from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Header, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.match import identity, rewards
from features.match.duels import api as D, bot
from features.match.store import CHAPTERS

ROOMS, RECORD = "match_rooms", "match_gang_record"
ROOM_SEATS, SIDE_SEATS = 5, 5
rooms_router = APIRouter(prefix="/rooms", tags=["match-v1-rooms"])
gw_router = APIRouter(prefix="/gangwars", tags=["match-v1-gangwar"])
_sockets: dict = {}
_prog_ts: dict = {}
A401 = {401: {"content": {"application/json": {"example": D.ERR("unauthorized", "sign in or open the app as a guest first")}}}}


class FriendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    friend_pid: str = Field(min_length=3, max_length=20)


class RivalsIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    seats: int = Field(ge=1, le=4, description="practice rivals to add to empty seats (deterministic, distinct per seat)")


class WarIn(D.ScopeIn):
    gang_id: str = Field(min_length=3, max_length=40, description="the gang you challenge (its rf_gangs id)")
    my_gang_id: str = Field(min_length=3, max_length=40, description="your gang (one you are a member of; GET /gangwars/my-gangs)")


def key(r: dict) -> tuple:
    return (r["cleared"], r["score"], r["stars"], -r["elapsed_ms"])


def places(final: list, forfeit: list) -> list:
    """1-based places; equal keys share a place; forfeits last"""
    live = [i for i in range(len(final)) if not forfeit[i]]
    return [len(final) if forfeit[i] else 1 + sum(1 for j in live if key(final[j]) > key(final[i])) for i in range(len(final))]


def sides(final: list, seats: list) -> dict:
    """Gang War: mean verified score per side; ties -> more members cleared -> tie"""
    out = {}
    for sd in ("A", "B"):
        xs = [final[i] for i, s in enumerate(seats) if s["side"] == sd]
        out[sd] = {"mean": round(sum(x["score"] for x in xs) / len(xs), 2) if xs else 0.0, "cleared": sum(1 for x in xs if x["cleared"]), "seated": len(xs)}
    a, b = out["A"], out["B"]
    win = "A" if (a["mean"], a["cleared"]) > (b["mean"], b["cleared"]) else "B" if (b["mean"], b["cleared"]) > (a["mean"], a["cleared"]) else None
    return {"sides": out, "winner_side": win, "reason": "tie" if not win else "mean score" if a["mean"] != b["mean"] else "members cleared"}


def view(r: dict, pid: Optional[str]) -> dict:
    me = next((i for i, s in enumerate(r["seats"]) if s["player_id"] and s["player_id"] == pid), None)
    iso = lambda x: D._utc(x).isoformat() if x else None  # noqa: E731
    seats = []
    for i, s in enumerate(r["seats"]):
        v = {"seat": i, "you": i == me, "name": s["name"], "bot": s["bot"], "label": D.RIVAL if s["bot"] else None, "side": s.get("side"),
             "finished": bool(s["finish"]) and (not s["bot"] or r["status"] == "settled" or (r.get("start_at") and D._result_of(s, D.now(), D._utc(r["start_at"])) is not None)),
             "forfeit": s["forfeit"], "progress": D._progress(s, r) if r.get("start_at") else None}
        if i == me:
            v.update(finish=s["finish"], checkpoint=s["checkpoint"])
        seats.append(v)
    res = r.get("result")
    out = {"invites": [{"name": x["name"], "status": x["status"]} for x in r.get("invites", [])],
           "room_id": r["room_id"], "kind": r["kind"], "status": r["status"], "code": r.get("code") if me is not None else None, "host_seat": 0,
           "chapter_ids": r["chapter_ids"], "level": r["level"], "you_seat": me, "seats": seats, "gangs": r.get("gangs"),
           "start_at": iso(r.get("start_at")), "ends_at": iso(r.get("ends_at")), "server_now": D.now().isoformat(),
           "result": res and {**{k: x for k, x in res.items() if k != "rewards"}, "settled_at": iso(res["settled_at"]),
                              "reward": (res.get("rewards") or {}).get(str(me)) if me is not None else None}}
    if me is not None and r.get("config"):
        out.update(config=r["config"], config_hash=r.get("config_hash"))
    return out


def _j(r, pid):
    return json.loads(json.dumps(view(r, pid), default=str))


async def push(r: dict, t0: Optional[float] = None):
    for ws, pid in list((_sockets.get(r["room_id"]) or {}).items()):
        try:
            await ws.send_json({"t": "view", "room": _j(r, pid)})
            if t0 is not None:
                D.push_lat_ms.append((time.perf_counter() - t0) * 1000)
        except Exception:
            _sockets.get(r["room_id"], {}).pop(ws, None)


async def settle(r: dict) -> dict:
    if r["status"] != "live":
        return r
    t, start = D.now(), D._utc(r["start_at"])
    seats = r["seats"]
    res = [D._result_of(s, t, start) for s in seats]
    if not (all(x or s["forfeit"] for x, s in zip(res, seats)) or t >= D._utc(r["ends_at"])):
        return r
    forfeit = [s["forfeit"] for s in seats]
    final = [D.ZERO if s["forfeit"] else (x or (s["checkpoint"] if not s["bot"] else s["finish"]) or D.ZERO) for x, s in zip(res, seats)]
    result = {"settled_at": t, "seats": [{"score": f["score"], "stars": f["stars"], "cleared": f["cleared"], "elapsed_ms": f["elapsed_ms"] if f["elapsed_ms"] < 10 ** 9 else None,
                                          "from": "forfeit" if s["forfeit"] else "finish" if x else "checkpoint" if s.get("checkpoint") and not s["bot"] else "bot" if s["bot"] else "none"}
                                         for f, s, x in zip(final, seats, res)]}
    if r["kind"] == "room":
        result["places"] = places(final, forfeit)
    else:
        result.update(sides(final, seats))
    got = await get_db()[ROOMS].find_one_and_update({"room_id": r["room_id"], "status": "live"}, {"$set": {"status": "settled", "result": result}},
                                                   projection={"_id": 0}, return_document=True)
    if got:  # only the request that flipped live -> settled records and pays
        if got["kind"] == "gangwar":
            w = got["result"]["winner_side"]
            for sd in ("A", "B"):
                g = got["gangs"][sd]
                await get_db()[RECORD].update_one({"_id": g["id"]}, {"$set": {"name": g.get("name")},
                                                  "$inc": {"w": int(w == sd), "l": int(w is not None and w != sd), "t": int(w is None)}}, upsert=True)
        got = await _pay(got, final, res)
    r = got or await get_db()[ROOMS].find_one({"room_id": r["room_id"]}, {"_id": 0})
    asyncio.ensure_future(push(r))
    return r


async def _pay(r: dict, final: list, res: list) -> dict:
    exam = (await get_db()[CHAPTERS].find_one({"chapter_id": r["chapter_ids"][0]}, {"_id": 0, "exam": 1}) or {}).get("exam")
    humans = [i for i, s in enumerate(r["seats"]) if not s["bot"]]
    to_end = [i for i in humans if res[i] and not r["seats"][i]["forfeit"]]
    P, out = rewards.PAY, {}
    for i in humans:
        s = r["seats"][i]
        if r["kind"] == "room":
            pl = r["result"]["places"][i]
            p = P["room"]
            xp = p["played"] + (p["first"] if pl == 1 else p["second"] if pl == 2 and len(humans) >= 4 else 0)
            coins = p["first_coins"] if pl == 1 else p["second_coins"] if pl == 2 and len(humans) >= 4 else 0
            won = pl == 1
        else:
            p, won = P["gangwar"], r["result"]["winner_side"] == s["side"]
            xp, coins = p["played"] + (p["win"] if won else 0), p["win_coins"] if won else 0
        out[str(i)] = await rewards.award_match(get_db(), s["uid"], f"match:{r['kind']}:{r['room_id']}", r["kind"], exam, None if final[i] is D.ZERO else final[i],
                                                won=won, forfeit=s["forfeit"], table=(xp, coins), reason=None if len(to_end) >= 2 or s["forfeit"] else "too few players")
    await get_db()[ROOMS].update_one({"room_id": r["room_id"]}, {"$set": {"result.rewards": out}})
    r["result"]["rewards"] = out
    return r


async def _load(rid: str):
    r = await get_db()[ROOMS].find_one({"room_id": rid}, {"_id": 0})
    return await settle(r) if r else None


def _mine(r, pid):
    return next((i for i, s in enumerate(r["seats"]) if s["player_id"] == pid), None)


async def _call(rid, authorization, x_guest_id, host=False):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return None, None, None, D.err(401, "unauthorized", "sign in or open the app as a guest first")
    r = await _load(rid)
    if not r:
        return None, None, None, D.err(404, "not_found", "no such room")
    i = _mine(r, who["player_id"])
    if i is None or (host and i != 0):
        return None, None, None, D.err(403, "not_your_room" if i is None else "not_host", "you are not in this room" if i is None else "only the host can do this")
    return who, r, i, None


async def _create(kind, who, body, extra: dict):
    ids, k, e = await D._start(who, body)
    if e:
        return None, e
    level = await D._clamped(ids, await D.remembered(who["player_id"], k) or body.level)
    r = {"room_id": ("mg_" if kind == "gangwar" else "mr_") + uuid.uuid4().hex, "kind": kind, "status": "lobby", "scope_key": k, "chapter_ids": ids, "level": level,
         "code": "".join(secrets.choice(D.CODE_ABC) for _ in range(6)), "created_at": D.now(), "invited": [], **extra,
         "seats": [dict(D._seat(who, await D._name(who["uid"]), level), side="A" if kind == "gangwar" else None)]}
    await get_db()[ROOMS].insert_one(dict(r))
    return r, None


async def _start_round(r: dict, who) -> dict:
    rd = await D.make_round(r["room_id"], r["chapter_ids"], r["level"])
    if not rd:
        return D.err(404, "unknown_chapter", "no Match content for this scope")
    content = None
    seats = r["seats"]
    for i, s in enumerate(seats):
        if s["bot"]:  # deterministic and distinct per seat
            content = content or await D._content({**r, **rd})
            b = await asyncio.to_thread(bot.bot_round, rd["config"], content, f"{r['room_id']}:{i}")
            s.update(finish=b["result"], timeline=b["timeline"])
    got = await get_db()[ROOMS].find_one_and_update({"room_id": r["room_id"], "status": "lobby"}, {"$set": {"status": "live", "seats": seats, **rd, **D._timing(rd["config"])}},
                                                   projection={"_id": 0}, return_document=True)
    if not got:
        return D.err(409, "not_lobby", "this room has already started")
    asyncio.ensure_future(push(got))
    return JSONResponse(_j(got, who["player_id"]))


# ---------------------------------------------------------------------------------------------------------------- rooms
@rooms_router.post("", status_code=201, summary="Open a room (you host; seat 0); invite up to 4 friends, fill empty seats with practice rivals, then Start", responses=A401)
async def create_room(body: D.ScopeIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    r, e = await _create("room", who, body, {})
    return e or JSONResponse(_j(r, who["player_id"]), status_code=201)


@rooms_router.post("/{room_id}/invite", status_code=201, summary="Invite a friend (shared friends list) to your room; blocks are checked against the host and every seated player; lands in the Match inbox",
                   responses={409: {"content": {"application/json": {"example": D.ERR("cannot_invite", "Can't invite this player")}}}})
async def room_invite(room_id: str, body: FriendIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, r, i, e = await _call(room_id, authorization, x_guest_id, host=True)
    if e:
        return e
    if r["status"] != "lobby":
        return D.err(409, "not_lobby", "this room has already started")
    fuid = await identity.uid_of_pid(body.friend_pid)
    seated = [s["uid"] for s in r["seats"] if s["uid"]]
    if not fuid or fuid not in await identity.friends(who["uid"]) or any([await identity.blocked(u, fuid) for u in seated]) or fuid in seated:
        return D.err(409, "cannot_invite", "Can't invite this player")
    if len(r["seats"]) + len(r["invited"]) >= ROOM_SEATS:
        return D.err(409, "room_full", "a room has 5 seats")
    fp = identity.mp_of(fuid)
    await get_db()[ROOMS].update_one({"room_id": room_id, "invites.pid": {"$ne": fp}}, {"$addToSet": {"invited": fp},
                                     "$push": {"invites": {"pid": fp, "name": (await identity.names([fuid])).get(fuid, {}).get("name") or "Player", "status": "pending"}}})
    await get_db()[D.INBOX].insert_one({"inbox_id": "mi_" + uuid.uuid4().hex, "player_id": fp, "kind": "room", "room_id": room_id, "duel_id": None, "code": r["code"],
                                        "from_name": r["seats"][0]["name"], "chapter_ids": r["chapter_ids"], "created_at": D.now(),
                                        "expires_at": D.now() + D.INVITE_TTL, "status": "pending"})
    return JSONResponse({"ok": True, "code": r["code"]}, status_code=201)


@rooms_router.post("/join", summary="Join by the room's code (invited or not, like a duel code): a free seat, not started, no block either way with any seated player", responses=A401)
async def room_join(body: D.CodeIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    r = await get_db()[ROOMS].find_one({"code": body.code.upper(), "kind": "room", "status": "lobby"}, {"_id": 0})
    if not r or any([await identity.blocked(s["uid"], who["uid"]) for s in r["seats"] if s["uid"]]):  # blocked_between: either direction
        return D.err(404, "not_found", "no open room for this code")
    seat = D._seat(who, await D._name(who["uid"]), r["level"])
    got = await get_db()[ROOMS].find_one_and_update({"room_id": r["room_id"], "status": "lobby", "seats.player_id": {"$ne": who["player_id"]}, f"seats.{ROOM_SEATS - 1}": {"$exists": False}},
                                                   {"$push": {"seats": seat}, "$pull": {"invited": who["player_id"]}}, projection={"_id": 0}, return_document=True)
    if not got:
        return D.err(409, "room_full", "the room is full or already started")
    got = await get_db()[ROOMS].find_one_and_update({"room_id": r["room_id"], "invites.pid": who["player_id"]}, {"$set": {"invites.$.status": "joined"}},
                                                   projection={"_id": 0}, return_document=True) or got
    await get_db()[D.INBOX].update_many({"room_id": r["room_id"], "player_id": who["player_id"]}, {"$set": {"status": "accepted"}})
    asyncio.ensure_future(push(got))
    return JSONResponse(_j(got, who["player_id"]))


@rooms_router.post("/{room_id}/decline", summary="Decline a room invite (the host sees it as declined)")
async def room_decline(room_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    r = await get_db()[ROOMS].find_one_and_update({"room_id": room_id, "invites": {"$elemMatch": {"pid": who["player_id"], "status": "pending"}}},
                                                  {"$set": {"invites.$.status": "declined"}, "$pull": {"invited": who["player_id"]}}, projection={"_id": 0}, return_document=True)
    if not r:
        return D.err(404, "not_found", "no pending invite to this room")
    await get_db()[D.INBOX].update_many({"room_id": room_id, "player_id": who["player_id"]}, {"$set": {"status": "declined"}})
    asyncio.ensure_future(push(r))
    return {"ok": True}


@rooms_router.post("/{room_id}/rivals", summary="Host: fill empty seats with practice rivals")
async def room_rivals(room_id: str, body: RivalsIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, r, i, e = await _call(room_id, authorization, x_guest_id, host=True)
    if e:
        return e
    free = ROOM_SEATS - len(r["seats"]) - len(r["invited"])
    if r["status"] != "lobby" or body.seats > free:
        return D.err(409, "room_full", f"{max(0, free)} empty seats")
    bots = [dict(D._seat(None, f"{D.RIVAL} {len(r['seats']) + k}", r["level"], is_bot=True), side=None) for k in range(body.seats)]
    got = await get_db()[ROOMS].find_one_and_update({"room_id": room_id, "status": "lobby"}, {"$push": {"seats": {"$each": bots}}}, projection={"_id": 0}, return_document=True)
    asyncio.ensure_future(push(got))
    return JSONResponse(_j(got, who["player_id"]))


@rooms_router.post("/{room_id}/start", summary="Host: start - every seat gets the same RoundConfig (config hash) and the 3 s countdown")
async def room_start(room_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, r, i, e = await _call(room_id, authorization, x_guest_id, host=True)
    if e:
        return e
    if r["status"] != "lobby" or len(r["seats"]) < 3:
        return D.err(409, "not_ready", "a room plays with 3 to 5 seats")
    return await _start_round(r, who)


# ---------------------------------------------------------------------------------------------------------------- gang war
@gw_router.post("", status_code=201, summary="Challenge another gang (you sit on side A; up to 5 a side; shared rf_gangs membership, read only)", responses=A401)
async def create_war(body: WarIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    mine = next((g for g in await identity.gangs_of(who["uid"]) if g["id"] == body.my_gang_id), None)
    if not mine:
        return D.err(403, "not_in_gang", "you are not a member of that gang")
    other = await identity.gang(body.gang_id)
    if not other or mine["id"] == other["id"]:
        return D.err(409, "cannot_challenge", "challenge a different, open gang")
    r, e = await _create("gangwar", who, D.ScopeIn(chapter_ids=body.chapter_ids, level=body.level),
                         {"gangs": {"A": {"id": mine["id"], "name": mine["name"]}, "B": {"id": other["id"], "name": other["name"]}}})
    if e:
        return e
    me = r["seats"][0]["name"]
    for u in dict.fromkeys(mine["members"] + other["members"]):  # discovery: every member of both gangs, except blocked pairs
        if u != who["uid"] and not await identity.blocked(who["uid"], u):
            await get_db()[D.INBOX].insert_one({"inbox_id": "mi_" + uuid.uuid4().hex, "player_id": identity.mp_of(u), "kind": "gangwar", "room_id": r["room_id"], "duel_id": None,
                                                "code": None, "from_name": me, "gangs": r["gangs"], "chapter_ids": r["chapter_ids"], "created_at": D.now(),
                                                "expires_at": D.now() + D.INVITE_TTL, "status": "pending"})
    return JSONResponse(_j(r, who["player_id"]), status_code=201)


@gw_router.post("/{war_id}/join", summary="A member of either gang takes a seat on their side (up to 5 a side)", responses=A401)
async def war_join(war_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    r = await get_db()[ROOMS].find_one({"room_id": war_id, "kind": "gangwar", "status": "lobby"}, {"_id": 0})
    mine = {g["id"] for g in await identity.gangs_of(who["uid"])}
    side = next((sd for sd in ("A", "B") if r and r["gangs"][sd]["id"] in mine), None)
    if not side:
        return D.err(404, "not_found", "no open gang war for your gang")
    seat = dict(D._seat(who, await D._name(who["uid"]), r["level"]), side=side)
    got = await get_db()[ROOMS].find_one_and_update({"room_id": war_id, "status": "lobby", "seats.player_id": {"$ne": who["player_id"]},
                                                    "$expr": {"$lt": [{"$size": {"$filter": {"input": "$seats", "cond": {"$eq": ["$$this.side", side]}}}}, SIDE_SEATS]}},
                                                   {"$push": {"seats": seat}}, projection={"_id": 0}, return_document=True)
    if not got:
        return D.err(409, "side_full", "your side is full, or you are already seated")
    asyncio.ensure_future(push(got))
    return JSONResponse(_j(got, who["player_id"]))


@gw_router.post("/{war_id}/start", summary="Challenger: start once both sides have a member - one identical round for every seat")
async def war_start(war_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, r, i, e = await _call(war_id, authorization, x_guest_id, host=True)
    if e:
        return e
    if r["status"] != "lobby" or not all(any(s["side"] == sd for s in r["seats"]) for sd in ("A", "B")):
        return D.err(409, "not_ready", "both sides need a seated member")
    return await _start_round(r, who)


@gw_router.get("/my-gangs", summary="Your gangs (rf_gangs, read only): pick one as my_gang_id")
async def my_gangs(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    return {"gangs": [{"id": g["id"], "name": g["name"], "members": len(g["members"])} for g in await identity.gangs_of(who["uid"])]}


@gw_router.get("/open", summary="Open (lobby) or starting (countdown) gang wars of a gang you belong to")
async def open_wars(gang_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if gang_id not in {g["id"] for g in await identity.gangs_of(who["uid"])}:
        return D.err(403, "not_in_gang", "you are not a member of that gang")
    q = {"kind": "gangwar", "$or": [{"gangs.A.id": gang_id}, {"gangs.B.id": gang_id}],
         "$and": [{"$or": [{"status": "lobby"}, {"status": "live", "start_at": {"$gt": D.now()}}]}]}
    out = []
    async for r in get_db()[ROOMS].find(q, {"_id": 0}).sort("created_at", -1).limit(20):
        out.append({"room_id": r["room_id"], "status": "open" if r["status"] == "lobby" else "starting", "gangs": r["gangs"],
                    "your_side": "A" if r["gangs"]["A"]["id"] == gang_id else "B", "chapter_ids": r["chapter_ids"], "level": r["level"],
                    "seated": {sd: sum(1 for s in r["seats"] if s.get("side") == sd) for sd in ("A", "B")}, "you_seated": any(s["player_id"] == who["player_id"] for s in r["seats"]),
                    "start_at": r["start_at"].isoformat() if r.get("start_at") else None})
    return {"wars": out, "server_now": D.now().isoformat()}


@gw_router.get("/record/{gang_id}", summary="A gang's Match Gang War record (match_gang_record only; the RF gang record is separate and unchanged)")
async def war_record(gang_id: str):
    d = await get_db()[RECORD].find_one({"_id": gang_id}) or {}
    return {"gang_id": gang_id, "w": d.get("w", 0), "l": d.get("l", 0), "t": d.get("t", 0)}


# ---------------------------------------------------------------------------------------------------------------- shared per-seat routes
def _routes(rt: APIRouter, noun: str):
    @rt.get("/{room_id}", summary=f"The {noun}, masked for you (the WebSocket's polling fallback)")
    async def get_one(room_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
        who, r, i, e = await _call(room_id, authorization, x_guest_id)
        return e or JSONResponse(_j(r, who["player_id"]))

    @rt.post("/{room_id}/progress", summary="Display-only progress (at most 2/s per seat), fanned out at once to every seat and watcher")
    async def progress(room_id: str, body: D.ProgressIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
        t0 = time.perf_counter()
        who, r, i, e = await _call(room_id, authorization, x_guest_id)
        if e:
            return e
        if r["status"] != "live":
            return D.err(409, "not_live", f"the {noun} is not live")
        k, tn = (room_id, i), time.time()
        if tn - _prog_ts.get(k, 0.0) < D.PROGRESS_MIN_S:
            return D.err(429, "too_fast", "at most two progress messages per second")
        _prog_ts[k] = tn
        r["seats"][i].update(progress=body.model_dump(), progress_ts=tn)
        await push(r, t0)
        await get_db()[ROOMS].update_one({"room_id": room_id}, {"$set": {f"seats.{i}.progress": body.model_dump(), f"seats.{i}.progress_ts": tn}})
        return {"ok": True}

    @rt.post("/{room_id}/checkpoint", summary="A server-verified log prefix (every <= 5 s and on reconnect; at most one per 2 s)")
    async def checkpoint(room_id: str, body: D.LogIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
        who, r, i, e = await _call(room_id, authorization, x_guest_id)
        if e:
            return e
        s = r["seats"][i]
        if r["status"] != "live" or s["finish"] or s["forfeit"] or D.now() > D._utc(r["ends_at"]):
            return D.err(409, "not_live", "this seat can't checkpoint now")
        if time.time() - s.get("checkpoint_ts", 0) < D.CHECKPOINT_MIN_S:
            return D.err(429, "too_fast", "at most one checkpoint per 2 s")
        prev = s.get("checkpoint_log")
        if prev and not (body.log.get("moves", "").startswith(prev["moves"]) and body.log.get("ms", [])[:len(prev["ms"])] == prev["ms"]):
            return D.err(422, "not_a_prefix", "a checkpoint must extend the previous one")
        v, e = await D._replayed(r, body.log, True)
        if e:
            return e
        await get_db()[ROOMS].update_one({"room_id": room_id}, {"$set": {f"seats.{i}.checkpoint": v, f"seats.{i}.checkpoint_ts": time.time(),
                                                                         f"seats.{i}.checkpoint_log": {"moves": body.log["moves"], "ms": body.log["ms"]}}})
        return {"ok": True, "checkpoint": v}

    @rt.post("/{room_id}/finish", summary="Your full log, replayed against the shared round; late, foreign or tampered logs are rejected")
    async def finish(room_id: str, body: D.LogIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
        who, r, i, e = await _call(room_id, authorization, x_guest_id)
        if e:
            return e
        s = r["seats"][i]
        if r["status"] != "live" or s["finish"] or s["forfeit"]:
            return D.err(409, "too_late" if r["status"] == "settled" and not s["finish"] else "not_live", f"this seat has finished or the {noun} is over")
        if D.now() > D._utc(r["ends_at"]):
            return D.err(409, "too_late", f"the {noun} ended before this finish arrived")
        v, e = await D._replayed(r, body.log, False)
        if e:
            return e
        r = await get_db()[ROOMS].find_one_and_update({"room_id": room_id, f"seats.{i}.finish": None}, {"$set": {f"seats.{i}.finish": v}}, projection={"_id": 0}, return_document=True)
        if not r:
            return D.err(409, "not_live", "already finished")
        from features.match import learning
        await learning.record_safe(who, f"{r['kind']}:{room_id}:{who['player_id']}", body.log, await D._content(r), get_db())  # phase 98a
        r = await settle(r)
        asyncio.ensure_future(push(r))
        return JSONResponse(_j(r, who["player_id"]))

    @rt.post("/{room_id}/forfeit", summary="Leave: you rank last (a lobby seat just leaves; the host leaving a lobby cancels it)")
    async def forfeit(room_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
        who, r, i, e = await _call(room_id, authorization, x_guest_id)
        if e:
            return e
        if r["status"] == "lobby":
            upd = {"$set": {"status": "cancelled"}} if i == 0 else {"$pull": {"seats": {"player_id": who["player_id"]}}}
            await get_db()[ROOMS].update_one({"room_id": room_id, "status": "lobby"}, upd)
            return {"ok": True, "status": "cancelled" if i == 0 else "left"}
        if r["status"] != "live":
            return D.err(409, "not_live", f"the {noun} is over")
        r = await get_db()[ROOMS].find_one_and_update({"room_id": room_id}, {"$set": {f"seats.{i}.forfeit": True}}, projection={"_id": 0}, return_document=True)
        r = await settle(r)
        return JSONResponse(_j(r, who["player_id"]))

    @rt.get("/{room_id}/ws", status_code=426, summary=f"WebSocket (documented here; an HTTP GET answers 426): live masked views of one {noun}",
            description='First frame `{"token": "…"}` or `{"guest": "…"}` (`"watch": true` to spectate, Rapid Fire can_watch rule). Server frames: '
                        '`{"t": "view", "room": <GET body>}` on connect and on every change (join, rivals, start, progress, checkpoint, finish, settle). '
                        'Send `p` at least every 20 s (answered `p`); 60 s of silence closes. Close codes 4401 auth, 4404 not found / not allowed.')
    async def ws_doc(room_id: str):
        return D.err(426, "upgrade_required", "connect with a WebSocket")

    @rt.websocket("/{room_id}/ws")
    async def ws(socket: WebSocket, room_id: str):
        await socket.accept()
        try:
            hello = json.loads(await asyncio.wait_for(socket.receive_text(), timeout=8))
            who = await identity.player(("Bearer " + hello["token"]) if hello.get("token") else None, hello.get("guest"))
        except Exception:
            await socket.close(code=4401)
            return
        r = await _load(room_id)
        seat = _mine(r, who["player_id"]) if r else None
        if not r or (seat is None and not (hello.get("watch") and r["status"] in ("live", "settled") and await identity.can_watch(who["uid"], [s["uid"] for s in r["seats"] if s["uid"]]))):
            await socket.close(code=4404)
            return
        pid = who["player_id"] if seat is not None else None
        _sockets.setdefault(room_id, {})[socket] = pid
        try:
            await socket.send_json({"t": "view", "room": _j(r, pid)})
            while True:
                if await asyncio.wait_for(socket.receive_text(), timeout=60) == "p":
                    await socket.send_text("p")
                    r = await _load(room_id)
                    if r and r["status"] == "settled":
                        await socket.send_json({"t": "view", "room": _j(r, pid)})
        except (WebSocketDisconnect, asyncio.TimeoutError, Exception):
            pass
        finally:
            (_sockets.get(room_id) or {}).pop(socket, None)


_routes(rooms_router, "room")
_routes(gw_router, "gang war")
_ = timedelta
