"""JEE Main · 2027 Jan Attempt (and, from 1 March, the Apr Attempt): every shift of the session as its own mock.

GET /api/shift/home     public: Home's tile (on or off, its name, chip, line and ribbon).
GET /api/shift/session  signed-in students: the session's days and shifts, each shift's paper (memory based or NTA
                        official) and the student's own state of it (Start / Resume / Result, first score and rank).

The app's store build is made before the website builds its side, and phones get no update until July 2027. So this
server is the adapter: the dates, the slots, the tile, the ribbon, the notices, the words of each card's state and every
switch live HERE (change them below and Publish), and whatever the website sends is shaped into the one form the app
draws. Bad or unknown data is left out: it never reaches a screen.

The website's side (memory/WEBSITE_SHIFT_PAPERS_NOTE.md once written; plan/plan.md part A): one list door, suggested
GET /api/shift-papers. Without a sign-in it lists the papers; with the student's own session it adds their state. This
server copies the public list into its `shift_papers` collection every two minutes (never deleting: a shift the website
stops listing is kept with `listed: false`), so the screen keeps its papers while the website is busy, and reads the
student's own state with that student's session when the screen is opened (kept 20 seconds). Until the door exists the
screen shows the dates with "Paper shift ke baad aayega".

For the owner's eyes on the preview only: documents with `sample: true` (written by tests/shift_sample.py) are shown
only by the workspace's own server (workspace.py tells why)."""
import asyncio
import logging
import math
import os
import re
import time
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Query, Request
from starlette.responses import JSONResponse

import matched
import workspace
from fast_json import FastJSONResponse
from jl_transport import UpstreamError, canonical_request
from matched import IST, SHIFT_ID, _id, _text, site_data
from metadata_cache import MetadataCache
from rf_access import verified_grant

logger = logging.getLogger("jeelive")

# ---- What the owner can change after the store build (edit, then Publish) -------------------------------------------
# The sessions in order. `show_from`: the first day (in India) the session is the one on Home; the latest such session
# is shown, the earlier ones sit under it as pills. Dates from NTA's notice of 24 Oct 2026 (B.E./B.Tech, Paper 1).
SESSIONS = (
    {"id": "2027-jan", "name": "2027 JAN ATTEMPT", "chip": "JEE MAIN", "title": "JEE Main · 2027 Jan Attempt", "pill": "January",
     "show_from": "2026-11-28", "days": ("2027-01-20", "2027-01-21", "2027-01-22", "2027-01-23", "2027-01-24", "2027-01-28")},
    {"id": "2027-apr", "name": "2027 APR ATTEMPT", "chip": "JEE MAIN", "title": "JEE Main · 2027 Apr Attempt", "pill": "April",
     "show_from": "2027-03-01", "days": ("2027-04-02", "2027-04-03", "2027-04-04", "2027-04-05", "2027-04-06", "2027-04-07")},
)
# The shifts of every exam day, in India's time: start, end and the words on the card.
SLOTS = {1: ("09:00", "12:00", "9 AM – 12 noon"), 2: ("15:00", "18:00", "3 – 6 PM")}
# A shift slot that turns out to have no B.E./B.Tech paper: its id here and it is gone from every phone (unless the
# website publishes a paper for it after all).
HIDDEN: tuple = ()
# Home's tile in COMEDK's place. "auto" = on, unless the website's super admin sends `tile: "off"`; "on" / "off" = so,
# whatever the website says. Off: Home shows COMEDK's tile exactly as before.
TILE = "auto"
# The owner's lines: one notice on top of the screen, and one short line under a shift ({"2027-01-21-s1": "Paper raat 9 baje tak"}).
# The website's super admin may send the same two (a top-level `notice`, a `note` on a paper's row): a line written
# here wins over the website's; left empty here, the website's is shown.
NOTICE = ""
NOTES: dict = {}
# The All India rank on a shift card ("#123 / 4,560"), and the expected JEE Main rank on the Rank Card (complete papers only).
RANK_CHIP = True
EXPECTED_RANK = True
# The thin strip on a shift card: how many of the paper's questions are Easy, Medium, Hard and Extremely hard. The
# website counts them (a paper's row carries `levels`); a paper it sends none for has no strip. False = never shown.
# The words are short so the four stay on one line of a phone.
LEVEL_STRIP = True
LEVEL_WORDS = {"easy": "Easy", "medium": "Medium", "hard": "Hard", "extreme": "Ext. hard"}
# Every word the screens show for a state, so it can be changed without a new build.
WORDS = {
    "before": "Paper shift ke baad aayega",
    "waiting": "Paper jald aa raha hai",
    "memory": "MEMORY BASED · {count} sawaal",
    "memory_part": "MEMORY BASED · {count} / {of} sawaal",
    "official": "NTA OFFICIAL",
    "ribbon": "COMING SOON",
    "line_before": "{first} se",
    "line_one": "1 paper ready",
    "line_many": "{n} papers ready",
}
# The website's list door (on JEELIVE_API, which ends in /api).
SITE_PATH = "shift-papers"
# ----------------------------------------------------------------------------------------------------------------------

DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SOURCES = ("memory", "official")
LEVELS = ("easy", "medium", "hard", "extreme")  # the four levels, as the phone reads them (frontend/src/analysis/levels.ts)
LEVEL_KEYS = {"easy": "easy", "medium": "medium", "moderate": "medium", "hard": "hard", "tough": "hard", "extreme": "extreme", "extremelyhard": "extreme"}
STATUSES = ("active", "expired", "completed", "grading", "submitted")
MAX_ROWS, WINDOW_DAYS = 200, 7  # a shift up to a week around the session's dates belongs to it
SITE_EVERY, MINE_TTL = 120, 20
TILE_META = "shift:tile"  # rf_meta {"_id": "shift:tile", "value": "on" | "off", "by": "website"}
TILE_BY = ("website", "owner")
NOTICE_META = "shift:notice"  # rf_meta {"_id": "shift:notice", "value": the website's notice ("" = none), "by": "website"}
PUBLIC = {"Cache-Control": "public, max-age=60"}
PRIVATE = {"Cache-Control": "private, no-store"}
BUSY = "The website is not answering right now. Please try again in a moment."
cache = MetadataCache(shared="shift")


def _finite(value) -> bool:
    """A real number: not True/False, not NaN or Infinity (Python's JSON reader lets those through)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _whole(value, low: int, top: int):
    """A whole number the website may send as 62 or 62.0."""
    return int(value) if _finite(value) and value == int(value) and low <= value <= top else None


def _score(value):
    """A score: may be negative or have a fraction (a dropped question's marks)."""
    return round(float(value), 2) if _finite(value) and -100000 <= value <= 100000 else None


def _stamp(value) -> int:
    return int(value) if _finite(value) and 0 < value < 10 ** 11 else 0


def shift_id(value) -> str:
    """`2027-01-21-s1`: a real day in India, `-s`, the shift number. "" for anything else."""
    if not isinstance(value, str) or not re.match(SHIFT_ID, value):
        return ""
    try:
        datetime.strptime(value[:10], "%Y-%m-%d")
    except ValueError:
        return ""
    return value


def shape_levels(value, count: int):
    """How many of a paper's questions are of each level, as the website counted them: {"easy": 20, "medium": 30,
    "hard": 15, "extreme": 10}. None (no strip on the card) unless every number is a whole one from 0, at least one is
    above 0 and together they are no more than the paper's questions. A name that is not a level is left out."""
    if not isinstance(value, dict):
        return None
    out = dict.fromkeys(LEVELS, 0)
    for raw, n in value.items():
        key = LEVEL_KEYS.get(re.sub(r"[^a-z]", "", raw.lower())) if isinstance(raw, str) else None
        if not key:
            continue
        n = _whole(n, 0, 300)
        if n is None:
            return None
        out[key] += n
    return out if 0 < sum(out.values()) <= count else None


def level_strip(paper) -> list:
    """The strip as the card draws it: the four levels in order, each with its word and its number."""
    counts = paper.get("levels") if paper and LEVEL_STRIP else None
    return [{"key": k, "name": _text(LEVEL_WORDS.get(k), 16) or k.capitalize(), "n": counts[k]} for k in LEVELS] if counts else []


def shape_paper(row):
    """The paper a shift has now: (shift id, paper), or None when the row is not a usable paper."""
    if not isinstance(row, dict):
        return None
    sid, set_id = shift_id(row.get("shift") or row.get("shift_id")), _id(row.get("set_id"))
    source = row.get("source").strip().lower() if isinstance(row.get("source"), str) else ""
    count, of = _whole(row.get("count"), 1, 300), _whole(row.get("of"), 1, 300)
    if not sid or not set_id or source not in SOURCES or not count:
        return None
    return sid, {"set_id": set_id, "source": source, "count": count, "of": of if of and of >= count else None,
                 "minutes": _whole(row.get("minutes"), 1, 1000), "maximum": _whole(row.get("maximum"), 1, 2000),
                 "title": _text(row.get("title"), 160), "note": _text(row.get("note"), 80), "levels": shape_levels(row.get("levels"), count),
                 "updated_at": _stamp(row.get("updated_at"))}


def shape_first(value):
    """The student's first finished attempt, the ranked one: score, maximum, and rank of n (both, or neither)."""
    if not isinstance(value, dict) or _score(value.get("score")) is None:
        return None
    rank, n = _whole(value.get("rank"), 1, 10 ** 7), _whole(value.get("n"), 1, 10 ** 7)
    if not rank or not n or rank > n:
        rank = n = None
    return {"score": _score(value.get("score")), "maximum": _whole(value.get("maximum"), 1, 2000), "rank": rank, "n": n}


def shape_mine(row):
    """The student's own state of a shift's paper, as the card draws it: `action` start | resume | result; the attempt
    to open; how many attempts; the first finished attempt (the ranked one)."""
    if not isinstance(row, dict):
        return None
    a = row.get("attempt") if isinstance(row.get("attempt"), dict) else {}
    aid = _id(a.get("id"))
    status = a.get("status") if a.get("status") in STATUSES else ""
    latest = _id(row.get("latest_result_id"))
    if aid and (a.get("resumable") is True or (status == "active" and a.get("resumable") is not False)):
        action, result = "resume", latest
    elif latest or (aid and status in ("expired", "completed", "grading", "submitted")):
        action, result = "result", latest or aid
    else:
        action, result = "start", ""
    return {"action": action, "attempt_id": aid if action == "resume" else "", "result_id": result,
            "attempts": _whole(row.get("attempt_count"), 0, 10000) or (1 if aid else 0), "first": shape_first(row.get("first"))}


def site_list(data):
    """The website's rows, under whichever of its names it used; None when the answer has no list at all (then it is
    treated as no answer: a renamed key must not hide every paper)."""
    if isinstance(data, list):
        return data
    return next((data.get(k) for k in ("papers", "items", "shifts") if isinstance(data, dict) and isinstance(data.get(k), list)), None)


def site_rows(data) -> dict:
    """The website's list as {shift id: (paper, the student's state or None)}: the newest paper of each shift."""
    rows = site_list(data) or []
    out = {}
    for row in rows[:MAX_ROWS]:
        shaped = shape_paper(row)
        if not shaped:
            continue
        sid, paper = shaped
        if sid not in out or paper["updated_at"] >= out[sid][0]["updated_at"]:
            out[sid] = (paper, shape_mine(row))
    return out


def notice_word(data) -> str:
    """The website's notice for the top of the screen; "" when it sends none (so taking it back is leaving it out)."""
    return re.sub(r"\s+", " ", _text(data.get("notice"), 300)) if isinstance(data, dict) else ""


def tile_word(data):
    """The website's super admin's switch for Home's tile, when it sends one."""
    word = data.get("tile") if isinstance(data, dict) else None
    return word if word in ("on", "off") else None


# ---- The calendar ----------------------------------------------------------------------------------------------------
def ist_now() -> datetime:
    return datetime.now(IST)


def at(day: str, hhmm: str) -> int:
    return int(datetime.strptime(f"{day} {hhmm}", "%Y-%m-%d %H:%M").replace(tzinfo=IST).timestamp())


def session_for(today: str, wanted: str = ""):
    """The session shown: the one asked for, if it has begun to show; else the latest that has. None before any."""
    shown = [s for s in SESSIONS if s["show_from"] <= today]
    return next((s for s in shown if s["id"] == wanted), shown[-1] if shown else None)


def belongs(session, day: str) -> bool:
    first, last = datetime.strptime(session["days"][0], "%Y-%m-%d"), datetime.strptime(session["days"][-1], "%Y-%m-%d")
    d = datetime.strptime(day, "%Y-%m-%d")
    return first - timedelta(days=WINDOW_DAYS) <= d <= last + timedelta(days=WINDOW_DAYS)


def label_of(paper, state: str) -> str:
    if state != "paper":
        return WORDS[state]
    if paper["source"] == "official":
        return WORDS["official"]
    if paper["of"] and paper["of"] > paper["count"]:
        return WORDS["memory_part"].format(count=paper["count"], of=paper["of"])
    return WORDS["memory"].format(count=paper["count"])


def build(session, papers: dict, mine, counts: dict, now: datetime, notice: str = "") -> dict:
    """The session as the screen draws it. `papers` {shift id: paper}; `mine` {shift id: state} or None (not known);
    `counts` {shift id: questions Matched has for that shift}; `notice` = the website's notice (the owner's wins)."""
    today, stamp = now.strftime("%Y-%m-%d"), now.timestamp()
    ids = {f"{d}-s{n}" for d in session["days"] for n in SLOTS} - set(HIDDEN)
    ids |= {sid for sid in papers if belongs(session, sid[:10])}  # a paper for a shift not in the dates adds it
    days = []
    for day in sorted({sid[:10] for sid in ids}):
        shifts = []
        for sid in sorted(s for s in ids if s[:10] == day):
            n, paper = int(sid[-1]), papers.get(sid)
            slot = SLOTS.get(n)
            starts, ends = (at(day, slot[0]), at(day, slot[1])) if slot else (at(day, "00:00"), None)
            state = "paper" if paper else "before" if stamp < (ends or starts) else "waiting"
            shifts.append({"id": sid, "n": n, "time": slot[2] if slot else "", "starts_at": starts, "ends_at": ends, "state": state,
                           "label": label_of(paper, state), "note": _text(NOTES.get(sid), 80) or (paper or {}).get("note", ""), "paper": paper,
                           "levels": level_strip(paper),
                           "mine": (mine or {}).get(sid) if paper else None, "matched": counts.get(sid, 0)})
        d = datetime.strptime(day, "%Y-%m-%d")
        days.append({"day": day, "label": f"{d.day} {d.strftime('%b')}", "weekday": d.strftime("%a"), "today": day == today, "shifts": shifts})
    ready = sum(1 for d in days for s in d["shifts"] if s["paper"])
    first = datetime.strptime(session["days"][0], "%Y-%m-%d")
    line = WORDS["line_before"].format(first=f"{first.day} {first.strftime('%b')}") if not ready else WORDS["line_one"] if ready == 1 else WORDS["line_many"].format(n=ready)
    return {"id": session["id"], "name": session["name"], "chip": session["chip"], "title": session["title"], "line": line,
            "ribbon": WORDS["ribbon"] if not ready else "", "notice": _text(NOTICE, 300) or _text(notice, 300), "starts_at": at(session["days"][0], SLOTS[1][0]),
            "ready": ready, "days": days}


def pills(session, today: str) -> list:
    """Every session that has begun to show, newest first: the screen's pills (one session = no pills)."""
    shown = [s for s in SESSIONS if s["show_from"] <= today][::-1]
    return [{"id": s["id"], "name": s["pill"], "on": s["id"] == session["id"]} for s in shown] if len(shown) > 1 else []


def tile_on(code: str, word) -> bool:
    return code == "on" or (code == "auto" and word != "off")


# ---- What this server keeps --------------------------------------------------------------------------------------------
def shown_filter() -> dict:
    return {"listed": True} if workspace.own() else {"listed": True, "sample": {"$ne": True}}


async def load_store(db) -> dict:
    """The listed papers this server keeps (the website's copy, and on the preview the samples), the sample students'
    states, the website's tile word and its notice."""
    papers, mine = {}, {}
    async for doc in db.shift_papers.find(shown_filter()).limit(MAX_ROWS):
        shaped = shape_paper({**doc, "shift": doc.get("_id")})
        if shaped:
            papers[shaped[0]] = shaped[1]
            if doc.get("sample") and isinstance(doc.get("mine"), dict):
                mine[shaped[0]] = shape_mine(doc["mine"])
    row = await db.rf_meta.find_one({"_id": TILE_META}, {"value": 1, "by": 1})
    word = row.get("value") if row and (workspace.own() or row.get("by") in TILE_BY) else None
    said = await db.rf_meta.find_one({"_id": NOTICE_META}, {"value": 1, "by": 1})
    notice = said.get("value") if said and (workspace.own() or said.get("by") in TILE_BY) else ""
    return {"papers": papers, "mine": mine, "tile": word if word in ("on", "off") else None, "notice": _text(notice, 300)}


async def matched_counts(db) -> dict:
    """{shift id: questions Matched has}, from Matched's own list (kept a minute)."""
    try:
        data, _ = await matched.cache.get_or_load("index", lambda: matched.load_index(db), ttl=60)
        return {s["id"]: s["matched"] for s in data["shifts"] if s.get("matched")}
    except Exception as e:  # noqa: BLE001 - the card simply shows no "matched" line
        logger.warning("shift papers: matched list not read: %s", type(e).__name__)
        return {}


class NeedsSession(Exception):
    """The website did not accept this student's session: the app renews it and asks again."""


async def read_site(client, path: str, cookie: str = ""):
    """(status, data) of one website read; the student's access cookie only when given."""
    base, http = os.environ.get("JEELIVE_API", "").rstrip("/"), client()
    if not base or http is None:
        return 0, None
    headers = {"Accept": "application/json"}
    if cookie:
        headers["Cookie"] = "access_token=" + cookie
    r = await canonical_request(http, "GET", f"{base}/{path}", path=path, params=None, body=None, headers=headers)
    try:
        return r.status_code, site_data(r.json()) if r.is_success else None
    except ValueError:
        return r.status_code, None


async def sync_site(db, client) -> bool:
    """One pass of the public list into `shift_papers`. False = no door yet, or no answer: nothing changes."""
    status, data = await read_site(client, SITE_PATH)
    if status != 200 or site_list(data) is None:
        return False
    rows, now = site_rows(data), time.time()
    ours = {d["_id"]: d async for d in db.shift_papers.find({"from": "website"}, {"set_id": 1, "updated_at": 1, "listed": 1, "levels": 1})}
    for sid, (paper, _) in rows.items():
        have = ours.get(sid)
        if have and have.get("listed") and have.get("set_id") == paper["set_id"] and have.get("updated_at") == paper["updated_at"] and have.get("levels") == paper["levels"]:
            continue
        # A preview sample with the same id becomes the website's own paper.
        await db.shift_papers.update_one({"_id": sid}, {"$set": {**paper, "listed": True, "from": "website", "synced_at": now},
                                                     "$unset": {"sample": "", "mine": ""}}, upsert=True)
        # Every paper a shift ever had, by its own id: a result of a paper that has since left the list still knows its
        # shift (the Rank Card). Never deleted.
        await db.shift_sets.update_one({"_id": paper["set_id"]}, {"$set": {**paper, "shift": sid, "from": "website", "synced_at": now},
                                                                 "$unset": {"sample": ""}}, upsert=True)
    gone = [sid for sid, d in ours.items() if sid not in rows and d.get("listed")]
    if gone:
        await db.shift_papers.update_many({"_id": {"$in": gone}, "from": "website"}, {"$set": {"listed": False, "synced_at": now}})
    word = tile_word(data)
    if word:
        await db.rf_meta.update_one({"_id": TILE_META}, {"$set": {"value": word, "ts": now, "by": "website"}}, upsert=True)
    notice, said = notice_word(data), await db.rf_meta.find_one({"_id": NOTICE_META}, {"value": 1})
    if ((said or {}).get("value") or "") != notice:  # also taken back: the website no longer sends one
        await db.rf_meta.update_one({"_id": NOTICE_META}, {"$set": {"value": notice, "ts": now, "by": "website"}}, upsert=True)
    await cache.invalidate_prefix("store")  # the next screen reads the new copy
    return True


async def watch_site(db, client):
    """Started once per server process: copies the website's list every two minutes."""
    while True:
        try:
            await sync_site(db, client)
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001 - the website or Mongo did not answer: what we keep is still shown
            logger.warning("shift papers: website list not read: %s", type(e).__name__)
        await asyncio.sleep(SITE_EVERY)


def make_router(db, client):
    r = APIRouter()

    async def store():
        data, _ = await cache.get_or_load("store", lambda: load_store(db), ttl=60)
        return data

    async def student(request: Request) -> str:
        try:
            grant = await verified_grant(db, request.headers.get("authorization", "").removeprefix("Bearer "))
        except HTTPException:
            raise HTTPException(401, "Please sign in again.", headers=PRIVATE)
        return grant.get("sid") or ""

    async def mine_of(sid: str):
        """The website's list read with this student's session: (rows, ok). ok False = not known now (no door yet,
        busy, no answer); NeedsSession when the website wants the session renewed."""
        jar = await db.jl_jars.find_one({"sid": sid, "site": {"$ne": "neetlive"}}, {"_id": 0, "cookies.access_token": 1}) if sid else None  # jeelive.ai's papers: a NeetLive session's cookie never goes there (jl_sites.py)
        cookie = ((jar or {}).get("cookies") or {}).get("access_token")
        if not isinstance(cookie, str) or not cookie or re.search(r"[\r\n;]", cookie):
            return {}, False
        try:
            status, data = await read_site(client, SITE_PATH, cookie)
        except UpstreamError:
            return {}, False
        if status in (401, 403):
            raise NeedsSession()
        return (site_rows(data), True) if status == 200 and site_list(data) is not None else ({}, False)

    @r.get("/shift/home")
    async def home():
        now = ist_now()
        session = session_for(now.strftime("%Y-%m-%d"))
        kept = await store()
        if not session or not tile_on(TILE, kept["tile"]):
            return FastJSONResponse({"on": False}, headers=PUBLIC)
        b = build(session, kept["papers"], None, {}, now)
        return FastJSONResponse({"on": True, **{k: b[k] for k in ("id", "name", "chip", "line", "ribbon", "ready")}}, headers=PUBLIC)

    @r.get("/shift/session")
    async def session_view(request: Request, id: str = Query("", max_length=20, pattern=r"^[a-z0-9-]*$")):
        sid = await student(request)
        now = ist_now()
        session = session_for(now.strftime("%Y-%m-%d"), id)
        if not session:
            raise HTTPException(404, "This session is not here yet.")
        kept = await store()
        try:
            got, _ = await cache.get_or_load("mine:" + sid, lambda: mine_of(sid), ttl=MINE_TTL) if sid else (({}, False), None)
        except NeedsSession:
            return JSONResponse({"detail": "Please sign in again.", "code": "website_session"}, status_code=401, headers=PRIVATE)
        rows, ok = got
        papers = {**kept["papers"], **{s: p for s, (p, _) in rows.items()}} if ok else kept["papers"]
        mine = {**kept["mine"], **{s: m for s, (_, m) in rows.items() if m}} if ok else (kept["mine"] or None)
        body = build(session, papers, mine, await matched_counts(db), now, kept.get("notice", ""))
        return FastJSONResponse({**body, "pills": pills(session, now.strftime("%Y-%m-%d")), "mine_ok": ok, "rank_chip": RANK_CHIP,
                                 "expected_rank": EXPECTED_RANK, "server_now": int(time.time())}, headers=PRIVATE)

    @r.get("/shift/paper/{set_id}")
    async def paper_view(set_id: str):
        """Public: which shift a paper belongs to, for its result's Rank Card. 404 = not a shift paper (no card)."""
        if not re.match(r"^[A-Za-z0-9_-]{6,80}$", set_id):
            raise HTTPException(404, "Not a shift paper.")
        data, _ = await cache.get_or_load("paper:" + set_id, lambda: paper_of(db, set_id), ttl=60)
        if not data:
            raise HTTPException(404, "Not a shift paper.")
        return FastJSONResponse(data, headers=PUBLIC)

    return r


def describe(set_id: str, sid: str, paper) -> dict:
    """The words of a shift paper's Rank Card: its day and shift, memory based or NTA official, and whether it is the whole
    paper (then, with the switch on, the card adds the expected JEE Main rank)."""
    day, n = datetime.strptime(sid[:10], "%Y-%m-%d"), int(sid[-1])
    maximum = paper["maximum"] or paper["count"] * 4
    complete = paper["count"] == 75 and maximum == 300 and (not paper["of"] or paper["of"] == paper["count"])
    return {"set_id": set_id, "shift": sid, "day": f"{day.day} {day.strftime('%b')} {day.year}", "n": n,
            "time": SLOTS[n][2] if n in SLOTS else "", "source": paper["source"],
            "label": "NTA official" if paper["source"] == "official" else "Memory based",
            "count": paper["count"], "of": paper["of"], "maximum": maximum, "complete": complete,
            "expected_rank": EXPECTED_RANK and complete}


async def paper_of(db, set_id: str):
    """The paper as this server knows it (every paper a shift ever had), or None. A preview sample only on the workspace's
    own server."""
    shown = {} if workspace.own() else {"sample": {"$ne": True}}
    doc = await db.shift_sets.find_one({"_id": set_id, **shown})
    if doc:
        sid = shift_id(doc.get("shift"))
    else:
        doc = await db.shift_papers.find_one({"set_id": set_id, **shown})
        sid = shift_id(doc.get("_id")) if doc else ""
    shaped = shape_paper({**doc, "shift": sid}) if doc and sid else None
    return describe(set_id, sid, shaped[1]) if shaped and shaped[1]["set_id"] == set_id else None
