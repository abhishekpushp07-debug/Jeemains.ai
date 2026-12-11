"""Witcircle: one app that becomes each student's own app (plan/plan.md, version 4). Part 1, the safe base.

- A Witcircle build marks its calls to this server with `X-WC-Build` (frontend src/witcircle/build.ts). A call without it
  is an old JEELIVE build and gets exactly today's answers: JEE, the JEELIVE name, today's colours and Stories.
- The student's type: their exam (JEE or NEET) and class (11, 12 or dropper), sent as `X-WC-Type` ("neet.11"). Kept on
  the phone and, once the player has a Rapid Fire pass (a signed-in student or a guest), on this server:
  GET / PUT /api/rf/wc/type. The newer choice wins, by the time the phone made it; every change is added to
  wc_type_changes. Nothing is overwritten without a record of it, nothing is deleted (only the student's own account
  deletion takes it away, with the rest of their account: account_deletion.py).
- The owner's switches (wc_settings, one record): everything is on by default (owner, 11 Dec 2026) and stays as the
  owner saved it; safe mode, the emergency button (off by default), turns every Witcircle change off at once. Phones
  read them in GET /api/app/switches ("witcircle"); every copy of this server reads them again within 30 seconds.
  Every change is written to wc_switch_log.
- The control room also reads every change in one list (GET /api/owner/witcircle/history), how many students chose
  each exam and class (GET /api/owner/witcircle/students), and keeps the company name the About / privacy pages show
  (GET /api/app/company, POST /api/owner/witcircle/company; every change in wc_switch_log).
No record is deleted here and no expiry (TTL) index is made."""
import re
import time
from contextvars import ContextVar
from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

# owner_panel is imported inside the two owner routes: app_switches imports this module, and owner_panel's own imports
# (account_deletion, contacts) come back to app_switches.
NO_STORE = {"Cache-Control": "no-store"}

EXAMS = ("JEE", "NEET")
CLASSES = ("11", "12", "dropper")
TYPE_RX = re.compile(r"^(jee|neet)\.(11|12|dropper)$")
BUILD_RX = re.compile(r"^\d{1,4}$")
# Every Witcircle switch there is so far. Off = today's app for every student.
# safe: every Witcircle change off at once. neet: NEET can be chosen and shown. choose: the first-open exam and class
# question, Home's exam chip and Account → "Meri taiyari" (part 2). confirm: an existing student without a type is asked
# their class once on Home (part 2). Every one starts off; the owner turns them on.
# brand: the Witcircle name and placeholder mark in the app (part 7); JEELIVE's while off.
DEFAULTS = {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}  # everything on (owner, 11 Dec 2026)
CACHE_S = 30
_cache: dict = {"at": 0.0, "value": None}


def parse_type(code: str | None):
    """("NEET", "11") from "neet.11"; None for anything else."""
    m = TYPE_RX.match((code or "").strip().lower())
    return (m.group(1).upper(), m.group(2)) if m else None


def code_of(exam: str, cls: str) -> str:
    return f"{exam.lower()}.{cls}"


def is_witcircle(request: Request) -> bool:
    """A Witcircle build's call. Every other call (no mark, or a mark this server cannot read) is an old JEELIVE build."""
    return bool(BUILD_RX.match(request.headers.get("x-wc-build", "")))


async def switches(db, fresh: bool = False) -> dict:
    now = time.monotonic()
    if fresh or _cache["value"] is None or now - _cache["at"] > CACHE_S:
        doc = await db.wc_settings.find_one({"_id": "switches"}, {"_id": 0}) or {}
        _cache.update(at=now, value={k: doc[k] if isinstance(doc.get(k), bool) else v for k, v in DEFAULTS.items()})
    return dict(_cache["value"])


async def public(db) -> dict:
    """What a phone is told (GET /api/app/switches): safe mode wins over every other switch."""
    s = await switches(db)
    return {"safe": s["safe"], **{k: s[k] and not s["safe"] for k in DEFAULTS if k != "safe"}}


async def exam_for(db, request: Request) -> str:
    """The exam a call is answered for: JEE, unless a Witcircle build says NEET while NEET is on and safe mode is off."""
    if not is_witcircle(request):
        return "JEE"
    s = await switches(db)
    t = parse_type(request.headers.get("x-wc-type"))
    return "NEET" if t and t[0] == "NEET" and s["neet"] and not s["safe"] else "JEE"


# Part 4: whether the call being answered came from a Witcircle build, noted once per call by Mark (server.py), so the
# exam gates (exam_groups.require_active_exam) can open NEET without a read of their own.
_marked: ContextVar[bool] = ContextVar("wc_marked", default=False)


class Mark:
    """Pure ASGI: notes this call's build mark, and reads the owner's switches again once they are 30 s old."""

    def __init__(self, app, db):
        self.app, self.db = app, db

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        build = next((v for k, v in scope.get("headers") or () if k == b"x-wc-build"), b"").decode("latin-1")
        marked = bool(BUILD_RX.match(build))
        if marked:
            try:
                await switches(self.db)
            except Exception:  # noqa: BLE001  not readable now: NEET stays as last read (closed if never read)
                pass
        token = _marked.set(marked)
        try:
            await self.app(scope, receive, send)
        finally:
            _marked.reset(token)


def neet_now() -> bool:
    """NEET is open for the call being answered: a Witcircle build's call, NEET on and safe mode off (as last read)."""
    s = _cache["value"]
    return bool(_marked.get() and s and s["neet"] and not s["safe"])


class TypeIn(BaseModel):
    exam: str
    cls: str
    at: int  # when the phone made this choice (ms since 1970): the newer choice wins


COMPANY = "Witcircle"  # the company name the About / privacy pages show until the owner writes the real one
HISTORY = 60


class CompanyIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=80)


def _plain(d: dict) -> dict:
    """A log entry made readable for the page: dates as text, nothing else changed."""
    return {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in d.items()}


def _out(doc: dict | None):
    return {k: doc[k] for k in ("exam", "cls", "at")} if doc else None


def make_router(db, rf_user):
    router = APIRouter()

    @router.get("/rf/wc/type")
    async def read_type(x_rf_user: str | None = Header(None)):
        uid = rf_user(x_rf_user)
        return JSONResponse({"type": _out(await db.wc_types.find_one({"_id": uid}))}, headers=NO_STORE)

    @router.put("/rf/wc/type")
    async def save_type(body: TypeIn, x_rf_user: str | None = Header(None)):
        uid = rf_user(x_rf_user)
        exam, cls = body.exam.strip().upper(), body.cls.strip().lower()
        if exam not in EXAMS or cls not in CLASSES:
            raise HTTPException(422, "Unknown exam or class.")
        if not 1_600_000_000_000 < body.at <= int(time.time() * 1000) + 300_000:
            raise HTTPException(422, "The time of this choice is not valid.")
        now = datetime.now(timezone.utc)
        prev = await db.wc_types.find_one({"_id": uid})
        try:  # only a newer choice replaces the kept one (two phones, or a phone that was offline)
            done = await db.wc_types.update_one(
                {"_id": uid, "at": {"$lt": body.at}},
                {"$set": {"exam": exam, "cls": cls, "at": body.at, "updated_at": now}, "$setOnInsert": {"created_at": now}}, upsert=True)
        except DuplicateKeyError:  # a newer (or the same) choice is kept already
            done = None
        if done is None:
            return JSONResponse({"type": _out(await db.wc_types.find_one({"_id": uid})), "kept": "newer"}, headers=NO_STORE)
        if not prev or (prev.get("exam"), prev.get("cls")) != (exam, cls):
            await db.wc_type_changes.insert_one({"uid": uid, "from": code_of(prev["exam"], prev["cls"]) if prev else None,
                                                 "to": code_of(exam, cls), "at": body.at, "ts": now})
        return JSONResponse({"type": {"exam": exam, "cls": cls, "at": body.at}, "kept": "this"}, headers=NO_STORE)

    @router.get("/owner/witcircle/switches")
    async def owner_read(request: Request):
        from owner_panel import owner_session
        await owner_session(db, request)
        return JSONResponse({"switches": await switches(db, fresh=True)}, headers=NO_STORE)

    @router.post("/owner/witcircle/switches")
    async def owner_save(body: dict, request: Request):
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        changes = {k: v for k, v in body.items() if k in DEFAULTS and isinstance(v, bool)}
        if not changes or len(changes) != len(body):
            raise HTTPException(422, f"Switches are {', '.join(DEFAULTS)}, each true or false.")
        now = datetime.now(timezone.utc)
        await db.wc_settings.update_one({"_id": "switches"}, {"$set": {**changes, "updated_at": now, "by": who}}, upsert=True)
        await db.wc_switch_log.insert_one({"changes": changes, "at": now, "by": who})
        return JSONResponse({"switches": await switches(db, fresh=True)}, headers=NO_STORE)

    @router.get("/owner/witcircle/history")
    async def owner_history(request: Request):
        """Every change the control room made, newest first: switches and the company name, NEET chapters, Rank tables."""
        from owner_panel import owner_session
        await owner_session(db, request)
        rows = []
        for coll, what in (("wc_switch_log", "switches"), ("wc_neet_chapter_log", "chapters"), ("wc_rank_log", "rank"), ("wc_card_log", "cards")):
            async for d in db[coll].find({}, {"_id": 0}).sort("at", -1).limit(HISTORY):
                at = d.pop("at", None)
                rows.append({"what": what, "by": d.pop("by", "") or "", "at": at.isoformat() if isinstance(at, datetime) else None,
                             "change": _plain(d)})
        rows.sort(key=lambda r: r["at"] or "", reverse=True)
        return JSONResponse({"history": rows[:HISTORY]}, headers=NO_STORE)

    @router.get("/owner/witcircle/students")
    async def owner_students(request: Request):
        """How many students have chosen each exam and class (a student who never chose counts as JEE in the app)."""
        from owner_panel import owner_session
        await owner_session(db, request)
        counts = {f"{e}.{c}": 0 for e in EXAMS for c in CLASSES}
        async for g in await db.wc_types.aggregate([{"$group": {"_id": {"exam": "$exam", "cls": "$cls"}, "n": {"$sum": 1}}}]):
            key = f"{g['_id'].get('exam')}.{g['_id'].get('cls')}"
            if key in counts:
                counts[key] = g["n"]
        return JSONResponse({"counts": counts, "total": sum(counts.values())}, headers=NO_STORE)

    @router.get("/app/company")
    async def company():
        doc = await db.wc_settings.find_one({"_id": "company"}) or {}
        return JSONResponse({"name": doc.get("name") or COMPANY}, headers={"Cache-Control": "public, max-age=300"})

    @router.post("/owner/witcircle/company")
    async def owner_company(body: CompanyIn, request: Request):
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        name = " ".join(body.name.split())
        if len(name) < 2:
            raise HTTPException(422, "Please write the company name.")
        now = datetime.now(timezone.utc)
        await db.wc_settings.update_one({"_id": "company"}, {"$set": {"name": name, "updated_at": now, "by": who}}, upsert=True)
        await db.wc_switch_log.insert_one({"changes": {"company": name}, "at": now, "by": who})
        return JSONResponse({"name": name}, headers=NO_STORE)

    return router


async def ensure_indexes(db):
    await db.wc_type_changes.create_index([("uid", 1), ("ts", 1)])
    await db.wc_switch_log.create_index("at")
