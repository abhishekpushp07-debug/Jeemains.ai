"""Witcircle part 5: NEET Rank, official numbers only (NTA's result and cut-offs, MCC's counselling), every table with its
source and pages. Two different people check a table (owner sign-ins with different accounts) before the owner can turn
it on; until a table is on, NEET's Rank tab says the official numbers are coming. Nothing is invented or blended, and
nothing from a coaching or news site is shown as official (plan/plan.md v4; sources: plan/witcircle/part5/SOURCES.md).

A table is written here once, when it is first added (never overwritten); its checks and switch are added to it, and
every check and switch is written to wc_rank_log. Nothing is deleted and no expiry (TTL) index is made."""
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from exam_groups import require_active_exam

NO_STORE = {"Cache-Control": "no-store"}
PRESS_NOTE = {"name": "NTA press note: NTA Declares Result of NEET (UG) 2026, 16 July 2026", "pages": "1–2",
              "url": "https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/20260716477215762.pdf"}
TABLES = [
    {"_id": "nta_result_2026", "order": 1, "title": "NEET (UG) 2026: the result", "source": PRESS_NOTE,
     "rows": [["Exam held", "21 June 2026"], ["Result declared", "16 July 2026"], ["Appeared", "close to 20 lakh"], ["Qualified", "11.21 lakh"],
              ["Highest score", "715 out of 720 (two candidates)"], ["Women among the qualified", "more than 58%"]]},
    {"_id": "nta_qualified_by_category_2026", "order": 2, "title": "NEET (UG) 2026: qualified, by category", "source": PRESS_NOTE,
     "rows": [["General", "2.91 lakh"], ["OBC-NCL", "5.12 lakh"], ["SC", "1.59 lakh"], ["ST", "63,716"], ["Gen-EWS", "95,026"], ["PwBD", "3,666"], ["PwD", "303"]]},
]


def _public(t: dict) -> dict:
    return {k: t[k] for k in ("_id", "title", "rows", "source")} | {"id": t["_id"]}


def _owner_view(t: dict) -> dict:
    checks = t.get("checks") or []
    return {"id": t["_id"], "title": t["title"], "rows": t["rows"], "source": t["source"], "on": bool(t.get("on")),
            "checks": [{"who": c["who"], "at": c["at"].isoformat()} for c in checks], "can_turn_on": len({c["who"] for c in checks}) >= 2}


class TableIn(BaseModel):
    id: str


class SwitchIn(BaseModel):
    id: str
    on: bool


def make_router(db):
    router = APIRouter()

    @router.get("/rank/neet")
    async def neet_rank():
        require_active_exam("NEET")  # a Witcircle build, NEET on, safe mode off
        rows = await db.wc_rank_tables.find({"on": True}).sort("order", 1).to_list(100)
        shown = [_public(t) for t in rows if len({c["who"] for c in t.get("checks") or []}) >= 2]
        for t in shown:
            t.pop("_id")
        return JSONResponse({"tables": shown}, headers=NO_STORE)

    @router.get("/owner/witcircle/rank")
    async def owner_list(request: Request):
        from owner_panel import owner_session
        await owner_session(db, request)
        return JSONResponse({"tables": [_owner_view(t) for t in await db.wc_rank_tables.find().sort("order", 1).to_list(100)]}, headers=NO_STORE)

    @router.post("/owner/witcircle/rank/check")
    async def owner_check(body: TableIn, request: Request):
        """'I have checked every number of this table against its source.' One check per person; two people are needed."""
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        now = datetime.now(timezone.utc)
        done = await db.wc_rank_tables.update_one({"_id": body.id, "checks.who": {"$ne": who}}, {"$push": {"checks": {"who": who, "at": now}}})
        if not done.matched_count and not await db.wc_rank_tables.find_one({"_id": body.id}, {"_id": 1}):
            raise HTTPException(404, "No such table.")
        if done.modified_count:
            await db.wc_rank_log.insert_one({"table": body.id, "did": "checked", "by": who, "at": now})
        return JSONResponse(_owner_view(await db.wc_rank_tables.find_one({"_id": body.id})), headers=NO_STORE)

    @router.post("/owner/witcircle/rank/switch")
    async def owner_switch(body: SwitchIn, request: Request):
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        t = await db.wc_rank_tables.find_one({"_id": body.id})
        if not t:
            raise HTTPException(404, "No such table.")
        if body.on and len({c["who"] for c in t.get("checks") or []}) < 2:
            raise HTTPException(409, "Two different people must check this table before it is turned on.")
        now = datetime.now(timezone.utc)
        await db.wc_rank_tables.update_one({"_id": body.id}, {"$set": {"on": body.on, "by": who, "switched_at": now}})
        await db.wc_rank_log.insert_one({"table": body.id, "did": "on" if body.on else "off", "by": who, "at": now})
        return JSONResponse(_owner_view(await db.wc_rank_tables.find_one({"_id": body.id})), headers=NO_STORE)

    return router


async def ensure(db):
    """Adds a table the first time this server knows it (off, unchecked); a kept table is never written over."""
    now = datetime.now(timezone.utc)
    for t in TABLES:
        await db.wc_rank_tables.update_one({"_id": t["_id"]}, {"$setOnInsert": {**t, "on": False, "checks": [], "added_at": now}}, upsert=True)
    await db.wc_rank_log.create_index("at")
