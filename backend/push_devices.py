"""Which phones get JEELIVE notifications (Phase 2, 30 Nov 2026): Mongo `push_devices`, one row per phone address.

A phone joins only after the student taps "Notifications on karo" (the Home card or Account) and allows them. From then
on it says its address again after a sign-in and now and then on an app open: POST /api/rf/push/device, behind the Rapid
Fire grant, so the account is always the one the website verified (rf_access.py), never what the phone says.
Turning them off in Account, signing out, an address Google / Apple call gone, and account deletion switch the row off
(`on: false`); a dead address and deletion also take the address off the row, deletion the account too. Nothing is
ever deleted from the database.

The row: key (sha256 of the address), token (the address, needed to send; never logged, never sent to any phone),
platform (android | ios), uid, on, env (iPhone: production | sandbox), app (the app's version), created_ts, seen_ts,
off_ts, off_why (student | signed_out | dead | deleted | too_many)."""
import hashlib
import re
import time
from typing import Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from rf_access import rf_user

MOST_PHONES = 10  # an account's phones that stay on; one more switches its longest-unused phone off


class Device(BaseModel):
    model_config = ConfigDict(extra="ignore")
    platform: Literal["android", "ios"]
    token: str = Field(min_length=20, max_length=4096)
    app: str = Field(default="", max_length=40)


class Off(BaseModel):
    model_config = ConfigDict(extra="ignore")
    token: str = Field(min_length=20, max_length=4096)
    why: Literal["student", "signed_out"] = "student"


def key_of(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def clean(platform: str, token: str) -> str:
    token = token.strip()
    if platform == "ios":
        token = re.sub(r"[<>\s]", "", token).lower()
        ok = re.fullmatch(r"[0-9a-f]{64,200}", token)
    else:
        ok = re.fullmatch(r"[A-Za-z0-9_:\-.]{20,4096}", token)
    if not ok:
        raise HTTPException(400, "This phone's notification address could not be read.")
    return token


def make_router(db):
    router = APIRouter(prefix="/rf/push")

    @router.post("/device")
    async def device(data: Device, x_rf_user: str | None = Header(default=None)):
        uid = rf_user(x_rf_user)
        token = clean(data.platform, data.token)
        now = time.time()
        await db.push_devices.update_one(
            {"key": key_of(token)},
            {"$set": {"token": token, "platform": data.platform, "uid": uid, "on": True, "seen_ts": now, "app": data.app[:40]},
             "$setOnInsert": {"created_ts": now, "env": "production"}, "$unset": {"off_ts": "", "off_why": ""}},
            upsert=True)
        extra = await db.push_devices.find({"uid": uid, "on": True}, {"_id": 0, "key": 1}).sort("seen_ts", -1).skip(MOST_PHONES).to_list(100)
        if extra:
            await db.push_devices.update_many({"key": {"$in": [e["key"] for e in extra]}}, {"$set": {"on": False, "off_ts": now, "off_why": "too_many"}})
        return {"ok": True}

    @router.post("/device/off")
    async def device_off(data: Off, x_rf_user: str | None = Header(default=None)):
        uid = rf_user(x_rf_user)
        await db.push_devices.update_one({"key": key_of(data.token.strip()), "uid": uid},
                                         {"$set": {"on": False, "off_ts": time.time(), "off_why": data.why}})
        return {"ok": True}

    return router


async def turn_off_account(db, uid: str) -> int:
    """Account deletion: the account's phones get nothing more, and the rows keep neither the account nor the address."""
    done = await db.push_devices.update_many({"uid": uid}, {"$set": {"on": False, "off_ts": time.time(), "off_why": "deleted"}, "$unset": {"uid": "", "token": ""}})
    return done.modified_count


async def mark(db, key: str, result: str, env_now: str | None = None, env_was: str | None = None):
    """After a send: a dead address switches its phone off (and is not kept); an iPhone that answered on the other Apple
    host keeps that host."""
    if result == "dead":
        await db.push_devices.update_one({"key": key, "on": True}, {"$set": {"on": False, "off_ts": time.time(), "off_why": "dead"}, "$unset": {"token": ""}})
    elif result == "ok" and env_now and env_now != env_was:
        await db.push_devices.update_one({"key": key}, {"$set": {"env": env_now}})


def audience_pipeline(exam: str | None) -> list:
    """The phones that are on: all of them, or those of one exam's students (the exam in app_students, student_numbers.py)."""
    steps = [{"$match": {"on": True}}]
    if exam:
        steps += [{"$lookup": {"from": "app_students", "localField": "uid", "foreignField": "uid", "as": "s"}},
                  {"$match": {"s.exam": exam}}]
    return steps + [{"$project": {"_id": 0, "key": 1, "token": 1, "platform": 1, "env": 1}}]


async def counts(db) -> dict:
    by_platform = {r["_id"]: r["n"] async for r in await db.push_devices.aggregate([{"$match": {"on": True}}, {"$group": {"_id": "$platform", "n": {"$sum": 1}}}])}
    by_exam = [{"exam": r["_id"], "phones": r["n"]} async for r in await db.push_devices.aggregate([
        {"$match": {"on": True}}, {"$lookup": {"from": "app_students", "localField": "uid", "foreignField": "uid", "as": "s"}},
        {"$group": {"_id": {"$ifNull": [{"$arrayElemAt": ["$s.exam", 0]}, None]}, "n": {"$sum": 1}}}, {"$sort": {"n": -1}}]) if r["_id"]]
    return {"total": sum(by_platform.values()), "android": by_platform.get("android", 0), "ios": by_platform.get("ios", 0), "by_exam": by_exam}


async def ensure_indexes(db):
    await db.push_devices.create_index("key", unique=True)
    await db.push_devices.create_index([("uid", 1), ("on", 1)])
    await db.push_devices.create_index([("on", 1), ("platform", 1)])
    await db.push_sends.create_index("id", unique=True)
    await db.push_sends.create_index([("at", -1)])
    # The owner's test send finds the account by its mobile number's check value (student_numbers.py keeps it).
    await db.app_students.create_index("phone_mac", sparse=True)
