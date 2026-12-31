"""Phase 97c (Match W8, REQ-9715..9719): Match Cups and Match Cup Night, on match_* collections only.
A parallel of RF cups (features/cups/* is never edited; its pure helpers are imported): 4/8/16 brackets whose matches are Match duels
(match_duels docs tagged cup_id / cup_round / cup_match), open lobby 40 s / private 300 s / 10 s breaks, practice rivals fill empty
seats, ties: the duel winner rule, then whoever did not leave, then the real player over the practice rival. Leaving mid-cup forfeits
your live duel (the opponent advances). Champion and runner-up are paid with RF's cup formulas (coins 30 + 40 x (humans - 1) /
15 x (humans - 1) when > 2 humans; RF cup_gems diamonds) through award_match, ref match:cup:<id>, once, with a resume sweep; like RF,
outside any daily ledger. The bracket moves on Match's own duel settle hook (duels/api.settle), never RF's duels.HOOKS.
Cup Night: daily at MATCH_CUP_NIGHT_AT (default 21:00 IST; the RF QA clock offset applies), doors 30 min before, the in-app
reminder 5 min before (an rf_notices entry of kind "match_cup_night": RF's reader only shows kind "cup_night"), groups of up to 16,
one seat per student per night, round 1 within 30 s. JEE only unless the NEET portal flag is on. RF's rf_cup_nights / rf_night_seats
are never read or written."""
import asyncio
import hashlib
import os
import secrets
import time
import uuid
from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse
from pydantic import Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.colleges import mode
from features.cups.clock import IST, ist_time, qa_shift
from features.cups.cups import BREAK_SECONDS, LOBBY_SECONDS, ROUND_NAMES, cup_gems
from features.match import identity, period, rewards
from features.match.duels import api as D
from features.match.store import CHAPTERS

CUPS, NIGHTS, NSEATS = "match_cups", "match_cup_nights", "match_night_seats"
SIZES, NIGHT_SEATS, DOORS_S, REMIND_S = (4, 8, 16), 16, 1800, 300
router = APIRouter(prefix="/cups", tags=["match-v1-cups"])
AFTER = ReturnDocument.AFTER


class CupIn(D.ScopeIn):
    kind: Literal["open", "private"] = "open"
    size: Literal[4, 8, 16] = 4


class ExamIn(D.BaseModel):
    exam: Literal["JEE", "NEET"] = "JEE"


def _seat_of(who, name) -> dict:
    return {"pid": who["player_id"], "uid": who["uid"], "name": name, "bot": False, "forfeit": False}


def _rival(n: int) -> dict:
    return {"pid": f"rival:{n}:{uuid.uuid4().hex[:6]}", "uid": None, "name": D.RIVAL, "bot": True, "forfeit": False}


def view(c: dict, pid: Optional[str]) -> dict:
    out = {k: c.get(k) for k in ("cup_id", "kind", "status", "size", "exam", "chapter_ids", "level", "round", "champion", "night_id", "period")}
    out["players"] = [{"seat": i, "name": p["name"], "bot": p["bot"], "label": D.RIVAL if p["bot"] else None, "forfeit": p["forfeit"], "you": p["pid"] == pid}
                      for i, p in enumerate(c["players"])]
    out["rounds"] = [{"name": ROUND_NAMES.get(len(r), f"Round of {2 * len(r)}"),
                      "matches": [{"a": m["a"], "b": m["b"], "duel_id": m.get("duel_id"), "winner": m.get("winner")} for m in r]} for r in c.get("rounds", [])]
    out.update(code=c.get("code") if any(p["pid"] == pid for p in c["players"]) else None, lobby_ends_ts=c.get("lobby_ends_ts"), next_round_ts=c.get("next_round_ts"),
               my_duel=next((m.get("duel_id") for r in c.get("rounds", [])[-1:] for m in r if pid in (c["players"][m["a"]]["pid"], c["players"][m["b"]]["pid"])), None),
               reward=(c.get("rewards") or {}).get(pid), server_now=time.time(), prizes={str(i): c.get("prizes", {}).get(p["pid"]) for i, p in enumerate(c["players"]) if c.get("prizes", {}).get(p["pid"])})
    return out


async def _duel(c: dict, rnd: int, m: int, a: dict, b: dict) -> Optional[str]:
    """one Match duel for a bracket match; a rival-v-rival match is decided at once (deterministic)"""
    if a["bot"] and b["bot"]:
        return None
    did = "md_" + uuid.uuid4().hex
    rd = await D.make_round(did, c["chapter_ids"], c["level"])
    hum = [p for p in (a, b) if not p["bot"]]
    seats = [dict(D._seat({"player_id": p["pid"], "uid": p["uid"]}, p["name"], c["level"]), seat=i) for i, p in enumerate(hum)]
    d = {"duel_id": did, "kind": "cup", "status": "waiting" if len(hum) == 1 else "live", "scope_key": ",".join(c["chapter_ids"]), "chapter_ids": c["chapter_ids"],
         "level": rd["config"]["level"], "created_at": D.now(), "seats": seats, "cup_id": c["cup_id"], "cup_round": rnd, "cup_match": m, **rd,
         **({} if len(hum) == 1 else D._timing(rd["config"]))}
    await get_db()[D.DUELS].insert_one(dict(d))
    if len(hum) == 1:
        await D._bot_join(d)
    return did


async def _build(c: dict, rnd: int, idx: list) -> dict:
    rows = []
    for m in range(0, len(idx), 2):
        a, b = c["players"][idx[m]], c["players"][idx[m + 1]]
        row = {"a": idx[m], "b": idx[m + 1], "duel_id": None, "winner": None}
        if a["forfeit"] or b["forfeit"]:  # someone left the cup: the other goes through
            row["winner"] = idx[m + 1] if a["forfeit"] and not b["forfeit"] else idx[m]
        else:
            row["duel_id"] = await _duel(c, rnd, m // 2, a, b)
            if not row["duel_id"]:
                row["winner"] = idx[m] if int(hashlib.sha256(f"{c['cup_id']}:{rnd}:{m}".encode()).hexdigest(), 16) % 2 == 0 else idx[m + 1]
        rows.append(row)
    return await get_db()[CUPS].find_one_and_update({"cup_id": c["cup_id"], "round": rnd - 1}, {"$push": {"rounds": rows}, "$set": {"round": rnd, "next_round_ts": None}},
                                                    projection={"_id": 0}, return_document=AFTER) or await get_db()[CUPS].find_one({"cup_id": c["cup_id"]}, {"_id": 0})


async def begin(c: dict) -> dict:
    players = c["players"] + [_rival(len(c["players"]) + k) for k in range(c["size"] - len(c["players"]))]
    c = await get_db()[CUPS].find_one_and_update({"cup_id": c["cup_id"], "status": "lobby"}, {"$set": {"status": "live", "players": players, "round": 0, "rounds": []}},
                                                 projection={"_id": 0}, return_document=AFTER)
    return await _build(c, 1, list(range(len(players)))) if c else None


def decide(d: dict, c: dict, row: dict) -> int:
    """the duel winner; a tie goes to whoever did not leave, then the real player over the practice rival (RF REQ-381's order)"""
    ws = d["result"]["winner_seat"]
    if ws is not None:
        return row["a"] if d["seats"][ws]["player_id"] == c["players"][row["a"]]["pid"] else row["b"]
    a, b = c["players"][row["a"]], c["players"][row["b"]]
    return min((row["a"], row["b"]), key=lambda i: (bool(c["players"][i]["forfeit"]), bool(c["players"][i]["bot"]), i)) if a and b else row["a"]


async def on_duel_settled(d: dict) -> None:
    c = await get_db()[CUPS].find_one({"cup_id": d["cup_id"]}, {"_id": 0})
    if not c or c["status"] != "live":
        return
    r, m = d["cup_round"], d["cup_match"]
    row = c["rounds"][r - 1][m]
    await get_db()[CUPS].update_one({"cup_id": c["cup_id"], f"rounds.{r - 1}.{m}.winner": None}, {"$set": {f"rounds.{r - 1}.{m}.winner": decide(d, c, row)}})
    await tick(await get_db()[CUPS].find_one({"cup_id": c["cup_id"]}, {"_id": 0}))


async def _pay(c: dict) -> dict:
    """champion + runner-up, RF's formulas, each once (award_match on match:cup:<id>); re-run safely by the resume path"""
    seats = {p["pid"]: p for p in c["players"]}
    humans = [p for p in c["players"] if not p["bot"]]
    final = c["rounds"][-1][0]
    champ = c["players"][final["winner"]]["pid"]
    runner = c["players"][final["b"] if final["winner"] == final["a"] else final["a"]]["pid"]
    shaped = {**c, "players": c["players"], "night": c["kind"] == "night"}
    prizes = {}
    if not seats[champ]["bot"]:
        prizes[champ] = 30 + 40 * (len(humans) - 1)
    if not seats[runner]["bot"] and len(humans) > 2:
        prizes[runner] = 15 * (len(humans) - 1)
    gems = {u: g for u, g in ((champ, cup_gems(shaped, len(humans), 1)), (runner, cup_gems(shaped, len(humans), 2))) if g and not seats[u]["bot"]}
    exam, out = c.get("exam"), {}
    for pid in dict.fromkeys([*prizes, *gems]):
        out[pid] = await rewards.award_match(get_db(), seats[pid]["uid"], f"match:cup:{c['cup_id']}", "cup", exam, None, won=pid == champ,
                                             table=(0, prizes.get(pid, 0)), gems=gems.get(pid, {}), uncapped=True, reason=None)
    await get_db()[CUPS].update_one({"cup_id": c["cup_id"]}, {"$set": {"rewards": out, "prizes": prizes, "gems": gems}, "$unset": {"payout": ""}})
    return {**c, "rewards": out, "prizes": prizes, "gems": gems}


async def tick(c: Optional[dict]) -> Optional[dict]:
    if not c:
        return None
    t = time.time()
    if c["status"] == "lobby" and (t >= c["lobby_ends_ts"] or len(c["players"]) >= c["size"]):
        return await tick(await begin(c))
    if c["status"] == "finished" and c.get("payout") == "pending":  # resume an interrupted payout
        return await _pay(c)
    if c["status"] != "live":
        return c
    for r_i, rows in enumerate(c["rounds"]):  # lazy settle of the round's duels (their own timers)
        for m in rows:
            if m.get("duel_id") and m["winner"] is None and r_i == len(c["rounds"]) - 1:
                await D._load(m["duel_id"])
    c = await get_db()[CUPS].find_one({"cup_id": c["cup_id"]}, {"_id": 0})
    rows = c["rounds"][-1]
    if any(m["winner"] is None for m in rows):
        return c
    winners = [m["winner"] for m in rows]
    if len(winners) == 1:
        got = await get_db()[CUPS].find_one_and_update({"cup_id": c["cup_id"], "status": "live"}, {"$set": {"status": "finished", "champion": winners[0], "payout": "pending",
                                                                                                             "finished_ts": t}}, projection={"_id": 0}, return_document=AFTER)
        return await _pay(got) if got else await get_db()[CUPS].find_one({"cup_id": c["cup_id"]}, {"_id": 0})
    if not c.get("next_round_ts"):
        await get_db()[CUPS].update_one({"cup_id": c["cup_id"], "round": c["round"], "next_round_ts": None}, {"$set": {"next_round_ts": t + BREAK_SECONDS}})
        return await get_db()[CUPS].find_one({"cup_id": c["cup_id"]}, {"_id": 0})
    if t >= c["next_round_ts"]:
        return await _build(c, c["round"] + 1, winners)
    return c


async def create_cup(who, kind: str, size: int, ids: list, level: int, exam: str, night_id: Optional[str] = None, players: Optional[list] = None) -> dict:
    c = {"cup_id": "mc_" + uuid.uuid4().hex, "period": period.CURRENT, "kind": kind, "status": "lobby", "size": size, "exam": exam, "chapter_ids": ids, "level": level, "night_id": night_id,
         "code": "".join(secrets.choice(D.CODE_ABC) for _ in range(6)) if kind == "private" else None, "created_ts": time.time(),
         "lobby_ends_ts": time.time() + LOBBY_SECONDS.get(kind, 0), "players": players or [_seat_of(who, await D._name(who["uid"]))], "round": 0, "rounds": []}
    await get_db()[CUPS].insert_one(dict(c))
    return c


async def _call(cid, authorization, x_guest_id):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return None, None, D.err(401, "unauthorized", "sign in or open the app as a guest first")
    c = await tick(await get_db()[CUPS].find_one({"cup_id": cid}, {"_id": 0}))
    return (who, c, None) if c else (None, None, D.err(404, "not_found", "no such cup"))


# ---------------------------------------------------------------------------------------------------------------- Cup Night
def night_at() -> tuple:
    h, m = (int(x) for x in os.environ.get("MATCH_CUP_NIGHT_AT", "21:00").split(":"))
    return h, m


async def tonight(now: float) -> dict:
    off, epoch = await qa_shift()
    v = datetime.fromtimestamp(now + off, IST)
    h, m = night_at()
    start_v = v.replace(hour=h, minute=m, second=0, microsecond=0).timestamp()
    day = v.strftime("%Y-%m-%d")
    return {"day": day, "base": f"{day}-qa{epoch}" if epoch else day, "start": start_v - off, "doors": start_v - off - DOORS_S, "remind": start_v - off - REMIND_S,
            "time_label": ist_time(start_v), "doors_label": ist_time(start_v - DOORS_S), "qa": bool(off or epoch)}


async def night_open(exam: str) -> bool:
    from features.match.portal import portal_flags
    flags = await portal_flags(get_db())
    return bool(flags.get(exam)) or (exam == "JEE" and mode.dev_routes())  # NEET only with its flag on, never by DEV_ROUTES


NIGHT_SUBJECTS, NIGHT_LEVEL, NIGHT_CHAPTERS = ("Physics", "Chemistry", "Mathematics"), 20, 3


async def night_content(day: str, exam: str = "JEE") -> dict:
    """root 22 Dec: tonight's subject rotates by IST date (Physics, Chemistry, Maths, repeat); 3 chapters full at L20 (content ceiling
    >= 20), picked from the date: the subject's chapters in a fixed seeded order, and night k of that subject takes the cyclic window
    [3k, 3k+3). Nights of one subject are 3 days apart, so within 7 nights a subject plays at most 3 consecutive windows - never the
    same set while it has >= 7 such chapters (JEE: 21-29 per subject)."""
    n = datetime.strptime(day, "%Y-%m-%d").toordinal()
    for step in range(3):  # a subject with no chapter full at L20 hands the night to the next one in the rotation
        subject = NIGHT_SUBJECTS[(n + step) % 3]
        rows = [c async for c in get_db()[CHAPTERS].find({"exam": exam, "subject": subject, "set_count": {"$gt": 0}, "content_ceiling": {"$gte": NIGHT_LEVEL}},
                                                         {"_id": 0, "chapter_id": 1, "title": 1})]
        if rows:
            break
    rows.sort(key=lambda c: hashlib.sha256(f"match-night:{exam}:{subject}:{c['chapter_id']}".encode()).hexdigest())
    k = n // 3
    pick = [rows[(NIGHT_CHAPTERS * k + j) % len(rows)] for j in range(min(NIGHT_CHAPTERS, len(rows)))] if rows else []
    return {"subject": subject, "level": NIGHT_LEVEL, "chapter_ids": [c["chapter_id"] for c in pick], "chapters": [c["title"] for c in pick],
            "label": f"Tonight: {subject} · " + ", ".join(c["title"] for c in pick)}


def night_id(t: dict, exam: str) -> str:
    return f"mnight:{t['base']}:{exam}"


async def night_tick(now: Optional[float] = None) -> None:
    """the reminder at T-5 min, then the draw at T (groups of up to 16, round 1 at once: within 30 s); idempotent per night"""
    now = now or time.time()
    t = await tonight(now)
    for exam in ("JEE", "NEET"):
        if not await night_open(exam):
            continue
        nid = night_id(t, exam)
        await get_db()[NIGHTS].update_one({"_id": nid}, {"$setOnInsert": {"exam": exam, "start_ts": t["start"], "doors_ts": t["doors"], "status": "doors", "reminded": False}}, upsert=True)
        n = await get_db()[NIGHTS].find_one({"_id": nid})
        if now >= t["remind"] and not n["reminded"] and (await get_db()[NIGHTS].update_one({"_id": nid, "reminded": False}, {"$set": {"reminded": True}})).modified_count:
            async for s in get_db()[NSEATS].find({"night_id": nid}):
                await get_db()["rf_notices"].insert_one({"id": "mn_" + uuid.uuid4().hex, "uid": s["uid"], "kind": "match_cup_night", "done": False, "ts": now,
                                                         "expires_ts": t["start"] + 600, "night": {"exam": exam, "start_ts": t["start"], "time_label": t["time_label"], "night_id": nid}})
        if now >= t["start"] and (await get_db()[NIGHTS].update_one({"_id": nid, "status": "doors"}, {"$set": {"status": "drawn", "drawn_ts": now}})).modified_count:
            seats = [s async for s in get_db()[NSEATS].find({"night_id": nid}).sort("ts", 1)]
            nc = await night_content(t["day"], exam)
            for g in range(0, len(seats), NIGHT_SEATS):
                grp = seats[g:g + NIGHT_SEATS]
                size = next(s for s in SIZES if s >= len(grp))
                c = await create_cup(None, "night", size, nc["chapter_ids"], nc["level"], exam, night_id=nid, players=[{"pid": s["pid"], "uid": s["uid"], "name": s["name"], "bot": False, "forfeit": False} for s in grp])
                await tick(c)


async def night_loop() -> None:
    while True:
        try:
            await night_tick()
            async for c in get_db()[CUPS].find({"status": {"$in": ["lobby", "live"]}, "kind": {"$in": ["open", "private", "night"]}}, {"_id": 0}).limit(200):
                await tick(c)
            async for c in get_db()[CUPS].find({"payout": "pending"}, {"_id": 0}).limit(50):
                await tick(c)
        except Exception:
            pass
        await asyncio.sleep(3)


@router.on_event("startup")
async def _start_loop():
    if os.environ.get("MATCH_CUP_LOOP", "1") == "1":
        asyncio.get_event_loop().create_task(night_loop())


@router.get("/night", summary="Tonight's Match Cup Night: doors, start, your seat, your cup (JEE only unless the NEET portal flag is on)")
async def night(exam: Literal["JEE", "NEET"] = "JEE", authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if not await night_open(exam):
        return D.err(404, "not_available", "Match Cup Night is not open for this exam")
    t, now = await tonight(time.time()), time.time()
    nid = night_id(t, exam)
    s = await get_db()[NSEATS].find_one({"_id": f"{nid}:{who['uid']}"})
    c = await get_db()[CUPS].find_one({"night_id": nid, "players.pid": who["player_id"]}, {"_id": 0, "cup_id": 1})
    phase = "before" if now < t["doors"] else "doors" if now < t["start"] else "live"
    return {"server_now": now, "night_id": nid, "exam": exam, "phase": phase, "doors_ts": t["doors"], "remind_ts": t["remind"], "start_ts": t["start"], "time_label": t["time_label"],
            "doors_label": t["doors_label"], "content": await night_content(t["day"], exam), "seated": bool(s), "seats": await get_db()[NSEATS].count_documents({"night_id": nid}), "cup_id": c and c["cup_id"], "qa": t["qa"], "period": await period.info()}


@router.post("/night/join", summary="Take tonight's seat (doors open 30 min before; one seat per student per night)")
async def night_join(body: ExamIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if not await night_open(body.exam):
        return D.err(404, "not_available", "Match Cup Night is not open for this exam")
    t, now = await tonight(time.time()), time.time()
    if not (t["doors"] <= now < t["start"]):
        return D.err(409, "doors_closed", f"doors open at {t['doors_label']}")
    nid = night_id(t, body.exam)
    try:
        await get_db()[NSEATS].insert_one({"_id": f"{nid}:{who['uid']}", "night_id": nid, "uid": who["uid"], "pid": who["player_id"], "name": await D._name(who["uid"]), "ts": now})
    except DuplicateKeyError:
        return D.err(409, "already_seated", "you already have a seat tonight")
    return {"ok": True, "night_id": nid}


@router.get("/night/reminder", summary="The 8:55 pm (T-5 min) in-app reminder for a Match Cup Night seat holder")
async def night_reminder(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    n = await get_db()["rf_notices"].find_one({"uid": who["uid"], "kind": "match_cup_night", "done": False, "expires_ts": {"$gt": time.time()}}, {"_id": 0}, sort=[("ts", -1)])
    return {"notice": {"id": n["id"], **n["night"]} if n else None}


# ---------------------------------------------------------------------------------------------------------------- cups
class CodeIn(D.BaseModel):
    code: str = Field(min_length=6, max_length=6)


@router.get("/open", summary="Open public cups waiting for players (lobby, seats free)")
async def open_cups(size: Optional[int] = None, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    if size is not None and size not in SIZES:
        return D.err(422, "bad_size", "size is 4, 8 or 16")
    q = {"kind": "open", "status": "lobby", "period": period.CURRENT, "lobby_ends_ts": {"$gt": time.time()}, **({"size": size} if size else {})}  # phase 140
    out = []
    async for c in get_db()[CUPS].find(q, {"_id": 0}).sort("lobby_ends_ts", 1).limit(30):
        if len(c["players"]) < c["size"]:
            out.append({"cup_id": c["cup_id"], "size": c["size"], "exam": c["exam"], "chapter_ids": c["chapter_ids"], "level": c["level"], "players": len(c["players"]),
                        "host": c["players"][0]["name"] if c["players"] else None, "lobby_ends_ts": c["lobby_ends_ts"], "you_in": any(p["pid"] == who["player_id"] for p in c["players"])})
    return {"cups": out, "server_now": time.time(), "period": await period.info()}


@router.post("/join-code", summary="Join a private cup by its code alone")
async def join_code(body: CodeIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    c = await get_db()[CUPS].find_one({"kind": "private", "status": "lobby", "code": body.code.upper()}, {"_id": 0, "cup_id": 1})
    if not c:
        return D.err(404, "not_found", "no open private cup for this code")
    return await join(c["cup_id"], body.code, authorization, x_guest_id)


@router.post("", status_code=201, summary="Open a 4/8/16 Match cup (open lobby 40 s, private 300 s with a code); practice rivals fill empty seats")
async def create(body: CupIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who = await D._who(authorization, x_guest_id)
    if not who:
        return D.err(401, "unauthorized", "sign in or open the app as a guest first")
    ids, k, e = await D._start(who, body)
    if e:
        return e
    exam = (await get_db()[CHAPTERS].find_one({"chapter_id": ids[0]}, {"exam": 1}))["exam"]
    c = await create_cup(who, body.kind, body.size, ids, await D._clamped(ids, body.level), exam)
    return JSONResponse(view(c, who["player_id"]), status_code=201)


@router.get("/{cup_id}", summary="The cup: players, bracket, your current duel (play it on /duels/{id}), prizes when finished")
async def get_cup(cup_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, c, e = await _call(cup_id, authorization, x_guest_id)
    return e or view(c, who["player_id"])


@router.post("/{cup_id}/join", summary="Take a lobby seat (a private cup: send its code)")
async def join(cup_id: str, code: Optional[str] = None, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, c, e = await _call(cup_id, authorization, x_guest_id)
    if e:
        return e
    if c["status"] != "lobby" or (c["kind"] == "private" and (code or "").upper() != c["code"]) or c["kind"] == "night":
        return D.err(409, "cannot_join", "this cup is not open to you")
    got = await get_db()[CUPS].find_one_and_update({"cup_id": cup_id, "status": "lobby", "players.pid": {"$ne": who["player_id"]}, f"players.{c['size'] - 1}": {"$exists": False}},
                                                   {"$push": {"players": _seat_of(who, await D._name(who["uid"]))}}, projection={"_id": 0}, return_document=AFTER)
    if not got:
        return D.err(409, "cup_full", "the cup is full or you are in it")
    return view(await tick(got), who["player_id"])


@router.post("/{cup_id}/leave", summary="Leave: in the lobby your seat frees up; mid-cup you forfeit your live duel and your opponent goes through")
async def leave(cup_id: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    who, c, e = await _call(cup_id, authorization, x_guest_id)
    if e:
        return e
    i = next((k for k, p in enumerate(c["players"]) if p["pid"] == who["player_id"]), None)
    if i is None or c["status"] == "finished":
        return D.err(409, "not_in_cup", "you are not playing this cup")
    if c["status"] == "lobby":
        await get_db()[CUPS].update_one({"cup_id": cup_id, "status": "lobby"}, {"$pull": {"players": {"pid": who["player_id"]}}})
        return {"ok": True, "status": "left"}
    await get_db()[CUPS].update_one({"cup_id": cup_id}, {"$set": {f"players.{i}.forfeit": True}})
    for m in c["rounds"][-1]:
        if m.get("duel_id") and m["winner"] is None and i in (m["a"], m["b"]):
            d = await get_db()[D.DUELS].find_one_and_update({"duel_id": m["duel_id"], "status": "live", "seats.player_id": who["player_id"]},
                                                            {"$set": {"seats.$.forfeit": True}}, projection={"_id": 0}, return_document=AFTER)
            if d:
                await D.settle(d)
    return view(await tick(await get_db()[CUPS].find_one({"cup_id": cup_id}, {"_id": 0})), who["player_id"])


_ = (identity, Field)
