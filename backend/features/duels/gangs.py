"""Phase 16 gangs (the old app's gangs.py rules and copy): a named group with one of 8 emblems. "Gang · friends" holds
20, "Batch · class" 200; 10 gangs per player; leader-only edits; invite link + code; Gang War record W/L/T."""
import re
import secrets
import time
import uuid
from collections import Counter
from datetime import datetime, timezone
from typing import List, Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.duels.social import account_uid, social_cap, blocked_between, by_pid, card, profile

router = APIRouter(prefix="/rf/gangs", tags=["gangs"])

EMBLEMS = ("lion", "eagle", "thunder", "crown", "shield", "dragon", "wolf", "rocket")
MAX_MEMBERS, MAX_GANGS, BATCH_MEMBERS = 20, 10, 200
LIVE = {"closed": {"$ne": True}}
# Wit Cards' own blocklist: English abuse plus common Hindi / Hinglish abuse written in Latin letters. Names are checked
# with spaces and symbols removed and look-alike digits mapped (0→o, 1→i, 3→e, 4→a, 5→s, 7→t, @→a, $→s, !→i).
BLOCKLIST = (  # blocked when a word (or the name with spaces/symbols removed) starts with one of these
    "fuck", "fuk", "shit", "bitch", "biatch", "asshole", "bastard", "pussy", "slut", "whore", "cunt", "nigg", "rapist", "porn", "boob", "penis", "vagina",
    "nazi", "hitler", "suicide", "terror", "wank", "retard",
    "chutiya", "chutia", "chootiya", "chootia", "bhosdi", "bhosad", "bhosda", "madarchod", "maderchod", "madarchod", "mdrchod", "mdarchod", "behenchod",
    "bhenchod", "bhanchod", "benchod", "bhnchod", "gandu", "gaand", "lauda", "lavda", "lowda", "randi", "rundi", "harami", "haramkhor", "kamina", "kutiya",
    "chodu", "jhaat", "jhant", "tatti", "bakchod", "lodu", "chinal", "hijra", "chakka", "bsdk", "bhadwa", "bhadwe",
)
SHORT = ("mc", "bc", "bkl", "bsdk", "gand", "sex", "sexy", "kill", "chut", "choot", "arse", "dick", "fag", "cock", "rape", "isis", "jerk", "tits", "chod",
         "loda", "lund", "kutta", "kutte", "kutti", "saala", "saali", "sala", "ass", "mf", "wtf", "stfu", "suar", "suwar")  # only as a whole word, so "Mechanics" stays fine
LOOKALIKE = str.maketrans("013456789@$!|", "oieasbtbgasii")  # 0→o 1→i 3→e 4→a 5→s 6→b(b/g) 7→t 8→b 9→g @→a $→s !→i |→i
MASKS = "*_-.#%?+~^"  # a masked letter ("F*ck", "Ch_tiya") or a separator ("f.u.c.k")


def _canon(text: str) -> str:
    """Spelling tricks to plain letters: ph→f, ck→k, v→u, look-alike digits and symbols."""
    return text.lower().translate(LOOKALIKE).replace("ph", "f").replace("ck", "k").replace("v", "u")


def _collapse(word: str) -> str:
    return re.sub(r"([a-z])\1+", r"\1", word)  # "fuuuck" → "fuk" (terms are never collapsed, so "nigg" never hits "Night")


def _pattern(term: str, whole: bool):
    body = "".join(f"[{c}?]" for c in _canon(term))  # each letter may also be masked
    return re.compile(f"^{body}$" if whole else f"^{body}")


PREFIX = [_pattern(t, False) for t in BLOCKLIST]
WHOLE = [_pattern(t, True) for t in SHORT]


CLEAN_WORDS = {"shiitake", "shitake"}  # real words a prefix rule would catch


def _bad(word: str) -> bool:
    if not word.strip("?") or _collapse(_canon(word)) in CLEAN_WORDS or word in CLEAN_WORDS:
        return False
    return any(any(p.match(w) for p in PREFIX) or any(p.match(w) for p in WHOLE) or bool(re.search(r"ch[o?]d$", w)) for w in {word, _canon(word), _collapse(_canon(word))})


def _words(text: str) -> set:
    words = re.findall(r"[a-z?]+", re.sub(r"[^a-z?]+", " ", text))
    runs, cur = [], ""
    for w in words:  # "M.C. Squad" / "F U C K": single letters read together
        if len(w) == 1:
            cur += w
        else:
            if cur:
                runs.append(cur)
            cur = ""
    if cur:
        runs.append(cur)
    return set(words) | set(runs) | {"".join(words)}


def clean_name(raw) -> str:
    name = re.sub(r"\s+", " ", str(raw or "")).strip()
    if not 2 <= len(name) <= 20:
        raise HTTPException(400, "Gang names are 2 to 20 characters.")
    base = _canon(name)
    masked = re.sub(f"[{re.escape(MASKS)}]", "?", base)  # "f?k" for "F*ck"
    joined = _canon(re.sub(f"[{re.escape(MASKS)}]", "", name))  # "fuk" for "f.u.c.k"
    if any(_bad(w) for w in _words(masked) | _words(joined)):
        raise HTTPException(400, "Please pick a different gang name.")
    return name


def record_of(g: dict) -> dict:
    return {"wins": int(g.get("wins", 0)), "losses": int(g.get("losses", 0)), "ties": int(g.get("ties", 0))}


def cap_of(g: dict) -> int:
    return BATCH_MEMBERS if g.get("kind") == "batch" else MAX_MEMBERS


def tag(g: dict) -> dict:
    return {k: g[k] for k in ("id", "name", "emblem")}


class GangCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=40)
    emblem: str = Field(max_length=12)
    kind: Literal["gang", "batch"] = "gang"
    pids: List[str] = Field(default_factory=list, max_length=MAX_MEMBERS - 1)


class GangEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Optional[str] = Field(default=None, max_length=40)
    emblem: Optional[str] = Field(default=None, max_length=12)


class Members(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pids: List[str] = Field(min_length=1, max_length=MAX_MEMBERS - 1)


class Report(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(default="", max_length=200)


class Join(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=8, max_length=8)


def emblem_of(raw):
    if raw not in EMBLEMS:
        raise HTTPException(400, "Pick one of the gang emblems.")
    return raw


async def member_gang(gid: str, uid: str, leader: bool = False) -> dict:
    g = await get_db()["rf_gangs"].find_one({"id": gid, "members.uid": uid, **LIVE}, {"_id": 0})
    if not g:
        raise HTTPException(404, "Gang not found.")
    if leader and g["leader_uid"] != uid:
        raise HTTPException(403, "Only the gang leader can do this.")
    return g


async def add(g: dict, uid: str, pids: list) -> dict:
    """Any member adds their own friends straight in; the rest are skipped with a reason (REQ-354)."""
    db = get_db()
    targets = list(dict.fromkeys([(await by_pid(pid))["uid"] for pid in pids]))
    friends = {f["fid"] for f in await db["rf_friends"].find({"uid": uid, "fid": {"$in": targets}}, {"_id": 0, "fid": 1}).to_list(len(targets) or 1)}
    have, cap = {m["uid"] for m in g["members"]}, cap_of(g)
    added, skipped = 0, []
    for t in targets:
        if t in have:
            continue
        reason = ("Not in your friends" if t not in friends or await blocked_between(uid, t) else "Gang is full" if len(have) >= cap
                  else "Already in 10 gangs" if await db["rf_gangs"].count_documents({"members.uid": t, **LIVE}) >= MAX_GANGS else "")
        if reason:
            skipped.append(reason)
            continue
        res = await db["rf_gangs"].update_one({"id": g["id"], "members.uid": {"$ne": t}, f"members.{cap - 1}": {"$exists": False}},
                                              {"$push": {"members": {"uid": t, "ts": time.time(), "by": uid}}})
        if res.modified_count:
            have.add(t)
            added += 1
        else:
            skipped.append("Gang is full")
    return {"added": added, "skipped": skipped}


@router.get("")
async def mine(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    gangs = await db["rf_gangs"].find({"members.uid": uid, **LIVE}, {"_id": 0}).sort("created_ts", 1).to_list(MAX_GANGS)
    uids = list({m["uid"] for g in gangs for m in g["members"]})
    profs = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": uids}}, {"uid": 1, "seen_ts": 1}).to_list(len(uids) or 1)}
    return {"items": [{"id": g["id"], "name": g["name"], "emblem": g["emblem"], "kind": g.get("kind", "gang"), "members": len(g["members"]), "leader": g["leader_uid"] == uid,
                       "online": sum(card(profs[m["uid"]])["online"] for m in g["members"] if m["uid"] in profs and m["uid"] != uid), **record_of(g)} for g in gangs]}


@router.post("")
async def create(body: GangCreate, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    name, emblem = clean_name(body.name), emblem_of(body.emblem)
    db = get_db()
    if await db["rf_gangs"].count_documents({"members.uid": uid, **LIVE}) >= MAX_GANGS:
        raise HTTPException(409, "You're already in 10 gangs. Leave one to start another.")
    await profile(uid)
    g = {"id": "G" + uuid.uuid4().hex[:10].upper(), "name": name, "emblem": emblem, "kind": body.kind, "leader_uid": uid, "created_ts": time.time(), "closed": False,
         "invite_code": secrets.token_hex(4).upper(), "members": [{"uid": uid, "ts": time.time(), "by": uid}]}
    await db["rf_gangs"].insert_one(dict(g))
    result = await add(g, uid, body.pids) if body.pids else {"added": 0, "skipped": []}
    return {"id": g["id"], **result}


@router.get("/search")
async def search(q: str = Query(min_length=2, max_length=40), authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Find a rival gang for a Gang War by its name or its gang code."""
    uid = await account_uid(authorization, x_guest_id)
    term = q.strip()
    query = {"id": term.upper()} if re.fullmatch(r"[Gg][0-9A-Fa-f]{10}", term) else {"name": {"$regex": re.escape(term), "$options": "i"}}
    rows = await get_db()["rf_gangs"].find({**query, **LIVE, "members.uid": {"$ne": uid}}, {"_id": 0}).limit(20).to_list(20)
    return {"items": [{"id": g["id"], "name": g["name"], "emblem": g["emblem"], "kind": g.get("kind", "gang"), "members": len(g["members"]), **record_of(g)} for g in rows]}


@router.get("/{gid}")
async def detail(gid: str, code: Optional[str] = Query(default=None, max_length=8), authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    db = get_db()
    g = await db["rf_gangs"].find_one({"id": gid, **LIVE}, {"_id": 0})
    inside = bool(g) and any(m["uid"] == uid for m in g["members"])
    if not g or not (inside or (code and code.upper() == g.get("invite_code"))):
        raise HTTPException(404, "This invite link no longer works. Ask for a new one." if code else "Gang not found.")
    if not inside:  # an invite link: a preview with one Join button, never the invite code or the members
        leader = await db["rf_profiles"].find_one({"uid": g["leader_uid"]}) or {"uid": g["leader_uid"]}
        return {"member": False, "id": g["id"], "name": g["name"], "emblem": g["emblem"], "kind": g.get("kind", "gang"), "size": len(g["members"]), "max": cap_of(g),
                "leader": card(leader)["name"], "record": record_of(g)}
    profs = {p["uid"]: p for p in await db["rf_profiles"].find({"uid": {"$in": [m["uid"] for m in g["members"]]}}).to_list(BATCH_MEMBERS)}
    members = [{**card(profs.get(m["uid"], {"uid": m["uid"]})), "leader": m["uid"] == g["leader_uid"], "you": m["uid"] == uid, "seen_ts": profs.get(m["uid"], {}).get("seen_ts") or 0}
               for m in g["members"]]
    members.sort(key=lambda m: (not m["you"], not m["online"], -m["seen_ts"]))
    duels = await db["rf_duels"].find({"status": "finished", "$or": [{"teams.a.id": gid}, {"teams.b.id": gid}]},
                                      {"_id": 0, "id": 1, "label": 1, "winner": 1, "finished_ts": 1, "teams": 1, "team_scores": 1, "players.uid": 1, "players.team": 1, "picks": 1}
                                      ).sort("finished_ts", -1).limit(200).to_list(200)
    wins, played, recent = Counter(), Counter(), []
    for d in duels:
        side = "a" if d["teams"]["a"]["id"] == gid else "b"
        other = "b" if side == "a" else "a"
        for p in d["players"]:
            if p.get("team") == side and p["uid"] in profs:
                played[p["uid"]] += 1
                wins[p["uid"]] += d.get("winner") == "team:" + side
        if len(recent) < 5:
            ts = d.get("team_scores") or {}
            recent.append({"id": d["id"], "label": d.get("label"), "rival": d["teams"][other]["name"], "emblem": d["teams"][other]["emblem"],
                           "us": ts.get(side, {}).get("score", 0), "them": ts.get(other, {}).get("score", 0),
                           "result": "won" if d.get("winner") == "team:" + side else "tie" if d.get("winner") == "tie" else "lost",
                           "finished_at": datetime.fromtimestamp(d["finished_ts"], timezone.utc).isoformat()})
            # Phase 25: the same row in the field names the arena's gang page reads (read only).
            picks = d.get("picks") or []
            recent[-1].update({"battle": {"won": recent[-1]["result"] == "won", "us": recent[-1]["us"], "them": recent[-1]["them"], "rival": recent[-1]["rival"]},
                               "subject": picks[0].get("subject") if picks and len({x.get("subject") for x in picks}) == 1 else "Mixed", "chapter": d.get("label"),
                               "you_played": any(p["uid"] == uid for p in d["players"])})
    by_uid = {m["uid"]: next(x for x in members if x["pid"] == card(profs.get(m["uid"], {"uid": m["uid"]}))["pid"]) for m in g["members"]}
    board = sorted(({"pid": by_uid[u]["pid"], "name": by_uid[u]["name"], "you": by_uid[u]["you"], "wins": wins[u], "played": played[u]} for u in by_uid if played[u]),
                   key=lambda r: (-r["wins"], -r["played"]))
    for m in members:
        m.pop("seen_ts", None)
    return {"member": True, "id": g["id"], "name": g["name"], "emblem": g["emblem"], "kind": g.get("kind", "gang"), "is_leader": g["leader_uid"] == uid, "max": cap_of(g),
            "members": members, "online": sum(m["online"] and not m["you"] for m in members), "record": record_of(g), "invite_code": g["invite_code"],
            "board": board[:10], "recent": recent}


@router.post("/{gid}/join")
async def join(gid: str, body: Join, request: Request, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await social_cap(uid, request)  # Phase 37a: gang joins share the social budget
    db = get_db()
    g = await db["rf_gangs"].find_one({"id": gid, "invite_code": body.code.upper(), **LIVE})
    if not g:
        raise HTTPException(404, "This invite link no longer works. Ask for a new one.")
    if any(m["uid"] == uid for m in g["members"]):
        return {"ok": True}
    if await blocked_between(uid, g["leader_uid"]):
        raise HTTPException(403, "You can't join this gang.")
    if g.get("kind") != "batch" and not await db["rf_friends"].find_one({"uid": uid, "fid": {"$in": [m["uid"] for m in g["members"]]}}, {"_id": 1}):
        raise HTTPException(403, "Become friends with a member first: enter their Friend Code in Gang & Friends.")
    if len(g["members"]) >= cap_of(g):
        raise HTTPException(409, "This gang is full.")
    if await db["rf_gangs"].count_documents({"members.uid": uid, **LIVE}) >= MAX_GANGS:
        raise HTTPException(409, "You're already in 10 gangs. Leave one to join another.")
    await profile(uid)
    res = await db["rf_gangs"].update_one({"id": gid, "members.uid": {"$ne": uid}, f"members.{cap_of(g) - 1}": {"$exists": False}},
                                          {"$push": {"members": {"uid": uid, "ts": time.time(), "by": uid}}})
    if not res.modified_count:
        raise HTTPException(409, "This gang is full.")
    return {"ok": True}


@router.patch("/{gid}")
async def edit(gid: str, body: GangEdit, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await member_gang(gid, uid, leader=True)
    fields = {**({"name": clean_name(body.name)} if body.name is not None else {}), **({"emblem": emblem_of(body.emblem)} if body.emblem is not None else {})}
    if fields:
        await get_db()["rf_gangs"].update_one({"id": gid}, {"$set": fields})
    return {"ok": True}


@router.post("/{gid}/new-link")
async def new_link(gid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """The leader replaces the invite code: every old link stops working."""
    uid = await account_uid(authorization, x_guest_id)
    await member_gang(gid, uid, leader=True)
    code = secrets.token_hex(4).upper()
    await get_db()["rf_gangs"].update_one({"id": gid}, {"$set": {"invite_code": code}})
    return {"invite_code": code}


@router.delete("/{gid}")
async def close(gid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await member_gang(gid, uid, leader=True)
    await get_db()["rf_gangs"].update_one({"id": gid}, {"$set": {"closed": True}})
    await get_db()["rf_challenges"].update_many({"$or": [{"teams.a.id": gid}, {"teams.b.id": gid}], "status": "open"}, {"$set": {"status": "cancelled"}})
    return {"ok": True}


@router.post("/{gid}/members")
async def add_members(gid: str, body: Members, request: Request, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await social_cap(uid, request)  # Phase 37a: gang invites share the social budget
    return await add(await member_gang(gid, uid), uid, body.pids)


@router.delete("/{gid}/members/{pid}")
async def remove_member(gid: str, pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    await member_gang(gid, uid, leader=True)
    them = (await by_pid(pid))["uid"]
    if them == uid:
        raise HTTPException(400, "Use Leave to step out of your own gang.")
    await get_db()["rf_gangs"].update_one({"id": gid}, {"$pull": {"members": {"uid": them}}})
    return {"ok": True}


@router.post("/{gid}/members/{pid}/remove")
async def remove_member_post(gid: str, pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    return await remove_member(gid, pid, authorization, x_guest_id)


@router.post("/{gid}/leave")
async def leave(gid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """REQ-358: the longest-standing member takes over; the last one out closes the gang."""
    uid = await account_uid(authorization, x_guest_id)
    g = await member_gang(gid, uid)
    rest = sorted((m for m in g["members"] if m["uid"] != uid), key=lambda m: m["ts"])
    update: dict = {"$pull": {"members": {"uid": uid}}}
    if not rest:
        update["$set"] = {"closed": True}
    elif g["leader_uid"] == uid:
        update["$set"] = {"leader_uid": rest[0]["uid"]}
    await get_db()["rf_gangs"].update_one({"id": gid}, update)
    return {"ok": True, "closed": not rest, "leader": None if not rest or g["leader_uid"] != uid else card(await get_db()["rf_profiles"].find_one({"uid": rest[0]["uid"]}) or {"uid": rest[0]["uid"]})["name"]}


@router.post("/{gid}/report")
async def report(gid: str, body: Report, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await account_uid(authorization, x_guest_id)
    g = await member_gang(gid, uid)
    await get_db()["rf_gang_reports"].update_one({"gang_id": gid, "uid": uid}, {"$set": {"name": g["name"], "reason": body.reason.strip(), "ts": time.time()}}, upsert=True)
    return {"ok": True}


async def battle_sides(uid: str, mine_id: str, rival_id: str) -> tuple:
    """Both gangs of a Gang War and who is invited to which side: up to 4 more of mine, up to 5 of theirs (REQ-365)."""
    db = get_db()
    mine = await db["rf_gangs"].find_one({"id": mine_id, "members.uid": uid, **LIVE})
    rival = await db["rf_gangs"].find_one({"id": str(rival_id).upper(), **LIVE})
    if not mine or not rival or mine["id"] == rival["id"]:
        raise HTTPException(404, "Gang not found.")

    async def active(uids):
        profs = {p["uid"]: p.get("seen_ts") or 0 for p in await db["rf_profiles"].find({"uid": {"$in": uids}}, {"uid": 1, "seen_ts": 1}).to_list(len(uids) or 1)}
        return [u for u in sorted(uids, key=lambda u: -profs.get(u, 0)) if not await blocked_between(uid, u)]
    ours = (await active([m["uid"] for m in mine["members"] if m["uid"] != uid]))[:4]
    theirs = [u for u in await active([m["uid"] for m in rival["members"] if m["uid"] != uid]) if u not in ours][:5]
    if not theirs:
        raise HTTPException(400, "That gang has nobody to battle yet.")
    return {"a": tag(mine), "b": tag(rival)}, {**{u: "a" for u in ours}, **{u: "b" for u in theirs}}


async def record_war(d: dict) -> None:
    """Both gangs' W/L/T, once: called only by the request that flipped the war to finished (REQ-368)."""
    db = get_db()
    w = d.get("winner")
    for side, other in (("a", "b"), ("b", "a")):
        field = "ties" if w == "tie" else "wins" if w == "team:" + side else "losses"
        await db["rf_gangs"].update_one({"id": d["teams"][side]["id"]}, {"$inc": {field: 1}})


async def ensure_indexes(db) -> None:
    await db["rf_gangs"].create_index("id", unique=True)
    await db["rf_gangs"].create_index([("members.uid", 1), ("closed", 1)])
    await db["rf_gangs"].create_index("name")
