"""Phase 15 match rooms (the old app's rooms.py): challenge up to 4 friends, 5 seats, 180 s, accept / decline banner,
START, rematch "Badla". The inbox keeps "online" fresh and carries the challenge banner (checked every 8 s)."""
import time
import uuid
from typing import List, Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument

from core.db import get_db
from features.duels.duels import MAX_PLAYERS, seat_duel
from features.duels.gangs import battle_sides
from features.duels.social import account_uid, social_cap, are_friends, blocked_between, by_pid, card, profile
from features.rapid.router import MAX_PICKS, Pick, label_of, normalise

router = APIRouter(prefix="/rf", tags=["rooms"])

ROOM_SECONDS = 180
SEATS = MAX_PLAYERS
WAITING = ("sent", "seen")
ORDER = {"joined": 0, "seen": 1, "sent": 2, "declined": 3, "left": 3}
AFTER = ReturnDocument.AFTER


class RoomIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    exam: Literal["JEE", "NEET"]
    pids: List[str] = Field(default_factory=list, max_length=SEATS - 1)
    picks: Optional[List[Pick]] = Field(default=None, max_length=MAX_PICKS)
    count: Literal[30, 50, 100] = 30
    rematch_of: Optional[str] = Field(default=None, max_length=64)
    gang_id: Optional[str] = Field(default=None, max_length=16)  # Gang War: my gang …
    rival_gang_id: Optional[str] = Field(default=None, max_length=16)  # … against this one, up to 5 a side


def joined_of(c: dict) -> list:
    return sorted((i for i in c["invites"] if i["status"] == "joined"), key=lambda i: i["ts"])


async def start(c: dict) -> dict:
    db = get_db()
    got = await db["rf_challenges"].find_one_and_update({"id": c["id"], "status": "open"}, {"$set": {"status": "starting"}}, return_document=AFTER)
    if not got:
        return await db["rf_challenges"].find_one({"id": c["id"]})
    war = bool(got.get("teams"))
    seats = [got["from_uid"]] + [i["uid"] for i in joined_of(got)][:9 if war else SEATS - 1]
    did = await seat_duel(got["exam"], got["picks"], seats, got["id"], got.get("cards_n") or 30,
                          teams=got.get("teams"), team_of={i["uid"]: i.get("team", "a") for i in got["invites"]} if war else None)
    return await db["rf_challenges"].find_one_and_update({"id": c["id"]}, {"$set": {"status": "started", "duel_id": did}}, return_document=AFTER)


async def settle(c: dict) -> dict:
    """Start or close a room whose moment has come (REQ-332, REQ-333)."""
    if c["status"] != "open":
        return c
    joined = len(joined_of(c))
    ready, full = joined >= 1, joined >= len(c["invites"])
    if c.get("teams"):  # a Gang War needs at least one rival in the room
        ready = any(i.get("team") == "b" for i in joined_of(c))
    waiting = any(i["status"] in WAITING for i in c["invites"])
    late = time.time() > c["expires_ts"]
    if ready and (c.get("single") or c.get("go") or full or not waiting or late):
        return await start(c)
    if not ready and (late or not waiting):
        return await get_db()["rf_challenges"].find_one_and_update({"id": c["id"], "status": "open"}, {"$set": {"status": "expired" if late else "declined"}},
                                                                   return_document=AFTER) or await get_db()["rf_challenges"].find_one({"id": c["id"]})
    return c


async def view(c: dict, uid: str) -> dict:
    c = await settle(c)
    db = get_db()
    uids = [c["from_uid"]] + [i["uid"] for i in c["invites"]]
    profs = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": uids}}).to_list(len(uids))}
    mine = next((i for i in c["invites"] if i["uid"] == uid), None)
    host = c["from_uid"] == uid
    joined = len(joined_of(c))
    war = {"team_mode": True, "teams": c["teams"], "my_team": "a" if host else (mine or {}).get("team")} if c.get("teams") else {"team_mode": False}
    return {**war, "id": c["id"], "status": c["status"], "label": c.get("label"), "exam": c["exam"], "cards": c.get("cards_n") or 30, "duel_id": c.get("duel_id"),
            "single": bool(c.get("single")), "rematch_of": c.get("rematch_of"), "revenge": bool(c.get("revenge")), "expires_in": max(0, round(c["expires_ts"] - time.time())),
            "seats": len(c["invites"]) + 1 if c.get("teams") else min(SEATS, len(c["invites"]) + 1), "joined": joined + 1, "is_host": host, "my_status": "host" if host else mine["status"] if mine else None,
            "can_start": host and c["status"] == "open" and (any(i.get("team") == "b" for i in joined_of(c)) if c.get("teams") else joined >= 1),
            "host": card(profs.get(c["from_uid"], {"uid": c["from_uid"]})),
            "players": [card(profs.get(i["uid"], {"uid": i["uid"]})) | {"status": i["status"], "you": i["uid"] == uid, "team": i.get("team")}
                        for i in sorted(c["invites"], key=lambda i: (ORDER[i["status"]], i["ts"]))]}


async def owned(cid: str, uid: str) -> dict:
    c = await get_db()["rf_challenges"].find_one({"id": cid, "$or": [{"from_uid": uid}, {"invites.uid": uid}]}, {"_id": 0})
    if not c:
        raise HTTPException(404, "This challenge isn't for you, or it no longer exists.")
    return c


async def free(uid: str, keep: Optional[str] = None) -> None:
    """One open room at a time: close the rooms this player hosts and leave the ones they joined."""
    db = get_db()
    await db["rf_challenges"].update_many({"from_uid": uid, "status": "open", "id": {"$ne": keep}}, {"$set": {"status": "cancelled"}})
    await db["rf_challenges"].update_many({"status": "open", "id": {"$ne": keep}, "invites": {"$elemMatch": {"uid": uid, "status": "joined"}}},
                                          {"$set": {"invites.$.status": "left"}, "$inc": {"joined": -1}})


async def join(cid: str, uid: str) -> dict:
    now = time.time()
    before = await owned(cid, uid)
    if before["from_uid"] == uid:
        raise HTTPException(403, "Only invited players can accept.")
    if await blocked_between(uid, before["from_uid"]) or (not before.get("teams") and not await are_friends(uid, before["from_uid"])):
        raise HTTPException(403, "Add this player with their Friend Code first.")
    c = await get_db()["rf_challenges"].find_one_and_update(
        {"id": cid, "status": "open", "expires_ts": {"$gt": now}, "joined": {"$lt": 9 if before.get("teams") else SEATS - 1}, "invites": {"$elemMatch": {"uid": uid, "status": {"$ne": "joined"}}}},
        {"$set": {"invites.$.status": "joined", "invites.$.ts": now}, "$inc": {"joined": 1}}, projection={"_id": 0}, return_document=AFTER)
    if not c:
        c = await owned(cid, uid)
        if any(i["uid"] == uid and i["status"] == "joined" for i in c["invites"]):
            return await view(c, uid)
        raise HTTPException(409, "Match full." if c["status"] == "open" and c["expires_ts"] > now else "This challenge is no longer open.")
    await free(uid, keep=cid)
    return await view(c, uid)


@router.post("/challenges")
async def create(body: RoomIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    now, revenge, teams, team_of = time.time(), False, None, {}
    if body.rematch_of:  # REQ-335: Badla, the same players on the same chapters
        duel = await db["rf_duels"].find_one({"id": body.rematch_of, "players.uid": uid, "status": "finished"}, {"_id": 0})
        if not duel:
            raise HTTPException(404, "Match not found.")
        picks = normalise(body.picks, body.exam) if body.picks else duel["picks"]
        exam = duel["exam"]
        open_one = await db["rf_challenges"].find_one({"rematch_of": body.rematch_of, "status": "open", "expires_ts": {"$gt": now}, "invites.uid": uid}, {"_id": 0})
        if open_one:  # the other player already opened the rematch: take a seat
            return await join(open_one["id"], uid)
        targets = [p["uid"] for p in duel["players"] if p["uid"] != uid and not p.get("bot")]
        targets = [t for t in targets if await are_friends(uid, t) and not await blocked_between(uid, t)]
        if not targets:
            raise HTTPException(403, "Rematches are for friends. Add this player with their Friend Code first.")
        revenge = len(duel["players"]) == 2 and duel.get("winner") not in (uid, "tie")
    elif body.gang_id and body.rival_gang_id:  # REQ-365: rivals need not be friends
        exam = body.exam
        picks = normalise(body.picks or [], exam)
        if not picks:
            raise HTTPException(404, "Pick a chapter first.")
        teams, team_of = await battle_sides(uid, body.gang_id, body.rival_gang_id)
        targets = list(team_of)
    else:
        exam = body.exam
        picks = normalise(body.picks or [], exam)
        if not picks:
            raise HTTPException(404, "Pick a chapter first.")
        targets = list(dict.fromkeys([(await by_pid(pid))["uid"] for pid in body.pids]))
        if not targets:
            raise HTTPException(400, "There's nobody to challenge here yet.")
        if uid in targets:
            raise HTTPException(400, "You can't challenge yourself.")
        for t in targets:
            if await blocked_between(uid, t):
                raise HTTPException(403, "You can't challenge this player.")
            if not await are_friends(uid, t):
                raise HTTPException(403, "Add this player with their Friend Code first.")
    await profile(uid)
    await free(uid)
    c = {"id": str(uuid.uuid4()), "from_uid": uid, "exam": exam, "picks": picks, "label": label_of(picks, exam), "cards_n": body.count, "revenge": revenge,
         "status": "open", "created_ts": now, "expires_ts": now + ROOM_SECONDS, "rematch_of": body.rematch_of, "single": len(targets) == 1, "joined": 0,
         "invites": [{"uid": t, "status": "sent", "ts": now, **({"team": team_of[t]} if teams else {})} for t in targets[:9 if teams else SEATS - 1]],
         **({"teams": teams, "single": False} if teams else {})}
    await db["rf_challenges"].insert_one(dict(c))
    return await view(c, uid)


@router.get("/challenges/{cid}")
async def get(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    return await view(await owned(cid, uid), uid)


@router.post("/challenges/{cid}/accept")
async def accept(cid: str, request: Request, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await social_cap(uid, request)  # Phase 37a: room joins share the social budget
    return await join(cid, uid)


async def change(cid: str, uid: str, query: dict, update: dict) -> dict:
    await owned(cid, uid)
    await get_db()["rf_challenges"].update_one({"id": cid, "status": "open", **query}, update)
    return await view(await owned(cid, uid), uid)


@router.post("/challenges/{cid}/decline")
async def decline(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    return await change(cid, uid, {"invites": {"$elemMatch": {"uid": uid, "status": {"$in": list(WAITING)}}}}, {"$set": {"invites.$.status": "declined"}})


@router.post("/challenges/{cid}/start")
async def start_now(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    c = await owned(cid, uid)
    if c["from_uid"] != uid:
        raise HTTPException(403, "Only the player who sent the challenge can start it.")
    if c["status"] == "open" and not joined_of(c):
        raise HTTPException(409, "Wait for at least one friend to join.")
    return await change(cid, uid, {"from_uid": uid}, {"$set": {"go": True}})


@router.post("/challenges/{cid}/cancel")
async def cancel(cid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    return await change(cid, uid, {"from_uid": uid}, {"$set": {"status": "cancelled"}})


@router.get("/inbox")
async def inbox(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Every open app looks here every 8 s: keeps you "online" (60 s) and brings the challenge banner (REQ-331)."""
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    now = time.time()
    await profile(uid)
    await db["rf_profiles"].update_one({"uid": uid}, {"$set": {"seen_ts": now}})
    talks = await db["rf_challenges"].find({"status": {"$in": ["open", "starting", "started"]}, "$or": [{"from_uid": uid}, {"invites.uid": uid}],
                                            "created_ts": {"$gt": now - ROOM_SECONDS - 600}}, {"_id": 0}).sort("created_ts", -1).limit(20).to_list(20)
    talks = [await settle(c) for c in talks]
    status_of = lambda c: next((i["status"] for i in c["invites"] if i["uid"] == uid), None)  # noqa: E731
    rooms = [c for c in talks if c["status"] == "open" and c["expires_ts"] > now and status_of(c) in WAITING][:3]
    unseen = [c["id"] for c in rooms if status_of(c) == "sent"]
    if unseen:
        await db["rf_challenges"].update_many({"id": {"$in": unseen}, "invites": {"$elemMatch": {"uid": uid, "status": "sent"}}}, {"$set": {"invites.$.status": "seen"}})
    # a room I host or joined that just started: the phone opens the match
    started = None
    for c in talks:
        if c["status"] == "started" and c.get("duel_id") and (c["from_uid"] == uid or status_of(c) == "joined") \
                and await db["rf_duels"].find_one({"id": c["duel_id"], "status": "ready", "players": {"$elemMatch": {"uid": uid, "done": False}}}, {"_id": 1}):
            started = c
            break
    hosts = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": [c["from_uid"] for c in rooms]}}).to_list(10)}
    return {"poll_s": 8, "started": {"room": started["id"], "duel_id": started["duel_id"]} if started else None,
            "challenges": [{"id": c["id"], "label": c.get("label"), "revenge": bool(c.get("revenge")), "expires_in": max(0, round(c["expires_ts"] - now)),
                            "joined": c.get("joined", 0) + 1, "seats": len(c["invites"]) + 1 if c.get("teams") else min(SEATS, len(c["invites"]) + 1),
                            "war": {"from_gang": c["teams"]["a"]["name"], "to_gang": c["teams"]["b"]["name"], "my_team": status_team(c, uid)} if c.get("teams") else None, "from": card(hosts.get(c["from_uid"], {"uid": c["from_uid"]}))} for c in rooms]}


def status_team(c: dict, uid: str):
    return next((i.get("team") for i in c["invites"] if i["uid"] == uid), None)


async def ensure_indexes(db) -> None:
    await db["rf_challenges"].create_index("id", unique=True)
    await db["rf_challenges"].create_index([("invites.uid", 1), ("status", 1)])
    await db["rf_challenges"].create_index([("from_uid", 1), ("status", 1)])
