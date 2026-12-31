"""Phase 96a (Match W7, REQ-96xx backend): live 1v1 Match duels. Both players play the SAME server-made rules-2.0.0 round (one RoundConfig per
duel, pinned to its content hash). Every result is a server replay of the player's own log; progress messages are display-only.
Writes only match_duels / match_duel_inbox. Friends, blocks and spectating read Rapid Fire's shared social graph through identity.py.
No rewards, XP, rank, streak or trophies. Reachable only when the exam's portal flag is on, or with DEV_ROUTES=1 (preview / tests).

Timeline: start_at (server) -> limit (29 + L s) + 5 time-outs x 15 s + 10 s grace = ends_at. Settles when both seats have a result, or at
ends_at (lazily on read / WS / any duel call, plus the light sweep each request runs at most every 5 s).
Checkpoints: the client posts its verified-so-far log prefix every <= 5 s while playing and on reconnect (the server takes at most one per
2 s). A seat with no finish is scored from its last checkpoint, else 0."""
import asyncio
import hashlib
import json
import os
import secrets
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Header, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from core.db import get_db
from features.colleges import mode
from features.match import identity
from features.match.duels import bot
from features.match.engine.core import cap_for, content_ceiling, level_window
from features.match.engine.v1 import MatchError
from features.match.engine.v2 import MIN_DELTA_MS, TIMEOUT_EXTEND_MS, make_round_config, replay_round
from features.match.store import CHAPTERS, PACKS, SESSIONS

router = APIRouter(prefix="/duels", tags=["match-v1-duels"])
DUELS, INBOX = "match_duels", "match_duel_inbox"
INVITE_TTL, GRACE_S, WALL_SLACK_MS = timedelta(minutes=30), 10, 2000
COUNTDOWN_LEAD_S = 3  # start_at = join time + 3 s (the shared countdown); the wall check and the bot timeline run from start_at
PROGRESS_MIN_S, CHECKPOINT_MIN_S, WATCH_CAP, WATCH_TTL_S, LEVEL_SPAN = 0.5, 2.0, 100, 30, 10
_prog_ts: dict = {}  # (duel_id, seat) -> last accepted progress (in-memory, so a burst can't race the DB write)
push_lat_ms = __import__("collections").deque(maxlen=1000)  # server-side snapshot receipt -> WS send
CODE_ABC = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
RIVAL = "practice rival"
ERR = lambda code, msg: {"error": {"code": code, "message": msg}}  # noqa: E731
_watch: dict = {}   # duel_id -> {viewer uid: last seen}
_sockets: dict = {}  # duel_id -> {websocket: (player_id | None, uid)}
_swept = [0.0]


def bot_wait_s() -> float:
    """20 s; DEV_ROUTES only: MATCH_DUEL_BOT_WAIT_S shortens it for testers (documented in /app/memory/test_credentials.md)"""
    return float(os.environ.get("MATCH_DUEL_BOT_WAIT_S", 20)) if mode.dev_routes() else 20.0


def now() -> datetime:
    return datetime.now(timezone.utc)


def _utc(d):
    return d if d is None or d.tzinfo else d.replace(tzinfo=timezone.utc)


def err(status, code, msg):
    return JSONResponse(ERR(code, msg), status_code=status)


def _h(*parts) -> int:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def config_hash(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


async def _who(authorization, guest):
    try:
        return await identity.player(authorization, guest)
    except identity.NoPlayer:
        return None


async def _gate(exam: str) -> bool:
    if mode.dev_routes():
        return True
    from features.match.portal import portal_flags
    return bool((await portal_flags(get_db())).get(exam))


# ---------------------------------------------------------------------------------------------------------------- the round
async def _scope(ids: list):
    """chapter rows + merged content for a scope, exactly as a solo v2 start builds it"""
    from features.match import multi
    from features.match.portal import neet_hidden
    db = get_db()
    chs = []
    for cid in ids:
        ch = await db[CHAPTERS].find_one({"chapter_id": cid, "set_count": {"$gt": 0}}, {"_id": 0})
        from features.match.portal import neet_soon
        if not ch or (ch.get("exam") == "NEET" and await neet_hidden()) or neet_soon(ch):  # P134 portal; P139 under 9 live = Coming soon
            return None
        chs.append(ch)
    packs = [{"chapter": c["chapter_id"], "content_hash": c["content_hash"], "sets": (await db[PACKS].find_one({"content_hash": c["content_hash"]}, {"_id": 0, "sets": 1}))["sets"]}
             for c in chs]
    if len(packs) == 1:
        return chs, packs[0]["sets"], {"content_hash": chs[0]["content_hash"]}
    ex = multi.exclusions(packs)
    return chs, multi.merged(packs, ex), {"content_hash": multi.combined_hash(packs, ex), "chapter_ids": ids, "excluded_set_ids": ex}


async def _content(d: dict) -> list:
    from features.match import multi
    db = get_db()
    packs = [{"chapter": c, "sets": (await db[PACKS].find_one({"content_hash": h}, {"_id": 0, "sets": 1}))["sets"]} for c, h in d["content_hashes"].items()]
    return multi.merged(packs, d["config"].get("excluded_set_ids") or []) if len(packs) > 1 else packs[0]["sets"]


async def _clamped(ids: list, level: int) -> int:
    """the level make_round will actually use: 1..100, capped by every chapter's content ceiling"""
    rows = await get_db()[CHAPTERS].find({"chapter_id": {"$in": ids}}, {"_id": 0, "content_ceiling": 1}).to_list(10)
    return max(1, min(100, int(level), *[int(c.get("content_ceiling") or 100) for c in rows]))


async def make_round(duel_id: str, ids: list, level: int):
    """ONE RoundConfig per duel: a fresh deck by the server rotation keyed on the duel id (a rematch is a new id -> a new deck)."""
    from features.match.rounds import rotate
    sc = await _scope(ids)
    if not sc:
        return None
    chs, content, extra = sc
    from features.match import learning
    content = await learning.dealable(content, get_db())  # phase 98a: paused sets are never dealt (duels, rooms, cups, Cup Night all come here)
    level = max(1, min(100, int(level), *[int(c.get("content_ceiling") or 100) for c in chs]))
    cap = cap_for(level)
    window = sorted(x["set_id"] for x in level_window(content, min(level, content_ceiling(content)), cap)["sets"]) if content else []
    key = ",".join(ids)
    from features.match.conflicts import conflict_map
    from features.match.rounds import rich_ids, spare_ids
    spare = spare_ids(content, window, level) if content else []
    cmap = await conflict_map(window + spare, get_db())  # phase 99 (W10): conflict pairs never share a round
    deck = rotate(window, cap, {}, duel_id, key, level, 0, cmap, (), spare if cmap else (), rich_ids(content, window, cap, ids))
    cfg = make_round_config(_h(duel_id, key, level), level, ids[0], deck, 0, content_hash=extra["content_hash"],
                            chapter_ids=extra.get("chapter_ids"), excluded_set_ids=extra.get("excluded_set_ids"))
    return {"config": cfg, "config_hash": config_hash(cfg), "content_hashes": {c["chapter_id"]: c["content_hash"] for c in chs}}


async def remembered(pid: str, key: str):
    """the player's level for a scope: their last finished timed round's next level"""
    r = await get_db()[SESSIONS].find_one({"player_id": pid, "chapter_key": key, "status": "finished", "config.rules_version": {"$in": ["2.0.0", "3.0.0"]}},
                                          {"_id": 0, "config.level": 1, "verified.cleared": 1}, sort=[("finished_at", -1)])
    return None if not r else min(100, r["config"]["level"] + (1 if r["verified"]["cleared"] else 0))


def _timing(cfg: dict) -> dict:
    """stamped at join: start_at = join + COUNTDOWN_LEAD_S, so both clients count down to the same server instant (no client-side lead)"""
    start = now() + timedelta(seconds=COUNTDOWN_LEAD_S)
    return {"start_at": start, "ends_at": start + timedelta(seconds=cfg["time_limit_s"] + cfg["lives"] * TIMEOUT_EXTEND_MS / 1000 + GRACE_S)}


def _seat(who, name, level, is_bot=False) -> dict:
    return {"player_id": who["player_id"] if who else None, "uid": who["uid"] if who else None, "name": name, "bot": is_bot, "level": level,
            "joined_at": now(), "progress": None, "progress_ts": 0.0, "checkpoint": None, "checkpoint_ts": 0.0, "finish": None, "forfeit": False}


async def _name(uid) -> str:
    return ((await identity.names([uid])).get(uid) or {}).get("name") or "Player"


# ---------------------------------------------------------------------------------------------------------------- verification
def _check(d: dict, log: dict, prefix: bool):
    from features.match.rounds import max_entries
    if not isinstance(log, dict) or log.get("config") != d["config"] or config_hash(log["config"]) != d["config_hash"]:
        return ("config_mismatch", "the log's config is not this duel's round")
    if not isinstance(log.get("moves"), str):
        return ("bad_moves", "moves must be a string of entries (U D L R Z H)")
    if len(log["moves"]) > max_entries(d["config"]):
        return ("log_too_long", f"at most {max_entries(d['config'])} entries")
    ms, tail = log.get("ms"), 0 if prefix else log.get("tail_ms")
    if not isinstance(ms, list) or not isinstance(tail, int) or any(not isinstance(m, int) or m < MIN_DELTA_MS for m in ms) or tail < 0:
        return ("bad_timer", f"ms must be integer deltas >= {MIN_DELTA_MS} ms")
    wall = (now() - _utc(d["start_at"])).total_seconds() * 1000
    if sum(ms) + tail > wall + WALL_SLACK_MS:
        return ("bad_timer", f"the log's clock ({sum(ms) + tail} ms) is longer than the time since the duel started ({int(wall)} ms)")
    return None


def _verify(log: dict, content: list, prefix: bool) -> dict:
    lg = dict(log, tail_ms=0) if prefix else log
    r, _, tos = replay_round(lg, content, keep_events=False)
    s = bot.summary(r)
    if prefix and not s["cleared"]:
        s["over"] = s["over"] if s["over"] in ("lives", "full") else None
    return dict(s, entries=len(log["moves"]), ms_total=sum(log["ms"]) + (0 if prefix else log["tail_ms"]))


ZERO = {"score": 0, "stars": 0, "cleared": False, "elapsed_ms": 10 ** 9, "lives_left": 0, "moves": 0}


def _result_of(seat: dict, at: datetime, start: datetime) -> dict:
    if seat["bot"]:
        b = seat["finish"]
        return b if b and (at - start).total_seconds() * 1000 >= b["elapsed_ms"] else None
    return seat["finish"]


async def settle(d: dict, force: bool = False) -> dict:
    """lazy settlement: both results in (bot results count once their time on the server timeline has passed), a forfeit, or ends_at"""
    if d["status"] != "live":
        return d
    t, start = now(), _utc(d["start_at"])
    seats = d["seats"]
    forfeit = [i for i, s in enumerate(seats) if s["forfeit"]]
    res = [_result_of(s, t, start) for s in seats]
    if not forfeit and not (all(res) or t >= _utc(d["ends_at"]) or force):
        return d
    final = [r or (s["checkpoint"] if not s["bot"] else s["finish"]) or ZERO for r, s in zip(res, seats)]
    if forfeit:
        win, reason = 1 - forfeit[0], "forfeit"
    else:
        b = bot.beats(final[0], final[1])
        win = None if b is None else (0 if b else 1)
        reason = next((k for k in ("cleared", "score", "stars", "elapsed_ms") if final[0][k] != final[1][k]), "tie")
    result = {"winner_seat": win, "reason": reason, "settled_at": t,
              "seats": [{"score": f["score"], "stars": f["stars"], "cleared": f["cleared"], "elapsed_ms": f["elapsed_ms"] if f["elapsed_ms"] < 10 ** 9 else None,
                         "from": "forfeit" if s["forfeit"] else "finish" if r else "checkpoint" if s.get("checkpoint") and not s["bot"] else "bot" if s["bot"] else "none"}
                        for f, s, r in zip(final, seats, res)]}
    got = await get_db()[DUELS].find_one_and_update({"duel_id": d["duel_id"], "status": "live"}, {"$set": {"status": "settled", "result": result}},
                                                   projection={"_id": 0}, return_document=True)
    if got:  # phase 97a: only the request that flipped live -> settled pays, once per human seat
        if got.get("cup_id"):  # phase 97c: a Match cup's duel pays nothing itself; it advances the bracket (Match's own hook, not RF's duels.HOOKS)
            from features.match.duels import cups as match_cups
            await match_cups.on_duel_settled(got)
        else:
            got = await _pay(got, final)
    d = got or await get_db()[DUELS].find_one({"duel_id": d["duel_id"]}, {"_id": 0})
    asyncio.ensure_future(push(d))
    return d


async def _pay(d: dict, final: list) -> dict:
    from features.match import rewards
    exam = (await get_db()[CHAPTERS].find_one({"chapter_id": d["chapter_ids"][0]}, {"_id": 0, "exam": 1}) or {}).get("exam")
    out = {}
    for i, s in enumerate(d["seats"]):
        if s["bot"] or not s.get("uid"):
            continue
        op = d["seats"][1 - i]
        out[str(i)] = await rewards.award_match(get_db(), s["uid"], f"match:duel:{d['duel_id']}", "rival" if op["bot"] else "duel", exam,
                                                None if final[i] is ZERO else final[i], won=d["result"]["winner_seat"] == i,
                                                opponent=None if op["bot"] else op["player_id"], forfeit=s["forfeit"])
    await get_db()[DUELS].update_one({"duel_id": d["duel_id"]}, {"$set": {"result.rewards": out}})
    d["result"]["rewards"] = out
    return d


async def _bot_join(d: dict) -> dict:
    content = await _content(d)
    b = await asyncio.to_thread(bot.bot_round, d["config"], content, d["duel_id"])
    seat = _seat(None, RIVAL, d["config"]["level"], True)
    seat.update(finish=b["result"], timeline=b["timeline"], bot_moves=len(b["log"]["moves"]))
    t = _timing(d["config"])
    got = await get_db()[DUELS].find_one_and_update({"duel_id": d["duel_id"], "status": "waiting"}, {"$set": {"status": "live", "seats": [d["seats"][0], seat], **t}},
                                                   projection={"_id": 0}, return_document=True)
    return got or await get_db()[DUELS].find_one({"duel_id": d["duel_id"]}, {"_id": 0})


async def touch(d: dict) -> dict:
    """lazy timers on every read: the 20 s practice-rival join, invite expiry, settlement"""
    if d["status"] == "waiting" and d["kind"] == "quick" and (now() - _utc(d["created_at"])).total_seconds() >= bot_wait_s():
        d = await _bot_join(d)
        asyncio.ensure_future(push(d))
    elif d["status"] == "waiting" and d["kind"] in ("invite", "rematch") and now() >= _utc(d["code_expires_at"]):
        await get_db()[DUELS].update_one({"duel_id": d["duel_id"], "status": "waiting"}, {"$set": {"status": "expired"}})
        d = dict(d, status="expired")
    return await settle(d)


async def sweep():
    if time.time() - _swept[0] < 5:
        return
    _swept[0] = time.time()
    db = get_db()
    q = {"$or": [{"status": "live", "ends_at": {"$lte": now()}}, {"status": "waiting", "kind": "quick", "created_at": {"$lte": now() - timedelta(seconds=bot_wait_s())}}]}
    for d in await db[DUELS].find(q, {"_id": 0}).limit(50).to_list(50):
        await touch(d)


# ---------------------------------------------------------------------------------------------------------------- views
def _progress(s: dict, d: dict) -> dict | None:
    if s["bot"] and d.get("start_at"):
        t = (now() - _utc(d["start_at"])).total_seconds() * 1000
        row = next((x for x in reversed(s.get("timeline") or []) if x[0] <= t), None)
        return {"score": row[1], "tiles_left": row[2], "lives": row[3], "moves": row[4], "elapsed_ms": row[0]} if row else {"score": 0, "tiles_left": None, "lives": d["config"]["lives"], "moves": 0, "elapsed_ms": 0}
    return s.get("progress")


def view(d: dict, pid: str | None) -> dict:
    """masked: the opponent's name, display progress and (once settled) result - never its log, tiles, board or answers"""
    me = next((i for i, s in enumerate(d["seats"]) if s["player_id"] and s["player_id"] == pid), None)
    iso = lambda x: _utc(x).isoformat() if x else None  # noqa: E731
    seats = []
    for i, s in enumerate(d["seats"]):
        v = {"seat": i, "you": i == me, "name": s["name"], "bot": s["bot"], "label": RIVAL if s["bot"] else None, "finished": bool(s["finish"]) and (not s["bot"] or d["status"] == "settled" or _result_of(s, now(), _utc(d["start_at"])) is not None),
             "forfeit": s["forfeit"], "progress": _progress(s, d)}
        if i == me:
            v.update(checkpoint=s.get("checkpoint"), finish=s.get("finish"))
        seats.append(v)
    out = {"duel_id": d["duel_id"], "kind": d["kind"], "status": d["status"], "chapter_ids": d["chapter_ids"], "level": d.get("level"), "you_seat": me, "seats": seats,
           "code": d.get("code") if me == 0 and d["status"] == "waiting" else None, "code_expires_at": iso(d.get("code_expires_at")) if me == 0 else None,
           "start_at": iso(d.get("start_at")), "ends_at": iso(d.get("ends_at")), "server_now": now().isoformat(), "config_hash": d.get("config_hash"),
           "result": d.get("result") and {**{k: x for k, x in d["result"].items() if k != "rewards"}, "settled_at": iso(d["result"]["settled_at"]),
                                           "reward": (d["result"].get("rewards") or {}).get(str(me)) if me is not None else None}, "rematch_id": d.get("rematch_id")}
    if me is not None and d.get("config"):
        out["config"] = d["config"]  # your own round (the same config both seats play)
    return out


async def push(d: dict, t0: float | None = None):
    for ws, (pid, _uid) in list((_sockets.get(d["duel_id"]) or {}).items()):
        try:
            await ws.send_json({"t": "view", "duel": json.loads(json.dumps(view(d, pid), default=str))})
            if t0 is not None:
                push_lat_ms.append((time.perf_counter() - t0) * 1000)  # snapshot receipt -> this socket's send
        except Exception:
            _sockets.get(d["duel_id"], {}).pop(ws, None)


async def _load(did: str):
    d = await get_db()[DUELS].find_one({"duel_id": did}, {"_id": 0})
    return await touch(d) if d else None


def _mine(d: dict, pid: str):
    return next((i for i, s in enumerate(d["seats"]) if s["player_id"] == pid), None)


# ---------------------------------------------------------------------------------------------------------------- routes
class ScopeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chapter_ids: list[str] = Field(min_length=1, max_length=5)
    level: int = Field(ge=1, le=100, description="the player's current level for this scope (the server prefers its remembered level)")


class QuickIn(ScopeIn):
    rival: bool = Field(False, description="true: never pair with a waiting human; the practice rival joins at once (same deterministic bot, same config rules)")


class InviteIn(ScopeIn):
    friend_pid: Optional[str] = Field(None, max_length=20, description="a friend's public player id: drops an invite in their Match inbox")


class CodeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=6, max_length=6)


class LogIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    log: dict


class ProgressIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    score: int = Field(ge=0, le=100000)
    tiles_left: int = Field(ge=0, le=25)
    lives: int = Field(ge=0, le=5)
    moves: int = Field(ge=0, le=5000)
    elapsed_ms: int = Field(ge=0, le=400000)


A401 = {401: {"content": {"application/json": {"example": ERR("unauthorized", "sign in or open the app as a guest first")}}}}


async def _start(who, body: ScopeIn):
    ids = list(dict.fromkeys(body.chapter_ids))
    ch = await get_db()[CHAPTERS].find_one({"chapter_id": ids[0]}, {"_id": 0, "exam": 1})
    if not ch:
        return None, None, err(404, "unknown_chapter", "no Match content for this chapter")
    if not await _gate(ch["exam"]):
        return None, None, err(404, "not_available", "Match duels are not open for this exam yet")
    return ids, ",".join(ids), None


@router.post("/quick-match", summary="Claim a waiting duel (same scope, level within ±10) or open one; a practice rival joins after 20 s (or at once with rival: true)",
             responses=A401)
async def quick(body: QuickIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    ids, key, e = await _start(who, body)
    if e:
        return e
    await sweep()
    db = get_db()
    level = await remembered(who["player_id"], key) or body.level
    level = await _clamped(ids, level)  # pair on the round's level (after the content-ceiling clamp), never the requested one
    if body.rival:  # kind "rival": never in the quick pairing pool; the bot joins now
        did = "md_" + uuid.uuid4().hex
        rd = await make_round(did, ids, level)
        if not rd:
            return err(404, "unknown_chapter", "no Match content for this scope")
        d = {"duel_id": did, "kind": "rival", "status": "waiting", "scope_key": key, "chapter_ids": ids, "level": rd["config"]["level"], "created_at": now(),
             "seats": [_seat(who, await _name(who["uid"]), rd["config"]["level"])], **rd}
        await db[DUELS].insert_one(dict(d))
        d = await _bot_join(d)
        return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)), status_code=201)
    q = {"status": "waiting", "kind": "quick", "scope_key": key, "level": {"$gte": level - LEVEL_SPAN, "$lte": level + LEVEL_SPAN},
         "seats.0.player_id": {"$ne": who["player_id"]}, "created_at": {"$gt": now() - timedelta(seconds=bot_wait_s())}}
    for w in await db[DUELS].find(q, {"_id": 0}).sort("created_at", 1).limit(20).to_list(20):
        if await identity.blocked(w["seats"][0]["uid"], who["uid"]):
            continue
        seat = _seat(who, await _name(who["uid"]), level)
        got = await db[DUELS].find_one_and_update({"duel_id": w["duel_id"], "status": "waiting"},
                                                  {"$set": {"status": "live", "seats": [w["seats"][0], seat], **_timing(w["config"])}}, projection={"_id": 0}, return_document=True)
        if got:
            asyncio.ensure_future(push(got))
            return JSONResponse(json.loads(json.dumps(view(got, who["player_id"]), default=str)), status_code=200)
    did = "md_" + uuid.uuid4().hex
    rd = await make_round(did, ids, level)
    if not rd:
        return err(404, "unknown_chapter", "no Match content for this scope")
    d = {"duel_id": did, "kind": "quick", "status": "waiting", "scope_key": key, "chapter_ids": ids, "level": rd["config"]["level"], "created_at": now(),
         "seats": [_seat(who, await _name(who["uid"]), rd["config"]["level"])], **rd}
    await db[DUELS].insert_one(dict(d))
    return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)), status_code=201)


@router.post("/invite", status_code=201, summary="A 6-character code (30 min); with friend_pid, also an entry in that friend's Match inbox", responses=A401)
async def invite(body: InviteIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    ids, key, e = await _start(who, body)
    if e:
        return e
    fuid = None
    if body.friend_pid:
        fuid = await identity.uid_of_pid(body.friend_pid)
        if not fuid or fuid not in await identity.friends(who["uid"]) or await identity.blocked(who["uid"], fuid):
            return err(409, "cannot_invite", "You can't invite this player right now.")
    db = get_db()
    level = await remembered(who["player_id"], key) or body.level
    did, t = "md_" + uuid.uuid4().hex, now()
    d = {"duel_id": did, "kind": "invite", "status": "waiting", "scope_key": key, "chapter_ids": ids, "level": level, "created_at": t,
         "code": "".join(secrets.choice(CODE_ABC) for _ in range(6)), "code_expires_at": t + INVITE_TTL, "invited_uid": fuid,
         "seats": [_seat(who, await _name(who["uid"]), level)]}
    await db[DUELS].insert_one(dict(d))
    if fuid:
        await db[INBOX].insert_one({"inbox_id": "mi_" + uuid.uuid4().hex, "player_id": identity.mp_of(fuid), "duel_id": did, "code": d["code"], "from_name": d["seats"][0]["name"],
                                    "chapter_ids": ids, "created_at": t, "expires_at": d["code_expires_at"], "status": "pending"})
    return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)), status_code=201)


@router.get("/inbox", summary="The player's pending duel invites (newest first)", responses=A401)
async def inbox(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    rows = await get_db()[INBOX].find({"player_id": who["player_id"], "status": "pending", "expires_at": {"$gt": now()}}, {"_id": 0, "player_id": 0}).sort("created_at", -1).to_list(20)
    return {"invites": json.loads(json.dumps(rows, default=lambda x: _utc(x).isoformat()))}


@router.post("/join", summary="Join an invite by its code: the round is made now, at the lower of the two players' levels", responses=A401)
async def join(body: CodeIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    db = get_db()
    d = await db[DUELS].find_one({"code": body.code.upper(), "status": "waiting"}, {"_id": 0})
    if not d or now() >= _utc(d["code_expires_at"]):
        return err(404, "bad_code", "That code has expired or doesn't exist.")
    if d["seats"][0]["player_id"] == who["player_id"]:
        return err(409, "own_duel", "That's your own invite.")
    if await identity.blocked(d["seats"][0]["uid"], who["uid"]) or (d.get("invited_uid") and d["invited_uid"] != who["uid"]):
        return err(404, "bad_code", "That code has expired or doesn't exist.")
    level = min(d["level"], await remembered(who["player_id"], d["scope_key"]) or d["level"])
    rd = await make_round(d["duel_id"], d["chapter_ids"], level)
    seat = _seat(who, await _name(who["uid"]), level)
    got = await db[DUELS].find_one_and_update({"duel_id": d["duel_id"], "status": "waiting"},
                                              {"$set": {"status": "live", "level": rd["config"]["level"], "seats": [d["seats"][0], seat], **rd, **_timing(rd["config"])}},
                                              projection={"_id": 0}, return_document=True)
    if not got:
        return err(409, "taken", "Someone else joined first.")
    await db[INBOX].update_many({"duel_id": d["duel_id"]}, {"$set": {"status": "accepted"}})
    asyncio.ensure_future(push(got))
    return JSONResponse(json.loads(json.dumps(view(got, who["player_id"]), default=str)))


@router.get("/live", summary="Friends' live duels you may watch")
async def live(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    await sweep()
    fr = await identity.friends(who["uid"])
    rows = await get_db()[DUELS].find({"status": "live", "seats.uid": {"$in": fr}}, {"_id": 0}).limit(50).to_list(50)
    out = [{"duel_id": d["duel_id"], "chapter_ids": d["chapter_ids"], "level": d["level"], "players": [s["name"] for s in d["seats"]],
            "watchers": _watchers(d["duel_id"])} for d in rows if await identity.can_watch(who["uid"], [s["uid"] for s in d["seats"] if s["uid"]])]
    return {"duels": out}


@router.get("/h2h", summary="Your settled duel record against one player (by their public player id)")
async def h2h(pid: str = Query(..., max_length=20), authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    ouid = await identity.uid_of_pid(pid)
    if not ouid:
        return err(404, "player_not_found", "no such player")
    return await _record(who["player_id"], identity.mp_of(ouid))


async def _record(me: str, op: str | None) -> dict:
    """settled record of `me` against player `op`, or against the practice rival when op is None"""
    q = {"status": "settled", "seats.player_id": {"$all": [me, op]}} if op else {"status": "settled", "seats.player_id": me, "seats.bot": True}
    w = l_ = t = 0
    async for d in get_db()[DUELS].find(q, {"_id": 0, "seats.player_id": 1, "result.winner_seat": 1}):
        s = [x["player_id"] for x in d["seats"]].index(me)
        ws = d["result"]["winner_seat"]
        w, l_, t = w + (ws == s), l_ + (ws is not None and ws != s), t + (ws is None)
    return {"wins": w, "losses": l_, "ties": t, "played": w + l_ + t}


@router.get("/{duel_id}/h2h", summary="Your settled record against the other seat of this duel (resolved server-side; a separate record vs the practice rival)",
            responses={409: {"content": {"application/json": {"example": ERR("no_opponent", "nobody has joined this duel yet")}}}})
async def duel_h2h(duel_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    if len(d["seats"]) < 2:
        return err(409, "no_opponent", "nobody has joined this duel yet")
    op = d["seats"][1 - i]
    rec = await _record(who["player_id"], None if op["bot"] else op["player_id"])
    return {"opponent": {"name": op["name"], "bot": op["bot"], "label": RIVAL if op["bot"] else None}, "vs_practice_rival": op["bot"], **rec}


@router.get("/{duel_id}", summary="The duel, masked for you (also the WebSocket's polling fallback)")
async def get_duel(duel_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    d = await _load(duel_id)
    if not d or _mine(d, who["player_id"]) is None:
        return err(404, "not_found", "no such duel")
    return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)))


def _watchers(did: str) -> int:
    t = time.time()
    w = {u: ts for u, ts in (_watch.get(did) or {}).items() if t - ts < WATCH_TTL_S}
    _watch[did] = w
    return len(w) + sum(1 for p, _u in (_sockets.get(did) or {}).values() if p is None)


@router.get("/{duel_id}/watch", summary="Spectate (Rapid Fire's can_watch rule; at most 100 watchers): both seats' display progress")
async def watch(duel_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await _who(authorization, x_guest_id)
    if not who:
        return err(401, "unauthorized", "sign in or open the app as a guest first")
    d = await _load(duel_id)
    if not d or d["status"] not in ("live", "settled") or not await identity.can_watch(who["uid"], [s["uid"] for s in d["seats"] if s["uid"]]):
        return err(404, "not_found", "no such duel")
    if who["uid"] not in (_watch.get(duel_id) or {}) and _watchers(duel_id) >= WATCH_CAP:
        return err(429, "watch_full", f"this duel already has {WATCH_CAP} watchers")
    _watch.setdefault(duel_id, {})[who["uid"]] = time.time()
    return JSONResponse(json.loads(json.dumps(dict(view(d, None), watchers=_watchers(duel_id)), default=str)))


async def _seat_call(duel_id, authorization, x_guest_id):
    who = await _who(authorization, x_guest_id)
    if not who:
        return None, None, None, err(401, "unauthorized", "sign in or open the app as a guest first")
    d = await _load(duel_id)
    if not d:
        return None, None, None, err(404, "not_found", "no such duel")
    i = _mine(d, who["player_id"])
    if i is None:
        return None, None, None, err(403, "not_your_duel", "you are not a player in this duel")
    return who, d, i, None


@router.post("/{duel_id}/progress", summary="Display-only progress (at most 2/s per seat); never affects the result; pushed at once to the other seat and watchers")
async def progress(duel_id: str, body: ProgressIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    t0 = time.perf_counter()
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    if d["status"] != "live":
        return err(409, "not_live", "the duel is not live")
    k, tn = (duel_id, i), time.time()
    if tn - max(_prog_ts.get(k, 0.0), d["seats"][i].get("progress_ts", 0)) < PROGRESS_MIN_S:
        return err(429, "too_fast", "at most two progress messages per second")
    _prog_ts[k] = tn
    d["seats"][i].update(progress=body.model_dump(), progress_ts=tn)
    await push(d, t0)  # in-memory fan-out first (no DB round trip before the send), then persist
    await get_db()[DUELS].update_one({"duel_id": duel_id}, {"$set": {f"seats.{i}.progress": body.model_dump(), f"seats.{i}.progress_ts": tn}})
    return {"ok": True}


async def _replayed(d, log, prefix):
    bad = _check(d, log, prefix)
    if bad:
        return None, err(409 if bad[0] == "too_late" else 422, *bad)
    try:
        return await asyncio.to_thread(_verify, log, await _content(d), prefix), None
    except MatchError as e:
        return None, err(422, e.code, str(e))


@router.post("/{duel_id}/checkpoint", summary="A server-verified log prefix (every <= 5 s while playing and on reconnect; at most one per 2 s)")
async def checkpoint(duel_id: str, body: LogIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    s = d["seats"][i]
    if d["status"] != "live" or s["finish"] or s["forfeit"] or now() > _utc(d["ends_at"]):
        return err(409, "not_live", "this seat can't checkpoint now")
    if time.time() - s.get("checkpoint_ts", 0) < CHECKPOINT_MIN_S:
        return err(429, "too_fast", "at most one checkpoint per 2 s")
    prev = s.get("checkpoint_log")
    if prev and not (body.log.get("moves", "").startswith(prev["moves"]) and body.log.get("ms", [])[:len(prev["ms"])] == prev["ms"]):
        return err(422, "not_a_prefix", "a checkpoint must extend the previous one")
    v, e = await _replayed(d, body.log, True)
    if e:
        return e
    await get_db()[DUELS].update_one({"duel_id": duel_id}, {"$set": {f"seats.{i}.checkpoint": v, f"seats.{i}.checkpoint_ts": time.time(),
                                                                       f"seats.{i}.checkpoint_log": {"moves": body.log["moves"], "ms": body.log["ms"]}}})
    return {"ok": True, "checkpoint": v}


@router.post("/{duel_id}/finish", summary="Your full log, replayed against the duel's round; late, foreign or tampered logs are rejected")
async def finish(duel_id: str, body: LogIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    s = d["seats"][i]
    if d["status"] == "settled" and not s["finish"] and now() > _utc(d["ends_at"]):
        return err(409, "too_late", "the duel ended before this finish arrived")
    if d["status"] != "live" or s["finish"] or s["forfeit"]:
        return err(409, "not_live", "this seat has already finished or the duel is over")
    if now() > _utc(d["ends_at"]):
        return err(409, "too_late", "the duel ended before this finish arrived")
    v, e = await _replayed(d, body.log, False)
    if e:
        return e
    d = await get_db()[DUELS].find_one_and_update({"duel_id": duel_id, f"seats.{i}.finish": None}, {"$set": {f"seats.{i}.finish": v}}, projection={"_id": 0}, return_document=True)
    if not d:
        return err(409, "not_live", "already finished")
    from features.match import learning
    await learning.record_safe(who, f"{'cup' if d.get('cup_id') else 'duel'}:{duel_id}:{who['player_id']}", body.log, await _content(d), get_db())  # phase 98a
    d = await settle(d)
    asyncio.ensure_future(push(d))
    return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)))


@router.post("/{duel_id}/forfeit", summary="Leave the duel: you lose at once")
async def forfeit(duel_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    if d["status"] == "waiting":
        await get_db()[DUELS].update_one({"duel_id": duel_id, "status": "waiting"}, {"$set": {"status": "cancelled"}})
        return {"ok": True, "status": "cancelled"}
    if d["status"] != "live":
        return err(409, "not_live", "the duel is over")
    d = await get_db()[DUELS].find_one_and_update({"duel_id": duel_id}, {"$set": {f"seats.{i}.forfeit": True}}, projection={"_id": 0}, return_document=True)
    d = await settle(d)
    return JSONResponse(json.loads(json.dumps(view(d, who["player_id"]), default=str)))


@router.post("/{duel_id}/rematch", status_code=201, summary="A new duel on the same scope with a fresh deck (an invite to a human opponent; a rival rejoins at once)")
async def rematch(duel_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, d, i, e = await _seat_call(duel_id, authorization, x_guest_id)
    if e:
        return e
    if d["status"] != "settled":
        return err(409, "not_settled", "rematch after the duel is settled")
    if d.get("rematch_id"):
        r = await get_db()[DUELS].find_one({"duel_id": d["rematch_id"]}, {"_id": 0})
        return JSONResponse(json.loads(json.dumps(view(r, who["player_id"]), default=str)), status_code=200)
    op = d["seats"][1 - i]
    db = get_db()
    nid, t = "md_" + uuid.uuid4().hex, now()
    level = await remembered(who["player_id"], d["scope_key"]) or d["level"]
    base = {"duel_id": nid, "scope_key": d["scope_key"], "chapter_ids": d["chapter_ids"], "created_at": t, "rematch_of": duel_id}
    if op["bot"]:
        rd = await make_round(nid, d["chapter_ids"], level)
        nd = dict(base, kind="rival", status="waiting", level=rd["config"]["level"], seats=[_seat(who, await _name(who["uid"]), level)], **rd)
        await db[DUELS].insert_one(dict(nd))
        nd = await _bot_join(nd)
    else:
        if await identity.blocked(who["uid"], op["uid"]):
            return err(409, "cannot_invite", "You can't invite this player right now.")
        nd = dict(base, kind="rematch", status="waiting", level=level, code="".join(secrets.choice(CODE_ABC) for _ in range(6)), code_expires_at=t + INVITE_TTL,
                  invited_uid=op["uid"], seats=[_seat(who, await _name(who["uid"]), level)])
        await db[DUELS].insert_one(dict(nd))
        await db[INBOX].insert_one({"inbox_id": "mi_" + uuid.uuid4().hex, "player_id": op["player_id"], "duel_id": nid, "code": nd["code"], "from_name": nd["seats"][0]["name"],
                                    "chapter_ids": d["chapter_ids"], "created_at": t, "expires_at": nd["code_expires_at"], "status": "pending", "rematch_of": duel_id})
    await db[DUELS].update_one({"duel_id": duel_id}, {"$set": {"rematch_id": nid}})
    return JSONResponse(json.loads(json.dumps(view(nd, who["player_id"]), default=str)), status_code=201)


@router.get("/{duel_id}/ws", status_code=426, summary="WebSocket (documented here; an HTTP GET answers 426): live masked views of one duel",
            description='Connect with a WebSocket. First frame `{"token": "<session token>"}` or `{"guest": "<guest id>"}` (add `"watch": true` to spectate). '
                        'Server frames: `{"t": "view", "duel": <the GET /duels/{id} masked view>}` on connect and on every change (join, progress, finish, settle). '
                        'Send the text `p` at least every 20 s (the server answers `p`); 60 s of silence closes. Close codes: 4401 auth, 4404 not found / not allowed / watch full. '
                        'Polling fallback: GET /duels/{id} every 2 s.',
            responses={426: {"content": {"application/json": {"example": ERR("upgrade_required", "connect with a WebSocket")}}}})
async def ws_doc(duel_id: str):
    return err(426, "upgrade_required", "connect with a WebSocket")


@router.websocket("/{duel_id}/ws")
async def ws(socket: WebSocket, duel_id: str):
    """First frame {"token": "<session token>"} or {"guest": "<guest id>"} (optionally "watch": true); then {"t": "view", "duel": <masked view>}
    on connect and on every change. Send "p" at least every 20 s (the server answers "p"); 60 s of silence closes. Codes: 4401 auth, 4404 not found."""
    await socket.accept()
    try:
        hello = json.loads(await asyncio.wait_for(socket.receive_text(), timeout=8))
        who = await identity.player(("Bearer " + hello["token"]) if hello.get("token") else None, hello.get("guest"))
    except Exception:
        await socket.close(code=4401)
        return
    d = await _load(duel_id)
    seat = _mine(d, who["player_id"]) if d else None
    if not d or (seat is None and not (hello.get("watch") and d["status"] in ("live", "settled") and await identity.can_watch(who["uid"], [s["uid"] for s in d["seats"] if s["uid"]])
                                        and _watchers(duel_id) < WATCH_CAP)):
        await socket.close(code=4404)
        return
    pid = who["player_id"] if seat is not None else None
    _sockets.setdefault(duel_id, {})[socket] = (pid, who["uid"])
    try:
        await socket.send_json({"t": "view", "duel": json.loads(json.dumps(view(d, pid), default=str))})
        while True:
            msg = await asyncio.wait_for(socket.receive_text(), timeout=60)
            if msg == "p":
                await socket.send_text("p")
                d = await _load(duel_id)  # lazy timers ride the pings
                if d and d["status"] == "settled":
                    await socket.send_json({"t": "view", "duel": json.loads(json.dumps(view(d, pid), default=str))})
    except (WebSocketDisconnect, asyncio.TimeoutError, Exception):
        pass
    finally:
        (_sockets.get(duel_id) or {}).pop(socket, None)
