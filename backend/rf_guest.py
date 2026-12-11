"""Rapid Fire guests (owner, 7 Dec 2026: Rapid Fire never asks anyone to sign in; plan/plan.md "Rapid Fire bina sign-in").

A guest is a player with no JEELIVE.AI account, shown everywhere as "Guest N". N comes from one counter that only goes
up, so a number is never given twice. The device keeps a random secret (never in a link, never in a log); only its
SHA-256 is kept here. The same secret brings back the same guest and number, so a browser or an app install keeps its
Guest number, also after a sign-out. Signing in or up is a fresh start: the guest's games stay with the Guest number.

A guest gets the same short Rapid Fire grant as a student (rf_access, marked `guest: True`); the guard in rf_access.py
keeps friends, gangs, Dream, Mission and notifications for students. One network may make GUESTS_PER_HOUR new guests
in an hour; coming back with a kept secret is never limited. Every score is still worked out by the server from the
answer key (sprints.finish, duels, daily, cups), for guests as for students.
"""
import hashlib
import re
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from client_ip import client_ip
from rf_access import token_digest
from social import make_pid

GUESTS_PER_HOUR = 60  # new guests per network per hour (a school or a mobile network shares one address)
GRANT_MINUTES = 15  # the same life as a student's grant
PREFIX = "guest-"
_SECRET = re.compile(r"^[A-Za-z0-9_-]{40,64}$")
UNKNOWN = "This guest is not known here any more. A new guest is made."
BUSY = "Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo."


def guest_name(n: int) -> str:
    return f"Guest {n:,}"


def is_guest(uid) -> bool:
    return isinstance(uid, str) and uid.startswith(PREFIX)


class GuestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    secret: str | None = Field(default=None, max_length=128)


async def ensure_indexes(db):
    await db.rf_guests.create_index("digest", unique=True)
    await db.rf_guests.create_index("n", unique=True)
    await db.rf_guest_nets.create_index("until", expireAfterSeconds=0)


def make_router(db):
    r = APIRouter(prefix="/rf")

    async def grant(guest: dict) -> dict:
        token = secrets.token_urlsafe(32)
        expiry = datetime.now(timezone.utc) + timedelta(minutes=GRANT_MINUTES)
        await db.rf_access.insert_one({"digest": token_digest(token), "uid": guest["_id"], "sid": "", "guest": True, "expires_at": expiry})
        return {"token": token, "user_id": guest["_id"], "expires_at": expiry.isoformat(), "guest": {"n": guest["n"], "name": guest_name(guest["n"])}}

    async def room_on(request: Request):
        """One more new guest from this network in this hour, or 429. The address itself is never kept, only a hash."""
        net = hashlib.sha256(("rf-guest-net:" + client_ip(request)).encode()).hexdigest()[:32]
        hour = int(time.time() // 3600)
        until = datetime.fromtimestamp((hour + 2) * 3600, timezone.utc)
        for _ in range(2):  # two first guests of the hour at the same moment: the second one counts on the first one's row
            try:
                row = await db.rf_guest_nets.find_one_and_update({"_id": f"{net}:{hour}"}, {"$inc": {"made": 1}, "$setOnInsert": {"until": until}},
                                                                 upsert=True, return_document=ReturnDocument.AFTER)
                break
            except DuplicateKeyError:
                continue
        else:
            raise HTTPException(503, "Please retry.")
        if row["made"] > GUESTS_PER_HOUR:
            raise HTTPException(429, BUSY, headers={"Retry-After": str((hour + 1) * 3600 - int(time.time()))})

    @r.post("/guest")
    async def guest(data: GuestRequest, request: Request):
        now = datetime.now(timezone.utc)
        if data.secret is not None:
            g = await db.rf_guests.find_one({"digest": token_digest(data.secret)}) if _SECRET.match(data.secret) else None
            if not g or g.get("moved_to"):  # a guest whose play moved to an account (wc_guest_move.py) is not brought back
                raise HTTPException(401, UNKNOWN)
            await db.rf_guests.update_one({"_id": g["_id"]}, {"$set": {"seen_at": now}})
            return await grant(g)
        await room_on(request)
        n = (await db.rf_counters.find_one_and_update({"_id": "guest"}, {"$inc": {"n": 1}}, upsert=True, return_document=ReturnDocument.AFTER))["n"]
        secret, gid = secrets.token_urlsafe(32), PREFIX + secrets.token_hex(8)
        g = {"_id": gid, "n": n, "digest": token_digest(secret), "created_at": now, "seen_at": now}
        await db.rf_guests.insert_one(g)
        # The name every board shows. `chosen_name` is what social.public_name reads first, and the guard below the
        # guest's own grant keeps the name doors shut, so "Guest N" is the guest's name for good.
        name = guest_name(n)
        await db.rf_profiles.update_one({"uid": gid}, {"$set": {"pid": make_pid(gid), "chosen_name": name, "name": name, "guest": True, "seen_ts": time.time()}}, upsert=True)
        return {**await grant(g), "secret": secret}

    return r
