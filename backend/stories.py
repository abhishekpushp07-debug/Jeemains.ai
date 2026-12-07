"""Home's Stories row (6 Dec 2026, plan/plan_contacts_stories.md): which of the nine feature stories show, in what
order, under what name, and which ones are "Jaldi aa raha" (soon).

GET /api/app/stories is public and the same for every student (no sign-in, nothing personal). The owner changes it on
/api/owner/stories (the same sign-in as the deletion panel and App Health). The app itself knows what every story id
opens; this server only orders, names and switches them. So an id the app does not know is never accepted, and a story
added to the app later shows in its default place until the owner moves it. A phone sees a change within a minute."""
import hashlib
import json
import os
import re
import secrets
import time
from datetime import date as Day, datetime, timezone
from html import escape
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field

from owner_panel import NO_STORE, owner_session

# id, default name, default state. live = opens its story; soon = "Jaldi aa raha"; hidden = not in the row.
STORIES = (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"),
           ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"),
           ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))
IDS = tuple(s[0] for s in STORIES)
NAME_MAX, KEEP_HISTORY, FRESH_S = 24, 50, 30
# Stories 2.0 (plan/plan.md §1): one 12-hour edition for every student, from 00:00 and 12:00 India time. The public
# answer carries the edition, our clock and the next change, so a phone with a wrong clock still shows the right one.
EDITION_S, IST_S = 12 * 3600, 19800
State = Literal["live", "soon", "hidden"]
# Stories 2.0, pocket 5: the three coming-soon stories' exam dates (India's calendar; the phone counts the days) and
# pictures. A date is only ever an official one: the app ships with JEE Advanced 2027's (23 May 2027) and none for
# COMEDK and WBJEE; the owner sets, changes or removes each on the owner page.
SOON_IDS = ("comedk", "wb", "advanced")
DATE_DEFAULTS = {"advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in"}}
DATE_MIN, DATE_MAX = Day(2026, 1, 1), Day(2030, 12, 31)
DATE_RE, SOURCE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$"), re.compile(r"^https://[^\s<>\"']+$")
# The pictures live in Emergent Object Storage (stories_art_upload.py puts them there and records them in
# db.story_art); our server keeps the few bytes in memory and phones keep them for a year per version.
STORAGE_URL = ((os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"


def edition_of(t: float) -> int:
    return int((t + IST_S) // EDITION_S)


def clock(t: float) -> dict:
    e = edition_of(t)
    return {"edition": e, "now": int(t * 1000), "next_at": ((e + 1) * EDITION_S - IST_S) * 1000}


class Story(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=NAME_MAX)
    state: State


class Stories(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[Story] = Field(min_length=1, max_length=len(STORIES))


class ExamDate(BaseModel):
    """One coming-soon story's exam date from the owner page; no date = not announced."""
    model_config = ConfigDict(extra="forbid")
    id: Literal["comedk", "wb", "advanced"]
    date: str | None = Field(default=None, max_length=10)
    source: str | None = Field(default=None, max_length=300)


def date_checked(d: ExamDate) -> dict:
    if d.date is None:
        return {"date": None, "source": None}
    if not DATE_RE.match(d.date):
        raise HTTPException(422, "Write the date as YYYY-MM-DD.")
    try:
        day = Day.fromisoformat(d.date)
    except ValueError:
        raise HTTPException(422, "That date does not exist.") from None
    if not DATE_MIN <= day <= DATE_MAX:
        raise HTTPException(422, "Pick a date from 2026 to 2030.")
    source = (d.source or "").strip() or None
    if source and not SOURCE_RE.match(source):
        raise HTTPException(422, "The source must be an https:// link.")
    return {"date": day.isoformat(), "source": source}


def dates_of(saved) -> dict:
    """Each coming-soon story's date and source: the owner's (a removed one stays removed), else what the app ships with."""
    out = {}
    for sid in SOON_IDS:
        it = saved.get(sid) if isinstance(saved, dict) else None
        out[sid] = ({"date": it.get("date"), "source": it.get("source")} if isinstance(it, dict) and "date" in it
                    else dict(DATE_DEFAULTS.get(sid, {"date": None, "source": None})))
    return out


def owner_dates(saved) -> dict:
    """dates_of plus who saved each one and when, for the owner page."""
    out = dates_of(saved)
    for sid, d in out.items():
        it = saved.get(sid) if isinstance(saved, dict) else None
        at = it.get("at") if isinstance(it, dict) else None
        d.update(by=it.get("by") if isinstance(it, dict) else None,
                 at=at.replace(tzinfo=timezone.utc).isoformat() if isinstance(at, datetime) else None)
    return out


def defaults() -> list[dict]:
    return [{"id": i, "name": n, "state": s} for i, n, s in STORIES]


def merged(saved) -> list[dict]:
    """The owner's order, names and states for the ids the app knows; any other built-in story after them as it ships."""
    base = {d["id"]: d for d in defaults()}
    out, seen = [], set()
    for it in saved if isinstance(saved, list) else []:
        sid = it.get("id") if isinstance(it, dict) else None
        if sid in base and sid not in seen:
            name = str(it.get("name") or "").strip()
            out.append({"id": sid, "name": name if 0 < len(name) <= NAME_MAX else base[sid]["name"],
                        "state": it.get("state") if it.get("state") in ("live", "soon", "hidden") else base[sid]["state"]})
            seen.add(sid)
    return out + [d for d in defaults() if d["id"] not in seen]


def version_of(items: list[dict]) -> str:
    return hashlib.sha1(json.dumps(items, separators=(",", ":")).encode()).hexdigest()[:12]


def checked(data: Stories) -> list[dict]:
    ids = [s.id for s in data.items]
    if sorted(ids) != sorted(IDS):
        raise HTTPException(422, "Send each of the nine stories once: " + ", ".join(IDS) + ".")
    items = []
    for s in data.items:
        name = " ".join(s.name.split())
        if not name or any(ord(ch) < 32 for ch in name):
            raise HTTPException(422, f"The name of '{s.id}' cannot be empty.")
        items.append({"id": s.id, "name": name, "state": s.state})
    return items


def make_router(db):
    router = APIRouter()
    cache = {"at": 0.0, "body": None}
    arts: dict = {}  # story id -> its db.story_art record (refreshed with the row)
    blobs: dict = {}  # storage path -> the picture's bytes (three small pictures)
    storage = {"key": None}

    async def current() -> dict:
        if cache["body"] is None or time.monotonic() - cache["at"] > FRESH_S:
            doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "items": 1, "dates": 1}) or {}
            items = merged(doc.get("items"))
            found = {a["_id"]: a async for a in db.story_art.find({"_id": {"$in": list(SOON_IDS)}}, {"history": 0})}
            arts.clear()
            arts.update({k: a for k, a in found.items() if isinstance(a.get("path"), str) and isinstance(a.get("sha"), str)})
            cache.update(at=time.monotonic(), body={"version": version_of(items), "items": items,
                                                    "dates": {k: v["date"] for k, v in dates_of(doc.get("dates")).items()},
                                                    "art": {k: a["sha"] for k, a in arts.items()}})
        return cache["body"]

    async def fetch_art(path: str) -> bytes:
        key = os.environ.get("EMERGENT_LLM_KEY")
        if not key:
            raise HTTPException(503, "The picture is not available right now.")
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                for attempt in (0, 1):
                    if storage["key"] is None:
                        r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
                        r.raise_for_status()
                        storage["key"] = r.json()["storage_key"]
                    r = await c.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": storage["key"]})
                    if r.status_code in (401, 403) and attempt == 0:
                        storage["key"] = None
                        continue
                    r.raise_for_status()
                    return r.content
        except (httpx.HTTPError, KeyError, ValueError):
            pass
        raise HTTPException(503, "The picture is not available right now.")

    async def owner_extra() -> dict:
        doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "dates": 1}) or {}
        return {"dates": owner_dates(doc.get("dates"))}

    @router.get("/app/stories")
    async def public():
        # The clock is read for each answer (outside the 30-second copy of the row).
        # The phone learns our server's clock from this answer: never kept by a cache (it would be off by its age).
        return JSONResponse({**await current(), **clock(time.time())}, headers={"Cache-Control": "no-store"})

    @router.get("/app/stories/art/{sid}")
    async def picture(sid: str, request: Request, v: str = ""):
        """A coming-soon story's picture. Asked for with its version (?v=, from the row's answer) it is kept for a year."""
        await current()
        rec = arts.get(sid) if sid in SOON_IDS else None
        if not rec:
            raise HTTPException(404, "No picture for this story.")
        tag = f'"{rec["sha"]}"'
        headers = {"Cache-Control": "public, max-age=31536000, immutable" if v == rec["sha"] else "public, max-age=300",
                   "ETag": tag, "X-Content-Type-Options": "nosniff"}
        if request.headers.get("if-none-match") == tag:
            return Response(status_code=304, headers=headers)
        data = blobs.get(rec["path"])
        if data is None:
            data = blobs[rec["path"]] = await fetch_art(rec["path"])
        return Response(data, media_type=rec.get("type") or "image/webp", headers=headers)

    @router.get("/owner/stories", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    @router.get("/owner/stories/data")
    async def read(request: Request):
        s = await owner_session(db, request)
        doc = await db.app_settings.find_one({"_id": "stories"}, {"_id": 0, "updated_at": 1, "by": 1}) or {}
        at = doc.get("updated_at")
        return JSONResponse({"who": s["who"], **await current(), "defaults": defaults(),
                             "updated_at": at.replace(tzinfo=timezone.utc).isoformat() if isinstance(at, datetime) else None,
                             "updated_by": doc.get("by"), **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/data")
    async def save(data: Stories, request: Request):
        s = await owner_session(db, request, write=True)
        items, now = checked(data), datetime.now(timezone.utc)
        await db.app_settings.update_one({"_id": "stories"}, {"$set": {"items": items, "updated_at": now, "by": s["who"]},
                                                              "$push": {"history": {"$each": [{"at": now, "by": s["who"], "items": items}], "$slice": -KEEP_HISTORY}}},
                                         upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": s["who"], **await current(), "defaults": defaults(), "updated_at": now.isoformat(), "updated_by": s["who"],
                             **await owner_extra()}, headers=NO_STORE)

    @router.put("/owner/stories/dates")
    async def save_date(data: ExamDate, request: Request):
        """Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history."""
        s = await owner_session(db, request, write=True)
        entry = {**date_checked(data), "by": s["who"], "at": datetime.now(timezone.utc)}
        await db.app_settings.update_one({"_id": "stories"}, {"$set": {f"dates.{data.id}": entry},
                                                              "$push": {"date_history": {"$each": [{"id": data.id, **entry}], "$slice": -KEEP_HISTORY}}},
                                         upsert=True)
        cache.update(at=0.0, body=None)
        return JSONResponse({"who": s["who"], **await owner_extra()}, headers=NO_STORE)

    return router


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Home stories — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input,select{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:0 14px}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
button:disabled{opacity:.4;cursor:default}.err{color:#ff8b8b;font-weight:600}.ok{color:#4ade80;font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}.actions{display:flex;gap:10px;flex-wrap:wrap}
.story{display:grid;grid-template-columns:32px 1fr 150px 96px;gap:10px;align-items:center;border-bottom:1px solid #1c1c26;padding:10px 0}
.story input,.story select{min-height:44px}.n{color:#8a8a9a;font-weight:800;text-align:center}.moves{display:flex;gap:6px}.moves button{min-width:44px;padding:0}
.hidden-row input{color:#8a8a9a}
h2{font-size:18px;margin:0 0 4px}.date{display:grid;gap:8px;border-bottom:1px solid #1c1c26;padding:14px 0}.date label{margin:0}.date p{margin:0}
@media (max-width:520px){main{padding:20px 14px 48px}.story{grid-template-columns:28px 1fr 96px;}.story select{grid-column:2/3}.moves{grid-column:3/4;grid-row:1/3;flex-direction:column;align-items:flex-end}}
</style></head><body><main data-testid="stories-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="stories-title">Home stories</h1>
<p>The row of stories at the top of the app's Home. Change the order with the arrows, the name a student reads, and whether a story opens, says "Jaldi aa raha" or is hidden. Phones see a saved change within a minute; no new app build.</p>
<section id="login" class="card" data-testid="stories-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="stories-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="stories-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" data-testid="stories-login-error" role="alert"></p>
<button id="login-btn" class="primary" data-testid="stories-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted"><span id="who" data-testid="stories-who"></span><span id="updated" data-testid="stories-updated"></span></p>
<div class="actions"><button id="logout" class="ghost" data-testid="stories-logout">Sign out</button></div></div>
<div class="card"><div id="list" data-testid="stories-list"></div>
<p id="note" role="status" data-testid="stories-note"></p>
<div class="actions"><button id="save" class="primary" data-testid="stories-save">Save</button><button id="reset" class="ghost" data-testid="stories-reset">Back to the default</button></div></div>
<div class="card" data-testid="stories-dates"><h2>Exam dates</h2>
<p class="muted">Shown on the three coming-soon stories, counted by India's date: the days left, then "today", then "over". Write a date only once it is official. With no date a student reads "Tareekh abhi announce nahi hui".</p>
<div id="dates"></div></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);let items=[],defaults=[],dates={};
const EXAMS=[["comedk","COMEDK"],["wb","WBJEE"],["advanced","JEE Advanced"]];
const STATES=[["live","Opens"],["soon","Jaldi aa raha"],["hidden","Hidden"]];
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(typeof b.detail==="string"?b.detail:"Something went wrong. Please try again."),{status:r.status});return b}
function show(signedIn){$("login").hidden=signedIn;$("panel").hidden=!signedIn}
function move(i,d){const j=i+d;if(j<0||j>=items.length)return;[items[i],items[j]]=[items[j],items[i]];draw()}
function draw(){$("list").replaceChildren(...items.map((s,i)=>{const name=el("input",{value:s.name,maxlength:"24","aria-label":"Name of "+s.id,"data-testid":"stories-name-"+s.id});name.addEventListener("input",()=>{s.name=name.value});
const sel=el("select",{"aria-label":"State of "+s.id,"data-testid":"stories-state-"+s.id},...STATES.map(([v,t])=>{const o=el("option",{value:v,text:t});if(v===s.state)o.selected=true;return o}));sel.addEventListener("change",()=>{s.state=sel.value;draw()});
const up=el("button",{class:"ghost","aria-label":"Move "+s.id+" up","data-testid":"stories-up-"+s.id,text:"↑"}),down=el("button",{class:"ghost","aria-label":"Move "+s.id+" down","data-testid":"stories-down-"+s.id,text:"↓"});
up.disabled=i===0;down.disabled=i===items.length-1;up.addEventListener("click",()=>move(i,-1));down.addEventListener("click",()=>move(i,1));
return el("div",{class:"story"+(s.state==="hidden"?" hidden-row":""),"data-testid":"stories-row-"+s.id},el("span",{class:"n",text:String(i+1)}),name,sel,el("div",{class:"moves"},up,down))}))}
function drawDates(){$("dates").replaceChildren(...EXAMS.map(([id,name])=>{const d=dates[id]||{};
const day=el("input",{type:"date",value:d.date||"",min:"2026-01-01",max:"2030-12-31","aria-label":name+" exam date","data-testid":"stories-date-"+id});
const src=el("input",{type:"url",value:d.source||"",maxlength:"300",placeholder:"Official source (https://…)","aria-label":name+" date source","data-testid":"stories-source-"+id});
const note=el("p",{class:"muted",role:"status","data-testid":"stories-date-note-"+id,text:d.date?(d.by?"Saved by "+d.by+(d.at?" · "+new Date(d.at).toLocaleString():""):"Shipped with the app"):"Not announced"});
const save=el("button",{class:"primary","data-testid":"stories-date-save-"+id,text:"Save date"}),rm=el("button",{class:"ghost","data-testid":"stories-date-remove-"+id,text:"Remove date"});rm.disabled=!d.date;
const put=async(body,done)=>{save.disabled=rm.disabled=true;note.className="muted";note.textContent="Saving…";try{const b=await call("stories/dates",{method:"PUT",body:JSON.stringify(body)});dates=b.dates;drawDates();const n=document.querySelector('[data-testid="stories-date-note-'+id+'"]');n.className="ok";n.textContent=done}catch(x){note.className="err";note.textContent=x.message;save.disabled=false;rm.disabled=!d.date}};
save.addEventListener("click",()=>{if(!day.value){note.className="err";note.textContent="Pick the date first.";return}put({id,date:day.value,source:src.value.trim()||null},"Saved. Phones show it within a minute.")});
rm.addEventListener("click",()=>put({id,date:null,source:null},"Removed. Students read: Tareekh abhi announce nahi hui."));
return el("div",{class:"date","data-testid":"stories-daterow-"+id},el("label",{text:name}),day,src,el("div",{class:"actions"},save,rm),note)}))}
function render(b){items=b.items.map(s=>({...s}));defaults=b.defaults;$("who").textContent="Signed in as "+b.who;$("updated").textContent=b.updated_at?" · Last saved "+new Date(b.updated_at).toLocaleString()+(b.updated_by?" by "+b.updated_by:""):" · Showing the default";draw();if(b.dates){dates=b.dates;drawDates()}}
async function load(){try{render(await call("stories/data",{method:"GET",headers:{}}));show(true)}catch(x){if(x.status===401)show(false);else{show(true);$("note").className="err";$("note").textContent=x.message}}}
$("save").addEventListener("click",async()=>{const b=$("save"),n=$("note");b.disabled=true;n.className="muted";n.textContent="Saving…";try{render(await call("stories/data",{method:"PUT",body:JSON.stringify({items:items.map(s=>({id:s.id,name:s.name.trim(),state:s.state}))})}));n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){n.className="err";n.textContent=x.message}finally{b.disabled=false}});
$("reset").addEventListener("click",()=>{items=defaults.map(s=>({...s}));draw();$("note").className="muted";$("note").textContent="The default is shown. Press Save to use it."});
$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();
</script></body></html>"""
