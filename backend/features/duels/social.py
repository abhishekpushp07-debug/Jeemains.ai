"""Phase 15 friends (the old app's social.py): Friend Codes, both-way friends, remove, block, the online list.
A player is "a:<account id>" (signed in) or "g:<guest id>"; since Phase 37a guests have friends, code duels and rooms too."""
import hashlib
import random
import re
import time
from datetime import datetime, timezone
from typing import Literal, Optional

from bson import ObjectId
from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.store.look import look_of
from features.rapid.router import player
from features.rewards.service import crown_of, level_of

router = APIRouter(prefix="/rf", tags=["friends"])

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CODE_RE = re.compile(r"^[A-HJ-NP-Z2-9]{8}$")
PID_RE = re.compile(r"^P[0-9A-F]{8}$")
MAX_FRIENDS = 500
ONLINE_S = 60
_misses: dict = {}


def make_pid(uid: str) -> str:
    return "P" + hashlib.sha256(("rf-player:" + uid).encode()).hexdigest()[:8].upper()


async def name_of(uid: str) -> str:
    if uid.startswith("a:") and ObjectId.is_valid(uid[2:]):
        acc = await get_db()["accounts"].find_one({"_id": ObjectId(uid[2:]), "deleted_at": None}, {"name": 1})
        if acc and acc.get("name"):
            return acc["name"][:24]
    own = await get_db()["rf_profiles"].find_one({"uid": uid}, {"name_set": 1})  # a guest's name from Me (Phase 20)
    return (own or {}).get("name_set") or "Guest · " + make_pid(uid)[1:5]  # REQ-871: a stable guest handle


async def profile(uid: str) -> dict:
    """The player's rf profile with a pid and the current account name (written when missing or changed)."""
    db = get_db()
    p = await db["rf_profiles"].find_one({"uid": uid}) or {"uid": uid}
    name = await name_of(uid)
    if p.get("pid") != make_pid(uid) or p.get("name") != name:
        await db["rf_profiles"].update_one({"uid": uid}, {"$set": {"pid": make_pid(uid), "name": name}}, upsert=True)
        p.update(pid=make_pid(uid), name=name)
    return p


def card(p: dict, now: Optional[float] = None) -> dict:
    now = now or time.time()
    return {"pid": p.get("pid") or make_pid(p["uid"]), "name": p.get("name") or "Player", "level": level_of(p.get("xp", 0)),
            "wins": p.get("wins", 0), "online": now - (p.get("seen_ts") or 0) < ONLINE_S, "crown": crown_of(p), **look_of(p)}


async def account_uid(authorization: Optional[str], guest: Optional[str]) -> str:
    """Phase 37a (owner: no feature needs signing in): friends, gangs, rooms, code duels and Friends Cups take any
    player, a guest ("g:<id>") as well as an account ("a:<id>")."""
    return await player(authorization, guest)


async def social_cap(uid: str, request: Optional[Request]) -> None:
    """Phase 37a (REQ-877): one budget of social actions per player per 15 min (friend adds, room joins, gang joins and
    invites), the same for guests and accounts; guests also share one budget per IP (bulk-made guests). Direct local calls
    (no proxy, 127.0.0.1: the test suite and internal jobs) skip the IP budget."""
    from features.accounts.limits import reserve
    db = get_db()
    if await reserve(db, "social", uid):
        raise HTTPException(429, "Too many requests. Try again in a few minutes.")
    if uid.startswith("g:") and request is not None:
        from features.accounts.router import client_ip  # root (20 Dec): the real student address (Phase 71), never the spoofable left hop
        fwd = bool(request.headers.get("x-forwarded-for") or request.headers.get("x-real-ip"))
        ip = client_ip(request)
        if ip and (fwd or ip not in ("127.0.0.1", "::1")) and await reserve(db, "social_ip", ip):
            raise HTTPException(429, "Too many requests. Try again in a few minutes.")


async def friend_code_of(uid: str) -> str:
    db = get_db()
    p = await profile(uid)
    if p.get("friend_code"):
        return p["friend_code"]
    for _ in range(12):
        code = "".join(random.choices(CODE_ALPHABET, k=8))
        try:
            await db["rf_profiles"].update_one({"uid": uid, "friend_code": {"$exists": False}}, {"$set": {"friend_code": code}})
        except DuplicateKeyError:
            continue
        got = await db["rf_profiles"].find_one({"uid": uid}, {"friend_code": 1})
        if got and got.get("friend_code"):
            return got["friend_code"]
    raise HTTPException(503, "Could not make your Friend Code. Please try again.")


async def are_friends(a: str, b: str) -> bool:
    return bool(await get_db()["rf_friends"].find_one({"uid": a, "fid": b}, {"_id": 1}))


async def blocked_between(a: str, b: str) -> bool:
    return bool(await get_db()["rf_blocks"].find_one({"$or": [{"uid": a, "bid": b}, {"uid": b, "bid": a}]}, {"_id": 1}))


async def by_pid(pid: str) -> dict:
    p = await get_db()["rf_profiles"].find_one({"pid": str(pid).upper()}) if PID_RE.match(str(pid).upper()) else None
    if not p:
        raise HTTPException(404, "Player not found.")
    return p


async def by_code(uid: str, raw: str) -> dict:
    now = time.time()
    recent = _misses[uid] = [t for t in _misses.get(uid, []) if now - t < 600]
    if len(recent) >= 20:
        raise HTTPException(429, "Too many wrong codes. Try again in a few minutes.")
    code = re.sub(r"[^A-Za-z0-9]", "", str(raw or "")).upper()
    p = await get_db()["rf_profiles"].find_one({"friend_code": code}) if CODE_RE.match(code) else None
    if not p or (p["uid"] != uid and await blocked_between(uid, p["uid"])):
        recent.append(now)
        raise HTTPException(404, "No player has this Friend Code. Check it and try again.")
    return p


class CodeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=8, max_length=12)


class TargetIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pid: str = Field(min_length=9, max_length=9)


@router.get("/friends")
async def friends(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    fids = [e["fid"] async for e in db["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS)]
    rows = await db["rf_profiles"].find({"uid": {"$in": fids}}).to_list(MAX_FRIENDS)
    now = time.time()
    items = sorted((card(p, now) | {"seen_ts": p.get("seen_ts") or 0} for p in rows), key=lambda x: (not x["online"], -x["seen_ts"], x["name"]))
    return {"items": items}


BADLA_MAX = 5


@router.get("/feed")
async def friend_feed(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Phase 25 (the old app's friend activity): what your friends did in the arena over the last 7 days, newest first.
    Read only, worked out from the finished matches and cups already stored: wins against real players, win runs of
    3, 5 and 10, and Knockout Cup titles. Nothing is written for it, so no rule or payout changes."""
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    hidden = {b["bid"] async for b in db["rf_blocks"].find({"uid": uid}, {"_id": 0, "bid": 1})} | {b["uid"] async for b in db["rf_blocks"].find({"bid": uid}, {"_id": 0, "uid": 1})}
    fids = [e["fid"] async for e in db["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS) if e["fid"] not in hidden]
    if not fids:
        return {"items": []}
    now = time.time()
    week, month = now - 7 * 86400, now - 30 * 86400
    duels = await db["rf_duels"].find({"players.uid": {"$in": fids}, "status": "finished", "finished_ts": {"$gt": month}},
                                      {"_id": 0, "id": 1, "winner": 1, "finished_ts": 1, "vs_bot": 1, "players.uid": 1, "players.name": 1, "players.score": 1}).sort("finished_ts", 1).to_list(3000)
    events, runs, fset = [], {}, set(fids)
    for d in duels:
        for x in d["players"]:
            f = x["uid"]
            if f not in fset:
                continue
            won = d.get("winner") == f
            runs[f] = runs.get(f, 0) + 1 if won else 0
            if not won or d["finished_ts"] <= week:
                continue
            others = [o for o in d["players"] if o["uid"] != f]
            real = [o for o in others if not str(o["uid"]).startswith("bot")]
            if real and not d.get("vs_bot"):
                one = len(others) == 1
                events.append((d["finished_ts"], f, d["id"] + ":win", "win", {"vs": others[0].get("name") or "Rival", "mine": x.get("score", 0), "theirs": others[0].get("score", 0)} if one
                               else {"players": len(d["players"]), "mine": x.get("score", 0)}))
            if runs[f] in (3, 5, 10):
                events.append((d["finished_ts"], f, d["id"] + ":run", "run", {"n": runs[f]}))
    async for c in db["rf_cups"].find({"champion": {"$in": fids}, "status": "finished", "finished_ts": {"$gt": week}}, {"_id": 0, "id": 1, "champion": 1, "finished_ts": 1}):
        events.append((c["finished_ts"], c["champion"], "cup:" + c["id"], "badge", {"title": "Cup Champion"}))
    events.sort(key=lambda e: -e[0])
    events = events[:30]
    profs = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": list({e[1] for e in events})}}).to_list(len(events) or 1)}
    return {"items": [{"id": i, "kind": k, "data": data, "ts": ts, "from": card(profs[f], now)} for ts, f, i, k, data in events if f in profs]}


@router.get("/badla")
async def badla_pending(exam: Optional[Literal["JEE", "NEET"]] = None, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Phase 23 (the old app's "Badla pending"): friends whose latest 1 v 1s against you were your losses (ties skipped).
    It is gone once you win one back, or after BADLA_MAX losses in a row. Read-only: the rematch itself is POST /challenges."""
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    hidden = {b["bid"] async for b in db["rf_blocks"].find({"uid": uid}, {"_id": 0, "bid": 1})} | {b["uid"] async for b in db["rf_blocks"].find({"bid": uid}, {"_id": 0, "uid": 1})}
    fids = {e["fid"] async for e in db["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).limit(MAX_FRIENDS)} - hidden
    if not fids:
        return {"items": [], "max": BADLA_MAX}
    q = {"players.uid": uid, "players": {"$size": 2}, "status": "finished", "team_mode": {"$ne": True}, **({"exam": exam} if exam else {})}
    docs = await db["rf_duels"].find(q, {"_id": 0, "id": 1, "players.uid": 1, "winner": 1, "finished_ts": 1, "picks": 1, "label": 1}).sort("finished_ts", -1).limit(300).to_list(300)
    runs: dict = {}
    for d in docs:  # newest first: count the losses in a row against each friend
        them = next((x["uid"] for x in d["players"] if x["uid"] != uid), None)
        run = runs.setdefault(them, {"n": 0, "last": None, "open": True}) if them in fids else None
        if not run or not run["open"] or d.get("winner") not in (uid, them):
            continue
        if d["winner"] == uid:
            run["open"] = False  # Badla taken
            continue
        run["n"] += 1
        run["last"] = run["last"] or d
        run["open"] = run["n"] < BADLA_MAX
    owed = sorted(((t, x) for t, x in runs.items() if 0 < x["n"] < BADLA_MAX), key=lambda tx: -tx[1]["last"]["finished_ts"])[:12]
    profs = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": [t for t, _ in owed]}}).to_list(len(owed) or 1)}
    now = time.time()
    return {"max": BADLA_MAX, "items": [card(profs.get(t) or {"uid": t}, now) | {
        "streak": x["n"], "left": BADLA_MAX - x["n"], "match_id": x["last"]["id"], "picks": x["last"].get("picks") or [], "label": x["last"].get("label") or "Mixed",
        "lost_at": datetime.fromtimestamp(x["last"]["finished_ts"], timezone.utc).isoformat()} for t, x in owed]}


@router.get("/friends/code")
async def my_code(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    return {"code": await friend_code_of(await account_uid(authorization, x_guest_id))}


@router.get("/friends/code/{code}")
async def preview(code: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    p = await by_code(uid, code)
    return card(p) | {"is_me": p["uid"] == uid, "friend": await are_friends(uid, p["uid"])}


@router.post("/friends")
async def add_friend(body: CodeIn, request: Request, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """A Friend Code makes both players friends at once: whoever shares their code agrees to it (REQ-311)."""
    uid = await account_uid(authorization, x_guest_id)
    await social_cap(uid, request)
    p = await by_code(uid, body.code)
    them = p["uid"]
    if them == uid:
        raise HTTPException(400, "That's your own code! Share it with a friend.")
    db = get_db()
    if await blocked_between(uid, them):  # Phase 144 REQ-14406: no friend requests either way while blocked
        raise HTTPException(403, "You can't add this player.")
    if not await are_friends(uid, them):
        for a in (uid, them):
            if await db["rf_friends"].count_documents({"uid": a}) >= MAX_FRIENDS:
                raise HTTPException(409, "Your friend list is full." if a == uid else "This player's friend list is full.")
    for a, b in ((uid, them), (them, uid)):
        try:
            await db["rf_friends"].insert_one({"uid": a, "fid": b, "ts": time.time()})
        except DuplicateKeyError:
            pass
    return {"friend": card(p)}


async def unfriend(a: str, b: str) -> None:
    """Ends a friendship both ways. The ended rows are kept (rf_friends_ended) so a finished league week is judged on the
    friends you had when it ended, whatever happens afterwards (Phase 21)."""
    db = get_db()
    q = {"$or": [{"uid": a, "fid": b}, {"uid": b, "fid": a}]}
    rows = await db["rf_friends"].find(q, {"_id": 0}).to_list(2)
    if rows:
        await db["rf_friends_ended"].insert_many([{**r, "ended_ts": time.time()} for r in rows])
    await db["rf_friends"].delete_many(q)


async def _remove(uid: str, pid: str) -> dict:
    p = await by_pid(pid)
    await unfriend(uid, p["uid"])
    return {"ok": True}


@router.delete("/friends/{pid}")
async def remove_friend(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    return await _remove(await account_uid(authorization, x_guest_id), pid)


@router.post("/friends/{pid}/remove")
async def remove_friend_post(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    return await _remove(await account_uid(authorization, x_guest_id), pid)


@router.post("/blocks")
async def block(body: TargetIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    p = await by_pid(body.pid)
    them = p["uid"]
    if them == uid:
        raise HTTPException(400, "That's you!")
    db = get_db()
    await db["rf_blocks"].update_one({"uid": uid, "bid": them}, {"$set": {"ts": time.time()}}, upsert=True)
    await unfriend(uid, them)
    for host, guest in ((uid, them), (them, uid)):  # open invitations between the two close quietly
        await db["rf_challenges"].update_many({"from_uid": host, "status": "open", "invites": {"$elemMatch": {"uid": guest, "status": {"$in": ["sent", "seen"]}}}},
                                              {"$set": {"invites.$.status": "declined"}})
    return {"ok": True}


@router.delete("/blocks/{pid}")
async def unblock(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    p = await by_pid(pid)
    await get_db()["rf_blocks"].delete_one({"uid": uid, "bid": p["uid"]})
    return {"ok": True}


async def ensure_indexes(db) -> None:
    await db["rf_friends"].create_index([("uid", 1), ("fid", 1)], unique=True)
    await db["rf_blocks"].create_index([("uid", 1), ("bid", 1)], unique=True)
    await db["rf_profiles"].create_index("pid")
    await db["rf_profiles"].create_index("friend_code", unique=True, partialFilterExpression={"friend_code": {"$type": "string"}})
