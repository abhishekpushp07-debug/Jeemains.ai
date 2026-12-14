"""Cup Night (Phase 18, the old app's cups.py night rules): every day at 8:00 pm IST, doors from 7:00 pm. Seats, the 15-minute
guard, the 7:55 pm in-app reminder and the 8 pm draw into cups of up to 16, run by the server tick with no app open."""
import asyncio
import random
import time
import uuid
from typing import Literal, Optional

from fastapi import APIRouter, Header, HTTPException
from pymongo import ReturnDocument, UpdateOne

from features.cups.clock import tonight
from features.cups.cups import ACTIVE, CUP_CARDS, ROUND_NAMES, ExamIn, db, fresh, insert, log, scope_fields, seat, settle
from features.rapid.router import player
from features.rewards.service import crown_of, level_of

router = APIRouter(prefix="/rf/cups", tags=["cups"])
AFTER = ReturnDocument.AFTER
NIGHT_SEATS = 16
NIGHT_GUARD = 900
NIGHT_REMIND = 300
EXAMS = ("JEE", "NEET")
NIGHT_SUBJECTS = {"JEE": ("Physics", "Chemistry", "Mathematics"), "NEET": ("Physics", "Chemistry", "Biology")}
NIGHT_LABEL = {"JEE": "PCM Mixed", "NEET": "PCB Mixed"}


@router.get("/reminder")
async def reminder(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """REQ-396: the 7:55 pm in-app reminder for a seat holder (the app asks while it is open)."""
    uid = await player(authorization, x_guest_id)
    n = await db()["rf_notices"].find_one({"uid": uid, "kind": "cup_night", "done": False, "expires_ts": {"$gt": time.time()}}, {"_id": 0}, sort=[("ts", -1)])
    return {"notice": {"id": n["id"], "time_label": n["night"]["time_label"], "start_ts": n["night"]["start_ts"], "exam": n["night"]["exam"]} if n else None}


@router.post("/reminder/{nid}/done")
async def reminder_done(nid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    await db()["rf_notices"].update_one({"id": nid, "uid": uid}, {"$set": {"done": True}})
    return {"ok": True}


def night_id(t: dict, exam: str) -> str:
    return f"{t['base']}-{exam}"


def seat_key(nid: str, uid: str) -> str:
    return f"{nid}:{uid}"


async def draw(nid: str, exam: str, t: dict) -> None:
    """8 pm: everybody with a seat is drawn into cups of up to 16 (evenly split); practice rivals fill the empty seats."""
    n = await db()["rf_cup_nights"].find_one({"_id": nid})
    if not n.get("groups_ready"):
        uids = [s["uid"] for s in await db()["rf_night_seats"].find({"night": nid}, {"_id": 0, "uid": 1}).sort("uid", 1).to_list(None)]
        busy = set()
        async for c in db()["rf_cups"].find({"players.uid": {"$in": uids}, "status": {"$in": ACTIVE}, "night": {"$ne": nid}}, {"_id": 0, "players.uid": 1}):
            busy |= {p["uid"] for p in c["players"]} & set(uids)
        drawn = [u for u in uids if u not in busy]
        random.Random(nid).shuffle(drawn)
        k, at, ops = -(-len(drawn) // NIGHT_SEATS), 0, []
        for i in range(k):
            size = len(drawn) // k + (1 if i < len(drawn) % k else 0)
            ops += [UpdateOne({"_id": seat_key(nid, u)}, {"$set": {"group": i + 1, "pos": pos}}) for pos, u in enumerate(drawn[at:at + size])]
            at += size
        ops += [UpdateOne({"_id": seat_key(nid, u)}, {"$set": {"missed": True}}) for u in uids if u in busy]  # REQ-394, told on the Cup Night page
        if ops:
            await db()["rf_night_seats"].bulk_write(ops, ordered=False)
        n = await db()["rf_cup_nights"].find_one_and_update({"_id": nid}, {"$set": {"groups_ready": True, "groups": k, "seated": len(drawn)}}, return_document=AFTER)
    picks = [{"subject": s, "chapter": None} for s in NIGHT_SUBJECTS[exam]]
    scope = scope_fields(picks, exam, NIGHT_LABEL[exam])

    async def open_cup(no):
        cid = f"night-{nid}-{no}"
        if not await db()["rf_cups"].find_one({"id": cid}, {"_id": 1}):
            uids = [s["uid"] for s in await db()["rf_night_seats"].find({"night": nid, "group": no}, {"_id": 0, "uid": 1, "pos": 1}).sort("pos", 1).to_list(NIGHT_SEATS)]
            if not uids:
                return
            now = time.time()
            await insert({"id": cid, "kind": "open", "night": nid, "night_no": no, "size": 4 if len(uids) <= 4 else 8 if len(uids) <= 8 else 16, "host_uid": uids[0], **scope,
                          "status": "open", "created_ts": now, "expires_ts": now, "gang_id": None, "invites": [], "players": [await seat(u) for u in uids],
                          "spectators": [], "rounds": [], "round": -1})
        await settle(await fresh(cid))  # the lobby is already over: the draw is made and round 1 starts
        await db()["rf_night_seats"].update_many({"night": nid, "group": no}, {"$set": {"cup": cid}})

    for res in await asyncio.gather(*(open_cup(no) for no in range(1, n.get("groups", 0) + 1)), return_exceptions=True):
        if isinstance(res, Exception):
            log.warning("cup night seating failed: %s", res)
    await db()["rf_cup_nights"].update_one({"_id": nid}, {"$set": {"status": "seated", "cups_n": n.get("groups", 0), "seated_ts": time.time()}})


async def night_tick() -> None:
    """Every 3 s on the server: the 7:55 pm reminder, then the 8 pm draw, even if nobody has the app open (REQ-393, REQ-396)."""
    now = time.time()
    t = await tonight(now)
    for exam in EXAMS:
        nid = night_id(t, exam)
        n = await db()["rf_cup_nights"].find_one({"_id": nid}, {"_id": 1, "status": 1, "reminded": 1, "seating_ts": 1})
        if not n:
            continue
        start = t["start"]
        if n.get("status") == "open" and not n.get("reminded") and 0 < start - now <= NIGHT_REMIND:
            if await db()["rf_cup_nights"].find_one_and_update({"_id": nid, "status": "open", "reminded": {"$ne": True}}, {"$set": {"reminded": True}}):
                rows = [{"id": str(uuid.uuid4()), "uid": s["uid"], "kind": "cup_night", "ts": now, "done": False, "expires_ts": start + 120,
                         "night": {"id": nid, "exam": exam, "start_ts": start, "time_label": t["time_label"]}}
                        async for s in db()["rf_night_seats"].find({"night": nid}, {"_id": 0, "uid": 1})]
                if rows:
                    await db()["rf_notices"].insert_many(rows)
        if now >= start and n.get("status") == "open":
            if await db()["rf_cup_nights"].find_one_and_update({"_id": nid, "status": "open"}, {"$set": {"status": "seating", "seating_ts": now, "start_ts": start}}):
                await draw(nid, exam, t)
        elif n.get("status") == "seating" and now - n.get("seating_ts", now) > 60:  # the draw stopped half-way: finish it
            if await db()["rf_cup_nights"].find_one_and_update({"_id": nid, "status": "seating", "seating_ts": n.get("seating_ts")}, {"$set": {"seating_ts": now}}):
                await draw(nid, exam, t)


async def night_guard(uid: str) -> None:
    """REQ-395: in the last 15 minutes before Cup Night, a player with a seat stays free for it."""
    now = time.time()
    t = await tonight(now)
    if not 0 < t["start"] - now <= NIGHT_GUARD:
        return
    for exam in EXAMS:
        nid = night_id(t, exam)
        if await db()["rf_night_seats"].find_one({"_id": seat_key(nid, uid)}, {"_id": 1}) and await db()["rf_cup_nights"].find_one({"_id": nid, "status": "open"}, {"_id": 1}):
            raise HTTPException(409, f"Cup Night starts at {t['time_label']} and your seat is waiting. Leave Cup Night first to play another cup now.")


async def night_view(uid: str, exam: str) -> dict:
    now = time.time()
    t = await tonight(now)
    nid, start = night_id(t, exam), t["start"]
    if now >= start:  # a look at the right moment draws at once (the tick does it within 3 s anyway)
        n0 = await db()["rf_cup_nights"].find_one({"_id": nid}, {"status": 1})
        if n0 and n0.get("status") == "open":
            try:
                await asyncio.wait_for(night_tick(), timeout=3)
            except Exception:  # noqa: BLE001
                pass
    n = await db()["rf_cup_nights"].find_one({"_id": nid}, {"_id": 0}) or {"status": "open"}
    mine_seat = await db()["rf_night_seats"].find_one({"_id": seat_key(nid, uid)}, {"cup": 1, "missed": 1})  # "_id" kept: a seat without a cup yet must not read as "no seat"
    fids = [e["fid"] for e in await db()["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).to_list(500)]
    seated = [s["uid"] for s in await db()["rf_night_seats"].find({"_id": {"$in": [seat_key(nid, f) for f in fids]}}, {"_id": 0, "uid": 1}).to_list(12)] if fids else []
    friends = [{"pid": p.get("pid"), "name": p.get("name") or "Player", "level": level_of(p.get("xp", 0)), "crown": crown_of(p)}
               for p in await db()["rf_profiles"].find({"uid": {"$in": seated}}, {"_id": 0}).to_list(12)]
    cups, my_cup = [], (mine_seat or {}).get("cup")
    if n.get("status") in ("seating", "seated"):
        rows = await db()["rf_cups"].find({"night": nid}, {"_id": 0}).sort("night_no", 1).limit(20).to_list(20)
        if my_cup and all(c["id"] != my_cup for c in rows):
            own = await fresh(my_cup)
            rows = [own] + rows if own else rows
        for c in rows:
            champ = next((p for p in c["players"] if p["uid"] == c.get("champion")), None)
            left = len(c["rounds"][c["round"]]) if c["status"] == "live" and c.get("rounds") and 0 <= c["round"] < len(c["rounds"]) else 0
            cups.append({"id": c["id"], "no": c.get("night_no"), "size": c["size"], "status": c["status"], "code": c.get("code"), "mine": c["id"] == my_cup,
                         "real_players": sum(not p.get("bot") for p in c["players"]), "round": ROUND_NAMES.get(left) if left else None,
                         "champion": {"name": champ["name"], "bot": bool(champ.get("bot")), "you": champ["uid"] == uid, "crown": champ.get("crown")} if champ else None})
    phase = "soon" if now < t["doors"] else "doors" if now < start else "live"
    count = n["seated"] if n.get("status") == "seated" and "seated" in n else await db()["rf_night_seats"].count_documents({"night": nid})
    return {"day": t["day"], "exam": exam, "now": now, "start_ts": start, "doors_ts": t["doors"], "next_ts": start + 86400, "phase": phase, "status": n.get("status", "open"),
            "time_label": t["time_label"], "doors_label": t["doors_label"], "joined": bool(mine_seat), "missed": bool((mine_seat or {}).get("missed")), "count": count,
            "friends": friends, "my_cup": my_cup, "cups": cups, "cups_total": max(n.get("cups_n") or n.get("groups") or 0, len(cups)), "label": NIGHT_LABEL[exam],
            "cards": CUP_CARDS, "seats": NIGHT_SEATS, "qa_clock": t["qa"]}


@router.get("/night")
async def night(exam: Literal["JEE", "NEET"] = "JEE", authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Tonight's Cup Night: the countdown, who is in (your friends first), and after 8 pm the cups with their champions."""
    return await night_view(await player(authorization, x_guest_id), exam)


@router.post("/night/join")
async def night_join(data: ExamIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    now = time.time()
    t = await tonight(now)
    if now >= t["start"]:
        raise HTTPException(409, f"Tonight's Cup Night has started. The next one is tomorrow at {t['time_label']}.")
    if now < t["doors"]:
        raise HTTPException(409, f"Doors open at {t['doors_label']}. Come back then to take your seat.")
    if await db()["rf_cups"].find_one({"players.uid": uid, "status": {"$in": ACTIVE}}, {"_id": 1}):
        raise HTTPException(409, "Finish the cup you are in first.")
    nid = night_id(t, data.exam)
    if await db()["rf_cup_nights"].find_one({"_id": nid, "status": {"$ne": "open"}}, {"_id": 1}):  # already drawn (only a moved QA clock gets here)
        raise HTTPException(409, f"Tonight's Cup Night has started. The next one is tomorrow at {t['time_label']}.")
    other = night_id(t, "NEET" if data.exam == "JEE" else "JEE")
    if await db()["rf_night_seats"].find_one({"_id": seat_key(other, uid)}, {"_id": 1}):  # one seat a night
        await db()["rf_night_seats"].delete_one({"_id": seat_key(other, uid)})
    await db()["rf_cup_nights"].update_one({"_id": nid}, {"$setOnInsert": {"status": "open", "start_ts": t["start"], "exam": data.exam, "day": t["day"]}}, upsert=True)
    await db()["rf_night_seats"].update_one({"_id": seat_key(nid, uid)}, {"$setOnInsert": {"night": nid, "uid": uid, "ts": now}}, upsert=True)
    return await night_view(uid, data.exam)


@router.post("/night/leave")
async def night_leave(data: ExamIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    t = await tonight(time.time())
    if time.time() >= t["start"]:
        raise HTTPException(409, "Cup Night has started. Leaving a match now counts as a loss.")
    nid = night_id(t, data.exam)
    if await db()["rf_cup_nights"].find_one({"_id": nid, "status": {"$ne": "open"}}, {"_id": 1}):  # drawn: the seat is in a group now
        raise HTTPException(409, "Cup Night has started. Leaving a match now counts as a loss.")
    await db()["rf_night_seats"].delete_one({"_id": seat_key(nid, uid)})  # the player's own seat, given back on request
    await db()["rf_notices"].update_many({"uid": uid, "kind": "cup_night", "done": False}, {"$set": {"done": True}})  # no seat, no reminder
    return await night_view(uid, data.exam)


