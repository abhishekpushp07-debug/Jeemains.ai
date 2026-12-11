"""Witcircle part 5: NEET Rank, official numbers only (NTA's result and cut-offs, MCC's counselling), every table with its
source and pages. Nothing is invented or blended, and nothing from a coaching or news site is shown as official
(plan/plan.md; sources: plan/witcircle/part5/SOURCES.md).

Version 6 (owner, 11 Dec 2026): a table opens by itself once every number in it is found in its source document. The
match is made in development (tools/wc_rank_match.py reads the PDF: the page of every row, and the document's
SHA-256, in wc_rank_evidence.json); at start-up this server downloads the document again and keeps the match only if
it is the same document (match_sources). The owner can turn any table off (and on again); two people's checks still
open a table too, as before.

A table is written here once, when it is first added (never overwritten); its match, checks and switch are added to
it, and every match, check and switch is written to wc_rank_log. Nothing is deleted and no expiry (TTL) index is made."""
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import aiohttp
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


EVIDENCE = json.loads(Path(__file__).with_name("wc_rank_evidence.json").read_text())


def _pages(rows: list) -> str:
    got = sorted({p for p in rows if p})
    if len(got) > 1 and got == list(range(got[0], got[-1] + 1)):
        return f"{got[0]}–{got[-1]}"
    return ", ".join(map(str, got))


def _matched(t: dict) -> bool:
    return bool((t.get("match") or {}).get("ok"))


def _two_checks(t: dict) -> bool:
    return len({c["who"] for c in t.get("checks") or []}) >= 2


def _shown(t: dict) -> bool:
    """Matched with its source and not turned off by the owner, or turned on after two people's checks."""
    turned_off = t.get("on") is False and bool(t.get("switched_at"))
    return (_matched(t) and not turned_off) or (t.get("on") is True and _two_checks(t))


def _public(t: dict) -> dict:
    out = {"id": t["_id"], "title": t["title"], "rows": t["rows"], "source": dict(t["source"])}
    if _matched(t):  # the page of every row, as found in the document
        out["row_pages"] = t["match"]["rows"]
        out["source"]["pages"] = _pages(t["match"]["rows"])
    return out


def _owner_view(t: dict) -> dict:
    checks, m = t.get("checks") or [], t.get("match")
    return {"id": t["_id"], "title": t["title"], "rows": t["rows"], "source": t["source"], "on": bool(t.get("on")), "shown": _shown(t),
            "match": {"ok": bool(m.get("ok")), "at": m["at"].isoformat(), "pages": _pages(m.get("rows") or []), "note": m.get("note", "")} if m else None,
            "checks": [{"who": c["who"], "at": c["at"].isoformat()} for c in checks], "can_turn_on": _matched(t) or _two_checks(t)}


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
        rows = await db.wc_rank_tables.find().sort("order", 1).to_list(100)
        return JSONResponse({"tables": [_public(t) for t in rows if _shown(t)]}, headers=NO_STORE)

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
        if body.on and not (_matched(t) or _two_checks(t)):
            raise HTTPException(409, "This table opens once every number is found in its source document (or two people check it).")
        now = datetime.now(timezone.utc)
        await db.wc_rank_tables.update_one({"_id": body.id}, {"$set": {"on": body.on, "by": who, "switched_at": now}})
        await db.wc_rank_log.insert_one({"table": body.id, "did": "on" if body.on else "off", "by": who, "at": now})
        return JSONResponse(_owner_view(await db.wc_rank_tables.find_one({"_id": body.id})), headers=NO_STORE)

    @router.post("/owner/witcircle/rank/match")
    async def owner_match(request: Request):
        """Match every table with its source document again now."""
        from owner_panel import owner_session
        await owner_session(db, request, write=True)
        await match_sources(db, force=True)
        return JSONResponse({"tables": [_owner_view(t) for t in await db.wc_rank_tables.find().sort("order", 1).to_list(100)]}, headers=NO_STORE)

    return router


async def _download(url: str) -> bytes:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60), headers={"User-Agent": "Mozilla/5.0 (Witcircle source check)"}) as s:
        async with s.get(url) as r:
            r.raise_for_status()
            return await r.read()


async def match_sources(db, fetch=_download, force: bool = False) -> list:
    """Each table with evidence (wc_rank_evidence.json) is matched once: its document is downloaded and must be the
    same document (SHA-256) the evidence was read from. A document that cannot be read now is tried at the next start."""
    done, sha = [], {}
    for t in await db.wc_rank_tables.find().sort("order", 1).to_list(100):
        ev, m = EVIDENCE.get(t["_id"]), t.get("match") or {}
        if not ev or (not force and "ok" in m and m.get("sha256") == ev["sha256"]):
            continue
        url = ev["url"]
        try:
            if url not in sha:
                sha[url] = hashlib.sha256(await fetch(url)).hexdigest()
        except Exception:  # noqa: BLE001 - the source site did not answer: nothing is stored, the next start tries again
            logging.getLogger("jeelive").warning("NEET Rank: source %s could not be read for matching", url)
            continue
        same = sha[url] == ev["sha256"]
        ok = bool(same and ev["ok"] and url == t["source"]["url"] and len(ev["rows"]) == len(t["rows"]))
        now = datetime.now(timezone.utc)
        match = {"ok": ok, "at": now, "sha256": ev["sha256"], "rows": ev["rows"], "by": "source match"}
        if not same:
            match["note"] = "The source document has changed since its numbers were matched."
        elif not ok:
            match["note"] = "Some numbers were not found in the source document."
        await db.wc_rank_tables.update_one({"_id": t["_id"]}, {"$set": {"match": match}})
        await db.wc_rank_log.insert_one({"table": t["_id"], "did": "matched" if ok else "not matched", "by": "source match", "at": now})
        done.append({"id": t["_id"], "ok": ok})
    return done


async def ensure(db):
    """Adds a table the first time this server knows it (off, unchecked); a kept table is never written over."""
    now = datetime.now(timezone.utc)
    for t in TABLES:
        await db.wc_rank_tables.update_one({"_id": t["_id"]}, {"$setOnInsert": {**t, "on": False, "checks": [], "added_at": now}}, upsert=True)
    await db.wc_rank_log.create_index("at")
