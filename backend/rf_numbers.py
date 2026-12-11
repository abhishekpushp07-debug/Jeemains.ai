"""Rapid Fire Phase 3: how many guests and players (owner, 8 Dec 2026).

A guest is a visitor who plays Rapid Fire without signing in ("Guest N", rf_guest.py). These numbers come only from
our own records, never from a student's device:
  guests ever      every Guest N ever given (db.rf_guests)
  seen 1 / 7 / 30  guests who opened Rapid Fire in the last 1, 7 or 30 days (rf_guests.seen_at)
  guests played    guests who finished at least one paid match, ever (db.rf_awards, the paid-match ledger)
  per India day    new_guests (Guest numbers given that day), guest_players and guest_matches (paid matches a guest
                   finished that day), student_players (real students who finished one; TEST names left out, as on
                   the CEO dashboard's /rapid/daily); jee_players / neet_players: everyone (guests and students) who
                   finished a paid match of that exam that day (Witcircle v6 part 3)
Only counts leave this file: no guest secret, no name, no address. Preview numbers include test guests.

Doors: the owner page GET /api/owner/rapid (owner sign-in, last 14 days) and the CEO dashboard GET /api/ceo/rapid/guests
(bearer token, ?from=&to= IST dates, by default the last 30 days; include_test=1 keeps TEST students in).
"""
import re
import secrets
from datetime import datetime, timedelta, timezone
from html import escape

from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse

from ceo_api import WEBSITE_ID, _auth, _days, _window
from owner_panel import NO_STORE, owner_session
from rf_guest import PREFIX

GUEST = "^" + re.escape(PREFIX)
OWNER_DAYS = 14
IST_DAY = {"format": "%Y-%m-%d", "timezone": "+05:30"}


async def students(db, include_test: int = 0) -> dict:
    """The filter on a `uid` field that keeps students only: a website id, and (unless include_test) no TEST name."""
    if include_test:
        return {"$regex": WEBSITE_ID}
    named = await db.rf_profiles.distinct("uid", {"uid": {"$regex": WEBSITE_ID}, "name": {"$regex": "^TEST"}})
    return {"$regex": WEBSITE_ID, "$nin": named}


async def numbers(db, days: list[str], who: dict) -> dict:
    start, end = _window(days)
    paid = {"ts": {"$gte": start, "$lt": end}, "reward": {"$exists": True}}
    day_of_ts = {"$dateToString": {**IST_DAY, "date": {"$toDate": {"$multiply": ["$ts", 1000]}}}}

    async def per_day(match: dict, key: str) -> dict:
        """How many different `key`s (players or matches) per India day."""
        out = {}
        async for r in await db.rf_awards.aggregate([{"$match": match}, {"$group": {"_id": {"d": day_of_ts, "k": key}}},
                                                      {"$group": {"_id": "$_id.d", "n": {"$sum": 1}}}], allowDiskUse=True):
            out[r["_id"]] = r["n"]
        return out

    guest_players = await per_day({**paid, "uid": {"$regex": GUEST}}, "$uid")
    guest_matches = await per_day({**paid, "uid": {"$regex": GUEST}}, "$ref")
    student_players = await per_day({**paid, "uid": who}, "$uid")
    # Witcircle v6 part 3: players by exam, the same people as above (guests and real students); matches from before
    # the exam mark were all JEE.
    people = {"$or": [{"uid": {"$regex": GUEST}}, {"uid": who}]}
    by_exam = {e: await per_day({**paid, **people, "exam": "NEET" if e == "NEET" else {"$ne": "NEET"}}, "$uid") for e in ("JEE", "NEET")}
    lo, hi = datetime.fromtimestamp(start, timezone.utc), datetime.fromtimestamp(end, timezone.utc)
    new = {r["_id"]: r["n"] async for r in await db.rf_guests.aggregate([
        {"$match": {"created_at": {"$gte": lo, "$lt": hi}}},
        {"$group": {"_id": {"$dateToString": {**IST_DAY, "date": "$created_at"}}, "n": {"$sum": 1}}}])}
    now = datetime.now(timezone.utc)
    seen = {f"seen_{d}d": await db.rf_guests.count_documents({"seen_at": {"$gte": now - timedelta(days=d)}}) for d in (1, 7, 30)}
    played = [r async for r in await db.rf_awards.aggregate([{"$match": {"uid": {"$regex": GUEST}, "reward": {"$exists": True}}},
                                                             {"$group": {"_id": "$uid"}}, {"$count": "n"}], allowDiskUse=True)]
    totals = {"guests": await db.rf_guests.count_documents({}), **seen, "guests_played": played[0]["n"] if played else 0}
    rows = [{"date": d, "new_guests": new.get(d, 0), "guest_players": guest_players.get(d, 0), "guest_matches": guest_matches.get(d, 0),
             "student_players": student_players.get(d, 0), "jee_players": by_exam["JEE"].get(d, 0), "neet_players": by_exam["NEET"].get(d, 0)} for d in days]
    return {"from": days[0], "to": days[-1], "totals": totals, "rows": rows}


def make_router(db):
    router = APIRouter()

    @router.get("/ceo/rapid/guests")
    async def ceo_guests(authorization: str = Header(default=""), from_: str = Query("", alias="from"), to: str = "", include_test: int = 0):
        """Rapid Fire guests beside the students (see this file's top)."""
        _auth(authorization)
        return JSONResponse(await numbers(db, _days(from_, to), await students(db, include_test)), headers=NO_STORE)

    @router.get("/owner/rapid/data")
    async def owner_data(request: Request):
        s = await owner_session(db, request)
        today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
        days = [(today - timedelta(days=i)).isoformat() for i in range(OWNER_DAYS - 1, -1, -1)]
        return JSONResponse({"who": s["who"], **await numbers(db, days, await students(db))}, headers=NO_STORE)

    @router.get("/owner/rapid", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    return router


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Rapid Fire numbers — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}h2{font-size:18px;margin:0 0 4px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:0 14px}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
button:disabled{opacity:.4;cursor:default}.err{color:#ff8b8b;font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}.actions{display:flex;gap:10px;flex-wrap:wrap}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin-top:10px}.tile{border:1px solid #2a2a38;border-radius:12px;padding:12px}
.tile b{display:block;font-size:24px;line-height:1.2}.tile span{color:#8a8a9a;font-size:13px}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:right;padding:8px 6px;border-bottom:1px solid #1c1c26;white-space:nowrap}th:first-child,td:first-child{text-align:left}
@media (max-width:520px){main{padding:20px 14px 48px}}
</style></head><body><main data-testid="rapid-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="rapid-title">Rapid Fire numbers</h1>
<p>Guests are visitors who play Rapid Fire without signing in ("Guest N"). Counted from our server's own records: no guest's secret, name or address is shown. Preview numbers include test guests.</p>
<section id="login" class="card" data-testid="rapid-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="rapid-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="rapid-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" data-testid="rapid-login-error" role="alert"></p>
<button id="login-btn" class="primary" data-testid="rapid-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted" id="who" data-testid="rapid-who"></p><div class="actions"><button id="refresh" class="ghost" data-testid="rapid-refresh">Refresh</button><button id="logout" class="ghost" data-testid="rapid-logout">Sign out</button></div></div>
<div class="card"><h2>Guests</h2><div class="tiles" id="tiles" data-testid="rapid-tiles"></div></div>
<div class="card"><h2>Last 14 days (India's dates)</h2>
<p class="muted">Played = finished at least one match that day. Students: real students only (TEST names left out).</p>
<div id="days" data-testid="rapid-days"></div><p id="note" class="err" role="status" data-testid="rapid-note"></p></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(typeof b.detail==="string"?b.detail:"Something went wrong. Please try again."),{status:r.status});return b}
function show(signedIn){$("login").hidden=signedIn;$("panel").hidden=!signedIn}
const TILES=[["guests","Guests ever"],["seen_1d","Opened Rapid Fire, last 24 h"],["seen_7d","Last 7 days"],["seen_30d","Last 30 days"],["guests_played","Guests who played a match"]];
function render(b){$("who").textContent="Signed in as "+b.who+" · "+b.from+" to "+b.to;
$("tiles").replaceChildren(...TILES.map(([k,t])=>el("div",{class:"tile","data-testid":"rapid-tile-"+k},el("b",{text:String(b.totals[k])}),el("span",{text:t}))));
const head=el("tr",{},...["Date","New guests","Guests played","Guest matches","Students played","JEE players","NEET players"].map(t=>el("th",{text:t})));
const rows=[...b.rows].reverse().map(r=>el("tr",{"data-testid":"rapid-day-"+r.date},...[r.date,r.new_guests,r.guest_players,r.guest_matches,r.student_players,r.jee_players,r.neet_players].map(v=>el("td",{text:String(v)}))));
$("days").replaceChildren(el("div",{class:"scroll"},el("table",{},el("thead",{},head),el("tbody",{},...rows))))}
async function load(){$("note").textContent="";try{render(await call("rapid/data",{method:"GET",headers:{}}));show(true)}catch(x){if(x.status===401)show(false);else{show(true);$("note").textContent=x.message}}}
$("refresh").addEventListener("click",load);
$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();
</script></body></html>"""
