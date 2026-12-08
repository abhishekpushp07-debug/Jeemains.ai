"""Browser Rapid Fire follows the jeelive.ai sign-in (website contract docs/app_reply_rf_v2/MESSAGE_FOR_APP.md, 7 Dec 2026).

The arena lives on our own address, so it cannot see the jeelive.ai sign-in. One top-level visit (a "bounce") to the
website's /api/rapid-fire/connect comes back with a one-time code (a student is signed in in this browser) or guest=1
(nobody, or a staff login). Our server swaps the code once, with its PKCE verifier and APP_SERVER_KEY, for a link id and
the student. The link id stays on this server; the browser keeps only an httpOnly cookie naming its session here.
A link lives exactly as long as that website sign-in: the website's check says when it ended, and its sign-out notice
(POST /api/rf/website-signout) ends it at once. An open tab asks at least every 25 s, and a score is saved only after a
check of the last few seconds; an ended link makes the browser play as its guest. The website out of reach never stops
a game: up to TRUST_SECONDS after the last good check the student plays on, then as a guest until a check succeeds.
Nothing personal goes in a link, a page or a log (the return address's code and state are cut from the access log).
"""
import asyncio
import base64
import hashlib
import hmac
import logging
import os
import re
import secrets
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlsplit

import httpx
from client_ip import client_ip
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, RedirectResponse

from rf_access import token_digest

RETURN_TO = "https://jeelive-mobile.emergent.host/api/arena/website-signin"  # registered with the website, exactly this
LIVE_HOST = urlsplit(RETURN_TO).netloc
STATE_COOKIE, WEB_COOKIE, BACK_COOKIE = "jl_rf_state", "jl_rf_web", "jl_rf_back"
# The website sends a student back only to the live address, so only there is a bounce worth making. Tests on the preview
# set this cookie to bounce anyway (they bring the student back to the preview themselves).
TEST_COOKIE = "jl_rf_bounce_test"
NO_STORE = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}
TOKEN = re.compile(r"^[A-Za-z0-9_-]{43}$")  # codes, link ids, states, verifiers and cookies: 32 random bytes, base64url
UID = re.compile(r"^[A-Za-z0-9-]{8,64}$")  # the same rule as rf_access.rf_user
HEX = re.compile(r"^[0-9a-f]{64}$")
ARENA_PATH = re.compile(r"^/api/arena(/[A-Za-z0-9._~%()\[\]-]+)*/?$")
# A link checked longer ago than this is checked again: for a grant or the tab's own look (CHECK_EVERY), before a score is
# saved (SCORE_CHECK), during a match (PLAY_CHECK). With no good check for TRUST_SECONDS the browser plays as a guest.
CHECK_EVERY, SCORE_CHECK, PLAY_CHECK, TRUST_SECONDS = 20, 5, 25, 60
SCORE_SAVES = re.compile(r"^/api/rf/(sessions/[^/]+/complete|sessions/offline|daily/finish)$")
PLAY_WRITES = re.compile(r"^/api/rf/(duels/[^/]+/answer|daily/answer)$")
HANDOFF_MINUTES, GRANT_MINUTES = 10, 15
MESSAGES = {
    "no_link": "No jeelive.ai sign-in is joined to Rapid Fire in this browser.",
    "link_ended": "Aap jeelive.ai se sign out ho gaye. Rapid Fire ab guest ki tarah chal raha hai.",
    "unverified": "jeelive.ai abhi jawab nahi de raha. Rapid Fire tab tak guest ki tarah chal raha hai.",
}
log = logging.getLogger("rf_website")


def _now():
    return datetime.now(timezone.utc)


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _token() -> str:
    return secrets.token_urlsafe(32)


def challenge(verifier: str) -> str:
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()


def _aware(moment):
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def website() -> str:
    return os.environ.get("JEELIVE_API", "https://jeelive.ai/api").rstrip("/")


def _relay() -> dict:
    key = os.environ.get("APP_SERVER_KEY", "")
    return {"X-JL-Relay": key} if key else {}


def arena_path(path) -> str:
    """Where the browser goes after a bounce: an arena page of our own, never anything else. No encoded, dot or
    backslash segments (a browser would resolve them out of the arena), and never the bounce's own doors (one bounce
    per load)."""
    path = str(path or "").split("?")[0].split("#")[0]
    plain = ARENA_PATH.fullmatch(path) and not any(bit in path for bit in ("//", "..", "%", "\\"))
    door = path.rstrip("/") in ("/api/arena/website-connect", "/api/arena/website-signin")
    return path if plain and not door else "/api/arena"


BOUNCES_PER_MINUTE = 120  # from one network, as the website's own connect allows (contract point 1)
_bounces: dict = {}


def too_many_bounces(ip: str) -> bool:
    """More than BOUNCES_PER_MINUTE from one network: that visit plays as a guest at once instead (no handoff made)."""
    now = time.monotonic()
    recent = [t for t in _bounces.get(ip, ()) if now - t < 60]
    busy = len(recent) >= BOUNCES_PER_MINUTE
    if not busy:
        recent.append(now)
    _bounces[ip] = recent
    if len(_bounces) > 50_000:
        _bounces.pop(next(iter(_bounces)))
    return busy


_client = None


def http() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=3.0), headers={"User-Agent": "jeelive-app-rapid-fire/1.0"})
    return _client


def _data(response):
    """The website's usual wrapper {data, error, meta}: the answer inside it."""
    body = response.json()
    return body.get("data") if isinstance(body, dict) and isinstance(body.get("meta"), dict) and "data" in body else body


# The website within reach, remembered for 30 s (a bounce to a website that does not answer would leave the browser on an
# error page, so then the arena plays as a guest without one).
_reach = {"at": -1e9, "up": True}


def _heard(up: bool):
    _reach["up"], _reach["at"] = up, time.monotonic()


async def website_up() -> bool:
    if time.monotonic() - _reach["at"] < 30:
        return _reach["up"]
    _heard(_reach["up"])  # one look at a time
    try:
        _heard((await http().get(website() + "/rapid-fire/state", timeout=2.0)).status_code < 500)
    except httpx.HTTPError:
        _heard(False)
    return _reach["up"]


# The website's check, asked once for every link that needs it at about the same moment (500 ids per call at most).
_waiting: dict = {}
_round = {"task": None}


async def ask(link: str):
    """True: that website sign-in is still on. False: it ended for good. None: the website could not be asked."""
    future = asyncio.get_running_loop().create_future()
    _waiting.setdefault(link, []).append(future)
    if _round["task"] is None:
        _round["task"] = asyncio.create_task(_check_round())
    try:
        return await asyncio.wait_for(asyncio.shield(future), 4.5)
    except asyncio.TimeoutError:
        return None


async def _check_round():
    await asyncio.sleep(0.15)
    batch = dict(_waiting)
    _waiting.clear()
    _round["task"] = None  # whoever asks from here on starts the next round
    ids = list(batch)
    for start in range(0, len(ids), 500):
        chunk, result = ids[start:start + 500], None
        try:
            response = await http().post(website() + "/rapid-fire/check", json={"links": chunk}, headers=_relay(), timeout=3.0)
            if response.status_code == 200:
                links = (_data(response) or {}).get("links")
                result = links if isinstance(links, dict) else None
            _heard(response.status_code < 500)
        except (httpx.HTTPError, ValueError):
            _heard(False)
        for link in chunk:
            for future in batch[link]:
                if not future.done():
                    future.set_result(None if result is None else result.get(link) is True)


# A link row, read again from Mongo at most every 5 s by this process (a sign-out notice drops it here at once).
_rows: dict = {}


async def link_row(db, link_hash: str):
    hit = _rows.get(link_hash)
    if hit and time.monotonic() - hit[1] < 5:
        return hit[0]
    row = await db.rf_web_links.find_one({"_id": link_hash})
    _rows[link_hash] = (row, time.monotonic())
    while len(_rows) > 100_000:
        _rows.pop(next(iter(_rows)))
    return row


async def end_links(db, hashes: list, reason: str):
    await db.rf_web_links.update_many({"_id": {"$in": hashes}, "active": True}, {"$set": {"active": False, "ended_at": _now(), "reason": reason}})
    for link_hash in hashes:
        _rows.pop(link_hash, None)


async def freshen(db, row, within: float) -> str:
    """"on", "link_ended" or "unverified" for a link row, asking the website when its last good check is older than `within` s."""
    if not row or not row.get("active"):
        return "link_ended"
    age = (_now() - _aware(row["checked_at"])).total_seconds()
    if age <= within:
        return "on"
    alive = await ask(row["link"])
    if alive is True:
        at = _now()
        await db.rf_web_links.update_one({"_id": row["_id"]}, {"$set": {"checked_at": at}})
        _rows[row["_id"]] = ({**row, "checked_at": at}, time.monotonic())
        return "on"
    if alive is False:
        await end_links(db, [row["_id"]], "check")
        return "link_ended"
    return "on" if age <= TRUST_SECONDS else "unverified"


async def web_gate(db, grant: dict, method: str, path: str):
    """The Rapid Fire guard's question for a grant that came from a website link: None (play on) or the 401 code."""
    within = (SCORE_CHECK if method == "POST" and SCORE_SAVES.match(path)
              else PLAY_CHECK if method == "POST" and PLAY_WRITES.match(path) else TRUST_SECONDS)
    state = await freshen(db, await link_row(db, grant["web"]), within)
    return None if state == "on" else state


async def ensure_indexes(db):
    await db.rf_web_handoffs.create_index("expires_at", expireAfterSeconds=0)  # a bounce's state and verifier: ten minutes
    await db.rf_web_links.create_index("uid")
    await db.rf_web_sessions.create_index("link")


class RedactReturn(logging.Filter):
    """Keep the website's one-time code and our state out of the access log."""
    def filter(self, record):
        if isinstance(record.args, tuple):
            record.args = tuple(re.sub(r"(/api/arena/website-signin)\?\S*", r"\1?[REDACTED]", arg) if isinstance(arg, str) else arg
                                for arg in record.args)
        return True


def _keep(response, name: str, value: str, path: str, seconds: int):
    response.set_cookie(name, value, max_age=seconds, path=path, secure=True, httponly=True, samesite="lax")


def _drop(response, name: str, path: str):
    response.delete_cookie(name, path=path, secure=True, httponly=True, samesite="lax")


async def browser_session(db, request: Request):
    token = request.cookies.get(WEB_COOKIE, "")
    return await db.rf_web_sessions.find_one({"_id": _sha(token), "ended_at": None}) if TOKEN.fullmatch(token) else None


async def swap(code: str, verifier: str):
    """The website's code, swapped once for the student and a link id (None on any trouble: the browser plays as a guest)."""
    try:
        response = await http().post(website() + "/rapid-fire/exchange", json={"code": code, "verifier": verifier, "return_to": RETURN_TO}, headers=_relay())
        _heard(response.status_code < 500)
        if response.status_code != 200:
            log.info("A Rapid Fire sign-in code was not swapped (HTTP %s).", response.status_code)
            return None
        data = _data(response)
    except (httpx.HTTPError, ValueError):
        _heard(False)
        return None
    student = data.get("student") if isinstance(data, dict) else None
    link = data.get("link") if isinstance(data, dict) else None
    if not isinstance(student, dict) or not isinstance(link, str) or not TOKEN.fullmatch(link) or not isinstance(student.get("id"), str) or not UID.fullmatch(student["id"]):
        return None
    name = re.sub(r"\s+", " ", str(student.get("name") or "")).strip()[:40]
    mobile = student.get("mobile") if isinstance(student.get("mobile"), str) else ""
    return {"link": link, "uid": student["id"], "name": "" if name == "Learner" else name, "mobile": mobile}


async def stop(db, request: Request, response, keep_cookie=False):
    """This browser's session here ends (its student is gone from this browser)."""
    current = await browser_session(db, request)
    if current:
        await db.rf_web_sessions.update_one({"_id": current["_id"]}, {"$set": {"ended_at": _now()}})
    if not keep_cookie:
        _drop(response, WEB_COOKIE, "/api")


async def start(db, request: Request, response, student: dict):
    from account_deletion import pending
    if await pending(db, student["uid"]):
        return await stop(db, request, response)
    link_hash, at = _sha(student["link"]), _now()
    await db.rf_web_links.update_one({"_id": link_hash}, {"$set": {"link": student["link"], "uid": student["uid"], "active": True, "checked_at": at},
                                                          "$setOnInsert": {"created_at": at}}, upsert=True)
    _rows.pop(link_hash, None)
    await stop(db, request, response, keep_cookie=True)  # an earlier student of this browser is replaced completely
    token = _token()
    await db.rf_web_sessions.insert_one({"_id": _sha(token), "link": link_hash, "uid": student["uid"], "created_at": at, "ended_at": None})
    _keep(response, WEB_COOKIE, token, "/api", 400 * 86400)  # no timer of its own: the link decides
    try:  # the name the boards show, as a phone sign-in notes it (rf_access.access)
        from social import remember_identity
        from student_numbers import note_later
        user = {"id": student["uid"], "name": student["name"] or None, "display_name": student["name"] or None, "phone": student["mobile"]}
        await remember_identity(db, student["uid"], user)
        await note_later(db, student["uid"], user)
    except Exception:  # noqa: BLE001 - the sign-in itself never waits on the boards
        log.warning("A website student's Rapid Fire name was not noted.")


def make_router(db):
    r = APIRouter()
    access_log = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, RedactReturn) for f in access_log.filters):
        access_log.addFilter(RedactReturn())

    def back(response):
        # "This load came straight back from the website": the arena reads it once and does not bounce again (contract
        # point 2). Set only when this server sends the browser back, so an abandoned trip (a student who left the
        # website's sign-in page and opened the arena again) never looks like a return. Not personal, 60 s.
        response.set_cookie(BACK_COOKIE, "1", max_age=60, path="/api/arena", secure=True, httponly=False, samesite="lax")
        return response

    @r.get("/arena/website-connect", include_in_schema=False)
    async def connect(request: Request, prompt: str = "none", next: str = "/api/arena"):  # noqa: A002 - the query's name
        target = arena_path(next)
        prompt = prompt if prompt in ("none", "login", "signup") else "none"
        host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(",")[0].strip().lower()
        if (host != LIVE_HOST and request.cookies.get(TEST_COOKIE) != "1") or too_many_bounces(client_ip(request)) or not await website_up():
            return back(RedirectResponse(target, 303, headers=NO_STORE))  # nobody to ask from here: this visit plays as a guest
        state, verifier = _token(), _token()
        await db.rf_web_handoffs.insert_one({"_id": _sha(state), "verifier": verifier, "next": target, "used": False,
                                             "expires_at": _now() + timedelta(minutes=HANDOFF_MINUTES)})
        query = urlencode({"return_to": RETURN_TO, "state": state, "challenge": challenge(verifier), "prompt": prompt})
        response = RedirectResponse(website() + "/rapid-fire/connect?" + query, 302, headers=NO_STORE)
        _keep(response, STATE_COOKIE, state, "/api/arena", HANDOFF_MINUTES * 60)
        return response

    @r.get("/arena/website-signin", include_in_schema=False)
    async def signin(request: Request, code: str = "", state: str = "", guest: str = ""):
        kept, handoff = request.cookies.get(STATE_COOKIE, ""), None
        if state and kept and len(state) <= 128 and hmac.compare_digest(state.encode(), kept.encode()):
            handoff = await db.rf_web_handoffs.find_one_and_update({"_id": _sha(state), "used": False, "expires_at": {"$gt": _now()}},
                                                                   {"$set": {"used": True}})
        # Always straight on to a clean arena address: no code or state stays in the address bar or the history.
        response = back(RedirectResponse(handoff["next"] if handoff else "/api/arena", 303, headers=NO_STORE))
        _drop(response, STATE_COOKIE, "/api/arena")
        if not handoff:
            return response  # not this browser's bounce, or one already used: nothing changes
        if TOKEN.fullmatch(code):
            student = await swap(code, handoff["verifier"])
            if student:
                await start(db, request, response, student)
        elif guest == "1":
            await stop(db, request, response)  # nobody (or a staff login) on the website in this browser
        return response

    async def look(request: Request):
        current = await browser_session(db, request)
        state = await freshen(db, await link_row(db, current["link"]), CHECK_EVERY) if current else "no_link"
        if state == "on":
            from account_deletion import pending
            if await pending(db, current["uid"]):
                state = "link_ended"
        return current, state

    @r.get("/rf/web/session")
    async def session(request: Request):
        current, state = await look(request)
        if state != "on":
            response = JSONResponse({"detail": MESSAGES[state], "code": state}, 401, headers=NO_STORE)
            if state != "unverified":  # kept while the website is out of reach: a later check may still say "on"
                await stop(db, request, response)
            return response
        token, expiry = _token(), _now() + timedelta(minutes=GRANT_MINUTES)
        await db.rf_access.insert_one({"digest": token_digest(token), "uid": current["uid"], "sid": "", "web": current["link"], "expires_at": expiry})
        name = (await db.rf_profiles.find_one({"uid": current["uid"]}, {"_id": 0, "name": 1}) or {}).get("name") or "Learner"
        return JSONResponse({"token": token, "user_id": current["uid"], "expires_at": expiry.isoformat(), "user": {"id": current["uid"], "name": name}},
                            headers=NO_STORE)

    @r.get("/rf/web/status")
    async def status(request: Request):
        current, state = await look(request)
        return JSONResponse({"state": state, "user_id": current["uid"] if state == "on" else None}, headers=NO_STORE)

    @r.post("/rf/web/signout")
    async def signout(request: Request):
        response = JSONResponse({"ok": True}, headers=NO_STORE)
        await stop(db, request, response)
        return response

    @r.post("/rf/website-signout")
    async def website_signout(request: Request):
        key, given = os.environ.get("APP_SERVER_KEY", ""), request.headers.get("x-jl-relay", "")
        if len(key) < 24 or not hmac.compare_digest(given.encode(), key.encode()):
            return JSONResponse({"detail": "Only the website can send this."}, 401, headers=NO_STORE)
        try:
            body = await request.json()
        except ValueError:
            body = None
        hashes = body.get("links_sha256") if isinstance(body, dict) else None
        if not isinstance(hashes, list):
            return JSONResponse({"detail": "links_sha256 is needed."}, 400, headers=NO_STORE)
        hashes = [h for h in hashes[:1000] if isinstance(h, str) and HEX.fullmatch(h)]
        if hashes:  # unknown ones simply match nothing; a second notice finds them ended already
            await end_links(db, hashes, re.sub(r"[^a-z_]", "", str(body.get("reason") or ""))[:32] or "website")
        return JSONResponse({"ok": True}, headers=NO_STORE)

    return r
