"""Witcircle NEET college data (plan version 9, phase 1.1, pocket 22): the owner's review of MCC's closing ranks.

Every opening and closing rank was read from MCC's own allotment lists (plan/witcircle/part11/mcc) and written under a
build in `wc_college_cutoffs`; `wc_college_builds` says which builds passed their checks. The newest passing build is the
one shown. The owner can look up any number with its document and page, and hold it: a held number disappears from every
tool at once (the tools read `held_keys`). A hold is never removed; turning it off is a new entry in its history, and
every hold is also written to `wc_college_log`. Nothing is deleted and no expiry is added.
"""
import re
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from exam_groups import require_active_exam

NO_STORE = {"Cache-Control": "no-store"}
# Plan v9: the five college tools open together only when MCC and all 36 states and union territories are covered,
# each by a checked build of its own counselling or by a sourced note (wc_college_notes: kind "no-data", or "in-mcc" for Delhi).
# A build covers its state only when each of 2024-2026 is in it or noted missing with the reason ("year-missing"), and each
# round the build itself lists as not found ("gaps": "2026 R2") is noted too ("round-missing", with its year and round).
YEARS = (2024, 2025, 2026)
STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
          "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha",
          "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
          "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
          "Ladakh", "Lakshadweep", "Puducherry"]
SEAT_CATS = {"OPEN", "OBC", "SC", "ST", "EWS", "OPEN-PWD", "OBC-PWD", "SC-PWD", "ST-PWD", "EWS-PWD"}


def key_of(row: dict) -> str:
    """A number's lasting name, the same in every build: year, round, college code, course, quota and seat category."""
    return f"{row['year']}:{row['round']}:{row['college']}:{row['course']}:{row['quota']}:{row['cat']}"


async def active_build(db, authority: str = "MCC"):
    return await db.wc_college_builds.find_one({"authority": authority, "ok": True}, sort=[("at", -1)])


def src_page(src: dict):
    """The page of a number's closing row: MCC and some states write it as "page", others as "page_of_close"; a build
    that kept only the closing row's serial has none (its document is still linked)."""
    return src.get("page", src.get("page_of_close"))


async def held_keys(db) -> set:
    return {h["_id"] async for h in db.wc_college_holds.find({"held": True}, {"_id": 1})}


async def whole(db, state: str, build: dict) -> bool:
    """Every year in the build or noted missing, and every round the build could not find noted."""
    notes = [n async for n in db.wc_college_notes.find({"state": state, "kind": {"$in": ["year-missing", "round-missing"]}})]
    years = set(build.get("years") or []) | {n.get("year") for n in notes if n["kind"] == "year-missing"}
    rounds = {f"{n.get('year')} {n.get('round')}" for n in notes if n["kind"] == "round-missing"}
    return set(YEARS) <= years and all(g in rounds for g in build.get("gaps") or [])


async def coverage(db) -> dict:
    """MCC and each state: covered by a checked, whole build, or by a sourced note that it has no counselling data of its own.
    A state with a checked build that is not yet whole shows "gaps"."""
    mcc = await active_build(db)
    noted = {n["state"] async for n in db.wc_college_notes.find({"kind": {"$in": ["no-data", "in-mcc"]}, "state": {"$in": STATES},
                                                                  "source.url": {"$exists": True}}, {"state": 1})}
    states = {}
    for s in STATES:
        b = await active_build(db, s)
        states[s] = "data" if b and await whole(db, s, b) else "note" if s in noted else "gaps" if b else None
    done = sum(1 for v in states.values() if v in ("data", "note"))
    return {"mcc": bool(mcc), "states": states, "covered": done, "of": len(STATES), "complete": bool(mcc) and done == len(STATES),
            "gaps": [s for s, v in states.items() if v == "gaps"]}


async def tools_open(db) -> bool:
    """Complete coverage, and the owner has turned the college tools on: coverage with sourced notes for missing rounds is not
    checking, so the five tools open on the owner's own release ("saare 36 states ke baad, ek saath"), never by themselves."""
    sw = await db.wc_settings.find_one({"_id": "college_tools"}) or {}
    return (await coverage(db))["complete"] and sw.get("on") is True


class HoldIn(BaseModel):
    key: str = Field(min_length=10, max_length=120)
    held: bool
    why: str = Field(default="", max_length=300)


class ToolsIn(BaseModel):
    on: bool


def make_router(db):
    router = APIRouter()

    @router.get("/college/neet/pack")
    async def pack(cats: str = "OPEN", have: str = ""):
        """What a phone keeps for the college tools: MCC's colleges and the closing ranks for the seat categories the student
        may take, held numbers left out. `have` = the build the phone already has (then nothing is sent again)."""
        require_active_exam("NEET")  # a Witcircle build, NEET on, safe mode off
        if not await tools_open(db):
            raise HTTPException(423, "SOON")
        b = await active_build(db)
        if have == b["_id"]:
            return JSONResponse({"build": b["_id"], "same": True}, headers=NO_STORE)
        want = {c for c in cats.upper().split(",") if c in SEAT_CATS} | {"OPEN"}
        held = await held_keys(db)
        cut = [[r["year"], r["round"], r["college"], r["course"], r["quota"], r["cat"], r["open"], r["close"], r["held"], (r.get("marks") or {}).get("mid"),
                r["src"]["doc"], src_page(r["src"])]
               async for r in db.wc_college_cutoffs.find({"build": b["_id"], "cat": {"$in": sorted(want)}}) if key_of(r) not in held]
        colleges = [[c["_id"], c["name"], c.get("state"), c.get("type")]
                    async for c in db.wc_colleges.find({"authority": "MCC", "build": b["_id"]}, {"name": 1, "state": 1, "type": 1})]  # this build's colleges
        quotas = {q["code"]: [q["plain"], q["open_to"], q["kind"]] async for q in db.wc_college_quotas.find({"authority": "MCC"})}
        money = {m["code"]: {"fee": m["college_fee"], "hostel": m["hostel_fee"], "bond": m["bond"]["url"] if isinstance(m["bond"], dict) else m["bond"], "year": m["year"]}
                 async for m in db.wc_college_money.find({"authority": "MCC"}).sort("year", 1)}
        docs = {d["_id"]: d["url"] async for d in db.wc_college_docs.find({"authority": "MCC", "kind": {"$ne": "bond"}}, {"url": 1})}
        notes = [{"title": n["title"], "text": n["text"], "source": n["source"]} async for n in db.wc_college_notes.find({"authority": "MCC"})]
        return JSONResponse({"build": b["_id"], "cats": sorted(want), "colleges": colleges, "quotas": quotas, "money": money, "docs": docs,
                             "notes": notes, "cut": cut}, headers={"Cache-Control": "private, max-age=3600"})

    @router.get("/owner/witcircle/college")
    async def owner_summary(request: Request):
        from owner_panel import owner_session
        await owner_session(db, request)
        builds = await db.wc_college_builds.find({}, {"_id": 1, "authority": 1, "at": 1, "ok": 1, "checks": 1, "why": 1}).sort("at", -1).to_list(20)
        b = await active_build(db)
        rounds = []
        if b:
            rounds = await (await db.wc_college_cutoffs.aggregate([
                {"$match": {"build": b["_id"]}},
                {"$group": {"_id": {"year": "$year", "round": "$round"}, "name": {"$first": "$round_name"}, "stray": {"$first": "$stray"},
                            "version": {"$first": "$version"}, "rows": {"$sum": 1}, "seats": {"$sum": "$held"}}},
                {"$sort": {"_id.year": 1, "_id.round": 1}}])).to_list(100)
        return JSONResponse({"active": b and b["_id"], "builds": builds, "colleges": await db.wc_colleges.count_documents({"build": b["_id"]} if b else {"_id": None}),
                             "coverage": await coverage(db), "tools_open": await tools_open(db),
                             "held": await db.wc_college_holds.count_documents({"held": True}),
                             "rounds": [{**r["_id"], **{k: v for k, v in r.items() if k != "_id"}} for r in rounds]}, headers=NO_STORE)

    @router.get("/owner/witcircle/college/cutoffs")
    async def owner_cutoffs(request: Request, year: int, round: str, college: str = "", course: str = ""):
        """One round's numbers (a college by its code or a word of its name), each with its document link and page."""
        from owner_panel import owner_session
        await owner_session(db, request)
        b = await active_build(db)
        if not b:
            raise HTTPException(404, "No checked build yet.")
        q = {"build": b["_id"], "year": year, "round": round}
        if course:
            q["course"] = course
        names = {}
        if college:
            found = await db.wc_colleges.find({"$or": [{"_id": college}, {"name": {"$regex": re.escape(college), "$options": "i"}}]}, {"name": 1}).to_list(50)
            names = {c["_id"]: c["name"] for c in found}
            q["college"] = {"$in": list(names)}
        rows = await db.wc_college_cutoffs.find(q).sort([("college", 1), ("course", 1), ("quota", 1), ("cat", 1)]).to_list(400)
        if not names:
            names = {c["_id"]: c["name"] async for c in db.wc_colleges.find({"_id": {"$in": list({r["college"] for r in rows})}}, {"name": 1})}
        docs = {d["_id"]: d["url"] async for d in db.wc_college_docs.find({}, {"url": 1})}
        held = await held_keys(db)
        out = [{"key": key_of(r), "college": r["college"], "name": names.get(r["college"], ""), "course": r["course"], "quota": r["quota"],
                "cat": r["cat"], "open": r["open"], "close": r["close"], "seats": r["held"], "marks": r.get("marks"), "held": key_of(r) in held,
                "source": {"doc": r["src"]["doc"], "page": src_page(r["src"]),
                           "url": docs.get(r["src"]["doc"], "") + (f"#page={src_page(r['src'])}" if src_page(r["src"]) else "")}} for r in rows]
        return JSONResponse({"build": b["_id"], "rows": out}, headers=NO_STORE)

    @router.post("/owner/witcircle/college/tools")
    async def owner_tools(body: ToolsIn, request: Request):
        """The owner turns the college tools on (they open only then, and only once coverage is complete) and off again;
        every switch is kept and logged."""
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        if body.on and not (await coverage(db))["complete"]:  # never armed early: they would open by themselves later
            raise HTTPException(409, "Coverage is not complete yet: the college tools can be turned on once it is.")
        now = datetime.now(timezone.utc)
        await db.wc_settings.update_one({"_id": "college_tools"}, {"$set": {"on": body.on, "at": now, "by": who},
                                                                    "$push": {"history": {"on": body.on, "by": who, "at": now}}}, upsert=True)
        await db.wc_college_log.insert_one({"key": "college_tools", "did": "on" if body.on else "off", "by": who, "at": now})
        return JSONResponse({"on": body.on, "open": await tools_open(db)}, headers=NO_STORE)

    @router.post("/owner/witcircle/college/hold")
    async def owner_hold(body: HoldIn, request: Request):
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        b = await active_build(db)
        year, rnd, college, course, quota, cat = (body.key.split(":") + [""] * 6)[:6]
        if not b or not year.isdigit() or not await db.wc_college_cutoffs.find_one(
                {"build": b["_id"], "year": int(year), "round": rnd, "college": college, "course": course, "quota": quota, "cat": cat}, {"_id": 1}):
            raise HTTPException(404, "No such number in the shown build.")
        now = datetime.now(timezone.utc)
        await db.wc_college_holds.update_one({"_id": body.key}, {"$set": {"held": body.held, "at": now, "by": who},
                                                                  "$push": {"history": {"held": body.held, "why": body.why, "by": who, "at": now}}}, upsert=True)
        await db.wc_college_log.insert_one({"key": body.key, "did": "held" if body.held else "released", "why": body.why, "by": who, "at": now})
        return JSONResponse({"key": body.key, "held": body.held}, headers=NO_STORE)

    return router
