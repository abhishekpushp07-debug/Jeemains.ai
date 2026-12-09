"""Contacts: "Dost dhundo" on the Mission tab, the server side (8 Dec 2026). Owner's choice: on for every student on
both phones from the first day, with a switch per phone (app_switches.CONTACTS) so either can be turned off without a
new build ("Apple reject kare to hata denge"). The student's own yes is enough, also under 18.

Doors (under /api/rf/, so rf_access.py checks the student's own Rapid Fire pass and writes X-RF-User; a guest gets
403 students_only, never these):
  GET  /api/rf/contacts               the student's state: is it on for their phone, their yes, how many kept, friends found
  POST /api/rf/contacts/consent       {version, platform}: the student said yes after reading the whole sheet (kept as history)
  POST /api/rf/contacts/batch         {version, platform, contacts: [{number, name}], up to 500}: kept
  POST /api/rf/contacts/friend        {pid}: a contact who is on JEELIVE becomes a Rapid Fire friend
  POST /api/rf/contacts/stop          "Contacts band karo": the yes is withdrawn and numbers and names are wiped

What is kept, in `app_contacts`, one row per (student, number):
  - Indian mobile numbers only (10 digits starting 6-9; +91, 91 and 0 in front are taken away). Anything else is not kept.
  - The number and the name the student saved it under, sealed with AES-GCM under a key made from this server's
    CEO_API_TOKEN (its own key: not the one of student_numbers.py). Without a token nothing is kept.
  - `hash`: the same keyed check value Rapid Fire profiles carry (social.phone_hash), so a contact is found on JEELIVE
    without comparing plain numbers.
  - At most 5,000 a day for one student (`app_contact_days`).
The yes and the stop are rows in `app_contact_consent` (version, platform, time). Stopping, and deleting the account,
wipe the number, the name and the check value from every row of that student; the rows stay without them
(owner: nothing is deleted from the database). A number is never written to a log or sent to another student: a
student sees only their own contacts' names and the Rapid Fire cards of those already on JEELIVE.
"""
import base64
import hashlib
import os
import re
import time
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument, UpdateOne
from pymongo.errors import BulkWriteError

import app_switches
import social

VERSION = "c1"  # the words of the sheet the student said yes to (frontend src/contacts/copy.ts); a new text = a new version
AAD = b"app_contacts"
BATCH = 500
DAY_MOST = 5000
FRIENDS_MOST = 200
IST = timezone(timedelta(hours=5, minutes=30))
NO_STORE = {"Cache-Control": "no-store"}
OFF = "Contacts abhi band hain."


def _key():
    """(key, key id) made from CEO_API_TOKEN, or (None, "") when it is not set."""
    token = os.environ.get("CEO_API_TOKEN", "").strip()
    if not token:
        return None, ""
    key = hashlib.sha256(b"jeelive app_contacts v1|" + token.encode()).digest()
    return key, hashlib.sha256(b"kid|" + key).hexdigest()[:12]


def seal(key: bytes, text: str) -> str:
    nonce = os.urandom(12)
    return base64.b64encode(nonce + AESGCM(key).encrypt(nonce, text.encode(), AAD)).decode()


def opened(row: dict, field: str) -> Optional[str]:
    """A sealed field in plain text (for the student's own list and the CEO API only); None if it cannot be opened."""
    key, kid = _key()
    if not key or not row.get(field) or row.get("kid") != kid:
        return None
    try:
        raw = base64.b64decode(row[field])
        return AESGCM(key).decrypt(raw[:12], raw[12:], AAD).decode()
    except Exception:
        return None


def indian_mobile(raw) -> str:
    """The 10-digit Indian mobile number in `raw`, or "" when it is not one."""
    d = re.sub(r"[\s().\-]", "", raw) if isinstance(raw, str) else ""
    if d.startswith("+91"):
        d = d[3:]
    elif len(d) == 12 and d.startswith("91"):
        d = d[2:]
    elif len(d) == 11 and d.startswith("0"):
        d = d[1:]
    return d if re.fullmatch(r"[6-9][0-9]{9}", d) else ""


class Consent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: str = Field(max_length=8)
    platform: Literal["android", "ios"]


class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    number: str = Field(max_length=40)
    name: str = Field(default="", max_length=200)


class Batch(Consent):
    contacts: list[Contact] = Field(min_length=1, max_length=BATCH)


class Pid(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pid: str = Field(pattern=r"^P[0-9A-F]{8}$")


async def mode_for(db, uid: str, platform: str) -> bool:
    """Whether contacts are on for this student on this phone (app_switches.CONTACTS: off / test / everyone)."""
    mode = app_switches.CONTACTS.get(platform, "off")
    if mode == "everyone":
        return True
    if mode != "test":
        return False
    p = await db.rf_profiles.find_one({"uid": uid}, {"_id": 0, "name": 1, "display_name": 1}) or {}
    return uid.startswith("TEST") or any(str(p.get(k) or "").startswith("TEST") for k in ("name", "display_name"))


async def said_yes(db, uid: str) -> Optional[dict]:
    """The student's latest yes, if it is for this sheet's words and was not withdrawn since."""
    last = await db.app_contact_consent.find_one({"uid": uid}, {"_id": 0, "action": 1, "version": 1, "ts": 1}, sort=[("ts", -1)])
    return last if last and last["action"] == "yes" and last.get("version") == VERSION else None


async def erase(db, uid: str, why: str = "stop") -> int:
    """Numbers, names and check values wiped from every row of the student; the rows stay without them."""
    now = time.time()
    await db.app_contact_consent.insert_one({"uid": uid, "action": why, "ts": now})
    wiped = await db.app_contacts.update_many({"uid": uid, "wiped_ts": {"$exists": False}},
                                              {"$unset": {"number": "", "name": "", "hash": "", "kid": ""}, "$set": {"wiped_ts": now}})
    return wiped.modified_count


async def friends_found(db, uid: str) -> list:
    """The student's kept contacts who are on JEELIVE: their Rapid Fire card, the name the student saved, and whether
    they are friends already. Blocked players either way are left out."""
    rows = await db.app_contacts.find({"uid": uid, "hash": {"$exists": True}}, {"_id": 0, "hash": 1, "name": 1, "kid": 1}).to_list(DAY_MOST * 4)
    saved = {r["hash"]: r for r in rows}
    if not saved:
        return []
    blocked = await social.blocked_uids(db, uid)
    found = []
    hashes = list(saved)
    for i in range(0, len(hashes), 1000):
        async for p in db.rf_profiles.find({"phone_hash": {"$in": hashes[i:i + 1000]}, "uid": {"$ne": uid}}):
            if p["uid"] not in blocked and p.get("pid"):
                found.append(p)
    friends = {f["fid"] for f in await db.rf_friends.find({"uid": uid, "fid": {"$in": [p["uid"] for p in found]}}, {"_id": 0, "fid": 1}).to_list(None)}
    out = [{**social.card(p), "friend": p["uid"] in friends, "saved_as": opened(saved[p["phone_hash"]], "name")} for p in found]
    out.sort(key=lambda c: (not c["online"], c["friend"], (c.get("saved_as") or c["name"]).lower()))
    return out[:FRIENDS_MOST]


def make_router(db, rf_user):
    r = APIRouter(prefix="/rf/contacts")

    @r.get("")
    async def state(platform: Literal["android", "ios"], x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        yes = await said_yes(db, uid)
        last = await db.app_contacts.find_one({"uid": uid, "hash": {"$exists": True}}, {"_id": 0, "last_ts": 1}, sort=[("last_ts", -1)])
        return JSONResponse({"on": await mode_for(db, uid, platform), "version": VERSION, "consent": yes and {"version": yes["version"], "ts": yes["ts"]},
                             "kept": await db.app_contacts.count_documents({"uid": uid, "hash": {"$exists": True}}),
                             "last_ts": (last or {}).get("last_ts"), "friends": await friends_found(db, uid) if yes else []}, headers=NO_STORE)

    @r.post("/consent")
    async def consent(data: Consent, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        if not await mode_for(db, uid, data.platform):
            raise HTTPException(403, OFF)
        if data.version != VERSION:
            raise HTTPException(409, "Please read the new words first.")
        now = time.time()
        await db.app_contact_consent.insert_one({"uid": uid, "action": "yes", "version": data.version, "platform": data.platform, "ts": now})
        return JSONResponse({"version": data.version, "ts": now}, headers=NO_STORE)

    @r.post("/batch")
    async def batch(data: Batch, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        if not await mode_for(db, uid, data.platform):
            raise HTTPException(403, OFF)
        if data.version != VERSION or not await said_yes(db, uid):
            raise HTTPException(409, "Please say yes on the contacts sheet first.")
        key, kid = _key()
        if not key:
            raise HTTPException(503, OFF)
        day = datetime.now(IST).strftime("%Y-%m-%d")
        used = (await db.app_contact_days.find_one({"_id": f"{uid}:{day}"}) or {}).get("n", 0)
        left = DAY_MOST - used
        if left <= 0:
            return JSONResponse({"kept": 0, "skipped": len(data.contacts), "left_today": 0}, headers=NO_STORE)
        good = {}
        for c in data.contacts:
            number = indian_mobile(c.number)
            if number and number not in good:
                good[number] = re.sub(r"\s+", " ", c.name).strip()[:60]
        if not good:
            return JSONResponse({"kept": 0, "skipped": len(data.contacts), "left_today": left}, headers=NO_STORE)
        # The day's count is reserved in one step before anything is written, so two sends at the same moment can never
        # pass 5,000 together; what this send cannot use is given back at once.
        want = len(good)
        days_id = {"_id": f"{uid}:{day}"}
        after = await db.app_contact_days.find_one_and_update(days_id, {"$inc": {"n": want}, "$setOnInsert": {"uid": uid, "day": day}},
                                                              upsert=True, return_document=ReturnDocument.AFTER)
        before = after["n"] - want
        allowed = max(0, min(want, DAY_MOST - before))
        if allowed < want:
            await db.app_contact_days.update_one(days_id, {"$inc": {"n": allowed - want}})
        take = list(good.items())[:allowed]
        now = time.time()
        ops = []
        for number, name in take:
            fields = {"number": seal(key, number), "name": seal(key, name) if name else None, "kid": kid, "platform": data.platform, "last_ts": now}
            ops.append(UpdateOne({"uid": uid, "hash": await social.phone_hash(db, number)}, {"$set": fields, "$setOnInsert": {"first_ts": now}}, upsert=True))
        if ops:
            try:
                await db.app_contacts.bulk_write(ops, ordered=False)
            except BulkWriteError as e:  # two sends at once with the same number: that row is kept by the other one
                if any(w.get("code") != 11000 for w in e.details.get("writeErrors", [])) or e.details.get("writeConcernErrors"):
                    await db.app_contact_days.update_one(days_id, {"$inc": {"n": -len(ops)}})
                    raise
        return JSONResponse({"kept": len(ops), "skipped": len(data.contacts) - len(ops), "left_today": max(0, DAY_MOST - before - len(ops))}, headers=NO_STORE)

    @r.post("/friend")
    async def friend(data: Pid, x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        p = await db.rf_profiles.find_one({"pid": data.pid}) if await said_yes(db, uid) else None
        if not p or p["uid"] == uid or not p.get("phone_hash") or not await db.app_contacts.find_one({"uid": uid, "hash": p["phone_hash"]}, {"_id": 1}):
            raise HTTPException(404, "Ye dost aapke contacts mein nahi mila.")
        if await social.blocked_between(db, uid, p["uid"]):
            raise HTTPException(403, "Ye player abhi dost nahi ban sakta.")
        await social.make_friends(db, uid, p["uid"], via="contacts")
        return JSONResponse({"friend": social.card(p)}, headers=NO_STORE)

    @r.post("/stop")
    async def stop(x_rf_user: Optional[str] = Header(None)):
        uid = rf_user(x_rf_user)
        return JSONResponse({"wiped": await erase(db, uid)}, headers=NO_STORE)

    return r


async def ensure_indexes(db):
    # One row per (student, number) while it is kept; wiped rows carry no hash and stay as records.
    await db.app_contacts.create_index([("uid", 1), ("hash", 1)], unique=True, partialFilterExpression={"hash": {"$exists": True}})
    await db.app_contacts.create_index("hash", sparse=True)  # CEO: numbers known by most students
    await db.app_contacts.create_index("first_ts")  # CEO: per day
    await db.app_contact_consent.create_index([("uid", 1), ("ts", -1)])
    await db.app_contact_consent.create_index("ts")
