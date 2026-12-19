"""High chance questions: JEE Main questions on highly repetitive concepts, about 100 a subject, chosen by the owner and
put up by the website (GET /api/high-chance/bank, GET /api/high-chance/questions/<subject>).

The website keeps the questions and makes every paper; this server only reads its two doors for the app and hands the
phone what it can draw, in the shape it knows (the app in a student's hand cannot be changed without a new build, this
server can):
  - the bank: which subjects are open, and how many questions each has (website: GET /high-chance/bank?exam=jee-main);
  - a subject's questions WITHOUT options, answer or solution, with their chapter (website: GET
    /high-chance/subjects/<Subject>/questions?page=N).
Until the website has them (404), every subject is closed and the phone shows "Jald aa raha hai". A paper is the
student's own request and goes through the website proxy (POST /api/jl/high-chance/papers), not through here. Nothing
is written anywhere.

For signed-in students only (the same short-lived grant Rapid Fire and Student Choice use); the website is read with
that student's own session. The answer is the same for every student, so one read serves the others for a few minutes.

For the owner's eyes on the preview only: with the row rf_meta {"_id": "high_chance:look", "value": true} the bank says
`look` (the phone then shows its PREVIEW switch), and while the website's doors are missing the bank and the questions
come from the `high_chance_sample` collection (made-up questions written by backend/tests/high_chance_sample.py). The
row is read only on the workspace's own server (workspace.py): production never shows a sample, whatever its database holds."""
import os
import re
import time

from fastapi import APIRouter, HTTPException, Path, Request
from starlette.responses import JSONResponse

import workspace
from choice import BUSY, MARKS, MAX_QUESTIONS, MINUTES, NeedsSession, PRIVATE, SUBJECTS, _count, _whole, shape_question
from fast_json import FastJSONResponse
from jl_transport import UpstreamError, canonical_request
from matched import _text, site_data
from metadata_cache import MetadataCache
from rf_access import verified_grant

MAX_MINUTES = 180  # the owner's rule (29 Nov 2026): a High chance mock gets the time its questions bring, three hours at most
MAX_POOL = 2000  # questions of one subject (about 100 today)
MAX_ITEMS, MAX_PAGES = 400, 8
SLUGS = {"physics": "Physics", "chemistry": "Chemistry", "mathematics": "Mathematics"}
LOOK_META = "high_chance:look"
cache = MetadataCache(shared="hc")
_look = {"value": False, "read": float("-inf")}


def mock_minutes(counts: dict, per: dict = MINUTES) -> int:
    """A High chance mock's time: each question brings its subject's minutes, the sum rounded up, three hours at most
    (75 Maths questions bring 240 minutes and get 180; the count is never lowered for it)."""
    total = sum(per.get(s, MINUTES["Physics"]) * n for s, n in counts.items())
    return min(MAX_MINUTES, int(-(-round(total, 4) // 1)))


def shape_bank(data, look: bool = False, sample: bool = False) -> dict:
    """The bank as the phone draws it: always Physics, Chemistry, Mathematics, in that order. A subject is open only when
    the website says exactly `"open": true` and has at least one question; anything else is "Jald aa raha hai"."""
    said = data.get("subjects") if isinstance(data, dict) else None
    subjects = []
    for name in SUBJECTS:
        row = said.get(name) if isinstance(said, dict) else None
        count = _whole(row.get("count"), 0, MAX_POOL) if isinstance(row, dict) else None
        on = isinstance(row, dict) and row.get("open") is True and bool(count)
        subjects.append({"name": name, "open": on, "count": count if on else 0})
    per = data.get("minutes_per_question") if isinstance(data, dict) else None
    minutes = {s: float(per[s]) if isinstance(per, dict) and isinstance(per.get(s), (int, float)) and not isinstance(per[s], bool) and 0.5 <= per[s] <= 10 else MINUTES[s]
               for s in SUBJECTS}
    top = _count(data.get("max_questions"), MAX_QUESTIONS) if isinstance(data, dict) else 0
    return {"subjects": subjects, "max_questions": top or MAX_QUESTIONS, "max_minutes": MAX_MINUTES, "minutes": minutes, "marks": MARKS,
            **({"look": True} if look else {}), **({"sample": True} if sample else {})}


def shape_questions(subject: str, pages: list):
    """A subject's questions from the website's pages: each one as Student Choice lists it (words or pictures, never
    options, answer or solution) and the name of its chapter. None when there is none."""
    items, seen = [], set()
    for page in pages:
        for row in (page.get("items") if isinstance(page, dict) else None) or []:
            q = shape_question(row)
            if q and q["id"] not in seen and len(items) < MAX_ITEMS:
                seen.add(q["id"])
                items.append({**q, "chapter": _text(row.get("chapter"), 120)})
    return {"subject": subject, "total": len(items), "items": items} if items else None


def make_router(db, client):
    r = APIRouter()

    async def student(request: Request) -> str:
        """The session handle of the signed-in student who asks. 401 for anyone else."""
        try:
            grant = await verified_grant(db, request.headers.get("authorization", "").removeprefix("Bearer "))
        except HTTPException:
            raise HTTPException(401, "Please sign in again.")
        return grant.get("sid") or ""

    async def site(sid: str, path: str, params=None):
        """One read of a website door as this student: (status, its answer). Only the access cookie is sent, so the
        website can never rotate the student's session here."""
        base, http = os.environ.get("JEELIVE_API", "").rstrip("/"), client()
        if not base or http is None:
            raise HTTPException(503, BUSY)
        jar = await db.jl_jars.find_one({"sid": sid, "site": {"$ne": "neetlive"}}, {"_id": 0, "cookies.access_token": 1}) if sid else None  # jeelive.ai's papers: a NeetLive session's cookie never goes there (jl_sites.py)
        cookie = ((jar or {}).get("cookies") or {}).get("access_token")
        headers = {"Accept": "application/json"}
        if isinstance(cookie, str) and cookie and not re.search(r"[\r\n;]", cookie):
            headers["Cookie"] = "access_token=" + cookie
        try:
            res = await canonical_request(http, "GET", f"{base}/{path}", path=path, params=params, body=None, headers=headers)
        except UpstreamError:
            raise HTTPException(503, BUSY)
        if res.status_code in (401, 403):
            raise NeedsSession()
        try:
            return res.status_code, site_data(res.json()) if res.is_success else None
        except ValueError:
            return res.status_code, None

    async def look_on() -> bool:
        if not workspace.own():  # students' server: the row is never read, whatever its database holds
            return False
        if time.monotonic() - _look["read"] > 60:
            row = await db.rf_meta.find_one({"_id": LOOK_META}, {"value": 1})
            _look.update(value=bool(row and row.get("value") is True), read=time.monotonic())
        return _look["value"]

    async def sample_rows(subject: str = "") -> list:
        return await db.high_chance_sample.find({"subject": subject} if subject else {}, {} if subject else {"text": 0}).sort("n", 1).to_list(MAX_ITEMS * 3)

    async def load_bank(sid: str):
        status, data = await site(sid, "high-chance/bank", {"exam": "jee-main"})
        if status >= 500:
            raise HTTPException(503, BUSY)
        look = await look_on()
        if status in (404, 405) and look:  # the owner's preview, before the website has its door: the made-up questions
            rows = await sample_rows()
            counts = {s: sum(1 for d in rows if d.get("subject") == s) for s in SUBJECTS}
            return shape_bank({"subjects": {s: {"open": True, "count": n} for s, n in counts.items() if n}}, look=True, sample=True)
        return shape_bank(data if status == 200 else {}, look=look)  # 404 = the website has none yet: every subject closed

    async def load_questions(sid: str, subject: str):
        pages = []
        for number in range(1, MAX_PAGES + 1):
            status, data = await site(sid, f"high-chance/subjects/{subject}/questions", {"page": str(number)})
            if status != 200 or not isinstance(data, dict):
                if number == 1 and status in (404, 405) and await look_on():
                    return shape_questions(subject, [{"items": [{**d, "id": d["_id"], "number": d.get("n")} for d in await sample_rows(subject)]}])
                if status >= 500:
                    raise HTTPException(503, BUSY)
                break
            pages.append(data)
            if number >= _count(data.get("pages"), MAX_PAGES):
                break
        return shape_questions(subject, pages) if pages else None

    async def answer(request: Request, key: str, load, ttl: int):
        sid = await student(request)
        try:
            data, _ = await cache.get_or_load(key, lambda: load(sid), ttl=ttl)
        except NeedsSession:
            return JSONResponse({"detail": "Please sign in again.", "code": "website_session"}, status_code=401, headers={"Cache-Control": "no-store"})
        return data

    @r.get("/high-chance/bank")
    async def bank(request: Request):
        # Two minutes: the day the website opens a subject, phones see it within a few minutes, without an app update.
        data = await answer(request, "bank", load_bank, 120)
        return data if isinstance(data, JSONResponse) else FastJSONResponse(data, headers=PRIVATE)

    @r.get("/high-chance/questions/{subject}")
    async def questions(request: Request, subject: str = Path(..., pattern="^(physics|chemistry|mathematics)$")):
        name = SLUGS[subject]
        # Kept for five minutes: far less than the day the website's picture links live.
        data = await answer(request, "questions:" + name, lambda sid: load_questions(sid, name), 300)
        if isinstance(data, JSONResponse):
            return data
        if not data:
            raise HTTPException(404, "Is subject ke sawaal abhi yahan nahi hain.")
        return FastJSONResponse(data, headers=PRIVATE)

    return r
