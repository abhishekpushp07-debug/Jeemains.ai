"""Contacts A2: the CEO dashboard's view of "Dost dhundo" (8 Dec 2026). GET /api/ceo/contacts, CEO bearer token only.

?from=&to= are India's dates (by default the last 30 days), ?top= how many numbers to list (at most 200), and
include_test=1 keeps TEST students in. This is the only place a contact's number is opened (contacts.py says how
they are kept). Read only:
  totals   students whose yes is standing, students who stopped, contacts kept, different numbers kept, and how many of
           those numbers are already JEELIVE students
  rows     per India day: yes given, stops, contacts first kept, students who sent contacts
  top      the numbers kept by most students: the number, how many students have it, and whether it is already a
           JEELIVE student (with that student's Rapid Fire name)
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse

import contacts
import social
from ceo_api import _auth, _days, _window
from owner_panel import NO_STORE
from rf_numbers import IST_DAY, students

TOP_MOST = 200


async def numbers(db, days: list[str], who: dict, top: int) -> dict:
    start, end = _window(days)
    kept = {"hash": {"$exists": True}, "uid": who}

    async def per_day(collection, match: dict, ts: str, key=None) -> dict:
        day = {"$dateToString": {**IST_DAY, "date": {"$toDate": {"$multiply": [f"${ts}", 1000]}}}}
        group = [{"$group": {"_id": {"d": day, "k": f"${key}"}}}, {"$group": {"_id": "$_id.d", "n": {"$sum": 1}}}] if key else [{"$group": {"_id": day, "n": {"$sum": 1}}}]
        return {r["_id"]: r["n"] async for r in await collection.aggregate([{"$match": {**match, ts: {"$gte": start, "$lt": end}}}, *group], allowDiskUse=True)}

    said = await per_day(db.app_contact_consent, {"action": "yes", "uid": who}, "ts")
    stops = await per_day(db.app_contact_consent, {"action": {"$in": ["stop", "deleted"]}, "uid": who}, "ts")  # account deletion stops too
    added = await per_day(db.app_contacts, {"uid": who}, "first_ts")
    senders = await per_day(db.app_contacts, {"uid": who}, "last_ts", "uid")
    latest = [r async for r in await db.app_contact_consent.aggregate([
        {"$match": {"uid": who}}, {"$sort": {"ts": -1}}, {"$group": {"_id": "$uid", "action": {"$first": "$action"}, "version": {"$first": "$version"}}},
        {"$group": {"_id": {"$cond": [{"$and": [{"$eq": ["$action", "yes"]}, {"$eq": ["$version", contacts.VERSION]}]}, "yes", "$action"]}, "n": {"$sum": 1}}}], allowDiskUse=True)]
    standing = {r["_id"]: r["n"] for r in latest}
    distinct = [r async for r in await db.app_contacts.aggregate([{"$match": kept}, {"$group": {"_id": "$hash"}}, {"$count": "n"}], allowDiskUse=True)]
    on_jeelive = [r async for r in await db.app_contacts.aggregate([
        {"$match": kept}, {"$group": {"_id": "$hash"}},
        {"$lookup": {"from": "rf_profiles", "localField": "_id", "foreignField": "phone_hash", "as": "p", "pipeline": [{"$project": {"_id": 1}}, {"$limit": 1}]}},
        {"$match": {"p.0": {"$exists": True}}}, {"$count": "n"}], allowDiskUse=True)]
    totals = {"students_yes": standing.get("yes", 0), "students_stopped": standing.get("stop", 0) + standing.get("deleted", 0),
              "contacts_kept": await db.app_contacts.count_documents(kept), "numbers": distinct[0]["n"] if distinct else 0,
              "numbers_on_jeelive": on_jeelive[0]["n"] if on_jeelive else 0}
    most = [r async for r in await db.app_contacts.aggregate([
        {"$match": kept}, {"$group": {"_id": "$hash", "students": {"$sum": 1}, "row": {"$first": "$_id"}}},
        {"$sort": {"students": -1, "_id": 1}}, {"$limit": top}], allowDiskUse=True)]
    rows = {r["_id"]: r for r in await db.app_contacts.find({"_id": {"$in": [m["row"] for m in most]}}, {"number": 1, "kid": 1}).to_list(None)}
    profiles = {p["phone_hash"]: p for p in await db.rf_profiles.find({"phone_hash": {"$in": [m["_id"] for m in most]}}).to_list(None)}
    listed = [{"number": contacts.opened(rows.get(m["row"], {}), "number"), "students": m["students"],
               "student": m["_id"] in profiles, "name": social.public_name(profiles[m["_id"]]) if m["_id"] in profiles else None} for m in most]
    return {"from": days[0], "to": days[-1], "version": contacts.VERSION, "totals": totals, "top": listed,
            "rows": [{"date": d, "yes": said.get(d, 0), "stops": stops.get(d, 0), "contacts_added": added.get(d, 0), "students_sent": senders.get(d, 0)} for d in days],
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def make_router(db):
    router = APIRouter()

    @router.get("/ceo/contacts")
    async def ceo_contacts(authorization: str = Header(default=""), from_: str = Query("", alias="from"), to: str = "",
                           top: int = Query(50, ge=1, le=TOP_MOST), include_test: int = 0):
        """Contacts kept through "Dost dhundo" (see this file's top)."""
        _auth(authorization)
        return JSONResponse(await numbers(db, _days(from_, to), await students(db, include_test), top), headers=NO_STORE)

    return router
