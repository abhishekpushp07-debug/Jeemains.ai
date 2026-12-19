"""JEELIVE website proxy (/api/jl/...): every platform signs in and reads its tests through here.

The app sends a session handle (X-JL-Sid); the website's cookies for it live in Mongo (`jl_jars`), so any server process
can serve any request of any student."""
import json
import os
import re
from datetime import datetime, timezone

import aiohttp
from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import Response

import account_deletion
import jl_sites
import login_guard
import partner_share
import review_accounts
import student_numbers
from client_ip import client_ip
from database import db, from_field, now_iso, to_field
from jl_transport import UpstreamError, WebsiteDown, canonical_request
from later import later
from load_guard import load
from rf_access import trust_key
from session_coordination import session_rotation
from social import name_kept

JEELIVE_API = os.environ['JEELIVE_API'].rstrip('/')
SID_RE = re.compile(r"^[A-Za-z0-9-]{16,64}$")
PASS_HEADERS = ("content-type", "retry-after", "location", "cache-control", "etag", "last-modified", "content-range", "accept-ranges")
# Which surface a sign-up, test start or submit came from (CEO data pipeline, 10 Dec 2026): the app names its platform in
# X-JL-Surface and this server passes it on to the website for these three calls only (with the relay key), so the
# website can keep sign-up channel "app". Any other value, or any other call, passes nothing.
SURFACES = {"android", "ios", "web"}
# A student's own report PDF and scorecard photo: the website marks them "public, max-age=60"; here they become
# "private" (the phone may still keep them a minute, a shared cache never), bytes untouched (10 Dec 2026).
OWN_FILES = re.compile(r"^attempts/[^/]+/analysis/(report\.pdf|share\.png)$")
JEELIVE_TOO = ("auth/phone", "auth/login")  # NEET sign-ins that, not NeetLive's, may be a jeelive.ai account's (forward_jeelive)
SURFACE_PATHS = re.compile(r"^(auth/phone/signup|sets/[^/]+/start|attempts/[^/]+/submit)$")


def surface_header(method: str, path: str, given: str) -> dict:
    given = (given or "").strip().lower()
    return {"X-JL-Surface": given} if method == "POST" and given in SURFACES and SURFACE_PATHS.match(path) else {}
JAR_IDLE_DAYS = 90  # a jar no request used for 90 days is removed by Mongo (TTL on seen_at)
JAR_TOUCH_SECONDS = 86400  # seen_at is refreshed at most once a day per jar, not on every request
WEB_INFLIGHT_LIMIT = int(os.environ.get("JL_MAX_INFLIGHT", "3000"))  # website calls waiting at once in one process

http: aiohttp.ClientSession | None = None  # the shared website client (pooled connections), opened at startup
router = APIRouter()


def client() -> aiohttp.ClientSession | None:
    return http


async def load_session(sid: str) -> tuple[dict, jl_sites.AccountSite]:
    """This phone's website cookies and the website they are for (jl_sites.py; a jar without a site is jeelive.ai's)."""
    # Always read from Mongo (one indexed read): with several server processes a per-process copy could send a
    # refresh cookie another process has just rotated, which signs the student out.
    jar = await db.jl_jars.find_one({"sid": sid}, {"_id": 0, "cookies": 1, "seen_at": 1, "site": 1})
    if not jar:
        return {}, jl_sites.JEELIVE
    now = datetime.now(timezone.utc)
    seen = jar.get("seen_at")
    if not isinstance(seen, datetime) or (now - seen.replace(tzinfo=timezone.utc)).total_seconds() > JAR_TOUCH_SECONDS:
        await later(db.jl_jars.update_one({"sid": sid}, {"$set": {"seen_at": now}}))  # nobody waits for the daily touch
    return {from_field(k): v for k, v in (jar.get("cookies") or {}).items()}, jl_sites.of_jar(jar)


async def load_jar(sid: str) -> dict:
    return (await load_session(sid))[0]


async def load_jeelive_jar(sid: str) -> dict:
    """The cookies of a jeelive.ai session only (owner checks on jeelive.ai): a NeetLive session's never go there."""
    cookies, site = await load_session(sid)
    return cookies if site is jl_sites.JEELIVE else {}


def cookie_changes(cookies: dict, headers) -> tuple[dict, list]:
    """The cookies a website answer sets (new or changed values) and the ones it expires."""
    sets, gone = {}, []
    for raw in headers.getall("set-cookie", []):
        first, *attrs = raw.split(";")
        if "=" not in first:
            continue
        name, value = first.split("=", 1)
        name, value = name.strip(), value.strip().strip('"')
        if any(a.strip().lower().startswith("max-age=0") for a in attrs) or value == "":
            sets.pop(name, None)
            gone.append(name)
        else:
            if name in gone:
                gone.remove(name)
            if cookies.get(name) != value:
                sets[name] = value
    return sets, gone


async def save_cookie_changes(sid: str, sets: dict, gone: list, uid: str = "", site: jl_sites.AccountSite | None = None):
    # One field per cookie, never the whole set: two servers renewing different cookies at the same moment both keep theirs.
    update = {"$set": {**{f"cookies.{to_field(k)}": v for k, v in sets.items()}, "updated_at": now_iso(), "seen_at": datetime.now(timezone.utc)}}
    if site is not None:  # the website these cookies are for (jl_sites.py)
        update["$set"]["site"] = site.key
    if uid:  # whose jar this is, so deleting that account can sign this device out
        update["$set"]["uid"] = uid
    if gone:
        update["$unset"] = {f"cookies.{to_field(k)}": "" for k in gone}
    await db.jl_jars.update_one({"sid": sid}, update, upsert=True)


@router.api_route("/jl/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def jeelive_proxy(path: str, request: Request, x_jl_sid: str = Header(...)):
    if not SID_RE.match(x_jl_sid):
        raise HTTPException(400, "Invalid session handle.")
    if load.inflight_web > WEB_INFLIGHT_LIMIT:  # the website is answering so slowly that calls pile up here: stop adding more
        return busy_website(5)
    async with session_rotation(db, x_jl_sid, path):
        return await forward_jeelive(path, request, x_jl_sid)


WEBSITE_BUSY = "The website is not answering right now. Your saved work is safe. Please try again in a moment."
TECHNICAL_TEXT = re.compile(r"cloudflare|origin (web )?server|malformed|bad gateway|gateway time|upstream|traceback|exception|internal server error|<html", re.I)


def busy_website(retry_after) -> Response:
    return Response(json.dumps({"data": None, "error": {"code": "website_unavailable", "message": WEBSITE_BUSY}, "meta": {"api_version": "1"}}),
                    status_code=503, media_type="application/json",
                    headers={"Cache-Control": "no-store", "Vary": "X-JL-Sid", "Retry-After": str(retry_after)})


def website_trouble(r) -> bool:
    """The website's own server trouble (21 Nov 2026: its origin answered 520 for ~1 minute and the app showed
    Cloudflare's technical text). Its own plain 500/503 messages still pass; everything else 5xx is replaced."""
    if r.status_code < 500:
        return False
    if r.status_code not in (500, 503):
        return True
    try:
        body = r.json()
    except ValueError:
        return True
    error = body.get("error") if isinstance(body, dict) else None
    message = error.get("message") if isinstance(error, dict) else body.get("detail") if isinstance(body, dict) else None
    return not isinstance(message, str) or not message.strip() or bool(TECHNICAL_TEXT.search(message))


async def whose_session(cookies: dict) -> str:
    """The account a jar's website session belongs to, asked of the website (auth/me). Only for a Change PIN whose jar
    does not say whose it is (review_accounts.py)."""
    if not cookies:
        return ""
    r = await canonical_request(http, "GET", f"{JEELIVE_API}/auth/me", path="auth/me", params=None, body=None,
                                headers={"Accept": "application/json", "Cookie": "; ".join(f"{k}={v}" for k, v in cookies.items())})
    return account_deletion.signed_in_uid(r) if r.is_success else ""


async def forward_jeelive(path: str, request: Request, x_jl_sid: str):
    cookies, site = await load_session(x_jl_sid)
    left = {}  # a sign-in on the other website: the old website's cookies, ended in the jar once this one succeeds
    if not cookies or (request.method == "POST" and path in account_deletion.SIGN_INS):
        # No session yet, or a sign-in / sign-up: the website this phone asks for (NeetLive from the app's NEET section,
        # jl_sites.py). A session already signed in stays on its own website for every other call.
        wanted = await jl_sites.asked(db, request)
        if wanted is not site:
            left, cookies, site = cookies, {}, wanted
    api_base = site.api
    if site is jl_sites.JEELIVE and path == "auth/pin" and request.method == "POST":  # a store review login whose PIN may not change (review_accounts.py)
        refused = await review_accounts.pin_change_refused(db, x_jl_sid, lambda: whose_session(cookies))
        if refused:
            return refused
    headers = {"Accept": request.headers.get("accept", "application/json")}
    if request.headers.get("content-type"):
        headers["Content-Type"] = request.headers["content-type"]
    for name in ("if-none-match", "if-modified-since", "if-range", "range"):
        if request.headers.get(name):
            headers[name] = request.headers[name]
    if cookies:
        headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
    ip = client_ip(request)  # only the verified student address: entries a caller wrote themselves are never passed on
    if ip:
        headers["X-Forwarded-For"] = ip
    headers.update(surface_header(request.method, path, request.headers.get("x-jl-surface", "")))
    body = await request.body()
    guard, paused = await login_guard.check(db, request, path, body)
    if paused:
        return paused
    try:
        r = await canonical_request(http, request.method, f"{api_base}/{path}", path=path,
                                    params=request.query_params, body=body or None, headers=headers)
    except WebsiteDown as down:  # the shield is shut: answered at once, nothing sent to the website
        return busy_website(down.retry_after)
    except UpstreamError:
        return Response(json.dumps({"data": None, "error": {"code": "upstream_unreachable",
                        "message": "Connection interrupted. Your last saved work is safe. Please try again."},
                        "meta": {"api_version": "1"}}), status_code=503, media_type="application/json", headers={'Cache-Control': 'no-store', 'Vary': 'X-JL-Sid'})
    if site is jl_sites.NEETLIVE and request.method == "POST" and path in JEELIVE_TOO and r.status_code == 401:
        # Not a NeetLive number + PIN: a NEET student whose account is on jeelive.ai signs in to it, as before (owner:
        # "Unhe JEE account par hi rehne do"). Only on a clear "wrong number or PIN"; a sign-up never goes there.
        was_jeelive = bool(left)
        jee_cookies = left if was_jeelive else {}
        jee_headers = {k: v for k, v in headers.items() if k != "Cookie"}
        if jee_cookies:
            jee_headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in jee_cookies.items())
        try:
            jee = await canonical_request(http, "POST", f"{jl_sites.JEELIVE.api}/{path}", path=path,
                                          params=request.query_params, body=body or None, headers=jee_headers)
        except UpstreamError:
            jee = None
        if jee is not None and jee.is_success:
            r, site, api_base = jee, jl_sites.JEELIVE, jl_sites.JEELIVE.api
            cookies, left = (jee_cookies, {}) if was_jeelive else ({}, cookies)
    if site is jl_sites.JEELIVE and path == login_guard.SIGN_IN and request.method == "POST" and r.status_code == 401:
        # A partner app student new to JEELIVE (partner_share.py; switched off until both sides pass the shared tests).
        r = await partner_share.join(db, http, body, headers) or r
    if guard:
        await login_guard.record(db, guard, r.status_code)
    sets, gone = cookie_changes(cookies, r.headers)
    uid = site.uid(account_deletion.signed_in_uid(r)) if path in account_deletion.SIGN_INS and r.is_success else ""
    if uid and await account_deletion.pending(db, uid):  # asked to be deleted: this app does not sign that account in again
        await account_deletion.end_session(http, "; ".join(f"{k}={v}" for k, v in sets.items()), api_base)
        return account_deletion.pending_response()
    if uid:  # the website's own answer: the student's number, name and exam for the CEO dashboard (after this answer)
        await student_numbers.note_later(db, uid, r, created=path == "auth/phone/signup")
    if left and r.is_success and sets:  # now signed in on the other website: the old website's cookies leave the jar
        gone += [k for k in left if k not in sets and k not in gone]
    if path == "auth/logout" and 200 <= r.status_code < 300:
        await db.jl_jars.delete_one({"sid": x_jl_sid})  # signed out: this session handle carries nothing any more
        await db.rf_trust.delete_one({"_id": trust_key(x_jl_sid, "")})  # nor can it keep playing while the website is down
    elif (sets or gone) and (not left or r.is_success):
        await save_cookie_changes(x_jl_sid, sets, gone, uid, site)
    if request.method == "PUT" and path == "profile/display-name" and r.is_success:
        await name_kept(db, x_jl_sid, r)  # the name the website just kept is the one Rapid Fire shows too
    if website_trouble(r):  # e.g. its Cloudflare "520" page: a plain line instead, and the app tries again
        return busy_website(r.headers.get("retry-after") or "5")
    out = {k: r.headers[k] for k in PASS_HEADERS if k in r.headers}
    out['Vary'] = 'X-JL-Sid'
    out[jl_sites.HEADER] = site.key  # the website this phone's account is on (src/api/client.ts)
    if OWN_FILES.match(path) and "cache-control" in out:
        out["cache-control"] = re.sub(r"\bpublic\b", "private", out["cache-control"])
    if path.startswith('auth/'):
        out['Cache-Control'] = 'no-store'
    content = jl_sites.player_ids(site, path, r.content) if r.is_success else r.content
    return Response(content=content, status_code=r.status_code, headers=out)
