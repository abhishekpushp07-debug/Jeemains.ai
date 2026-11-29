"""Notifications page for the owner (Phase 2, 30 Nov 2026): /api/owner/notify (a web page; the same sign-in as the
deletion panel and App Health).

Write a title, a message and the screen a tap opens. First "Send test" to one mobile number: the phones of that account
that turned notifications on. Then send to every phone, or to one exam's students: this needs the word SEND and a test
of the very same message that reached a phone in the last 30 minutes. One send to many at a time, and a minute's pause
after it (a double tap never sends twice). Every send is written down (Mongo push_sends) with its counts; the page shows
the last 20. Delivered by push_send.py (the owner's Firebase and Apple, no Emergent credits). A student's number is
never shown: a test is written down as "number ending 1234"."""
import asyncio
import hashlib
import json
import logging
import re
import secrets
import time
from html import escape
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

import push_devices
import push_send
import student_numbers
from owner_panel import NO_STORE, owner_session

logger = logging.getLogger("push")
SCREENS = json.loads((Path(__file__).resolve().parent.parent / "frontend/src/push/screens.json").read_text())
SCREEN_IDS = {s["id"] for s in SCREENS}
TEST_WINDOW, TESTS_PER_10_MIN = 1800, 30
LOCK_SECONDS, PAUSE_AFTER = 120, 60
CONCURRENCY, BATCH, STALE = 40, 500, 300
_running: set = set()


class Note(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=65)
    body: str = Field(min_length=1, max_length=240)
    screen: str = Field(default="home", max_length=40)


class TestNote(Note):
    mobile: str = Field(min_length=10, max_length=16)


class SendNote(Note):
    audience: str = Field(default="all", min_length=1, max_length=60)  # "all", or an exam's name
    confirm: str = Field(default="", max_length=10)


def note_of(data: Note, send: str) -> dict:
    title, body = re.sub(r"\s+", " ", data.title).strip(), data.body.strip()
    if not title or not body:
        raise HTTPException(400, "Write a title and a message.")
    if data.screen not in SCREEN_IDS:
        raise HTTPException(400, "Pick the screen a tap opens from the list.")
    return {"title": title, "body": body, "screen": data.screen, "send": send}


def digest(note: dict) -> str:
    return hashlib.sha256(f"{note['title']}|{note['body']}|{note['screen']}".encode()).hexdigest()


def new_id() -> str:
    return "N-" + secrets.token_hex(5).upper()


async def deliver(db, d: dict, note: dict):
    if d["platform"] == "ios":
        result, reason, env = await push_send.send_apns(d["token"], note, d.get("env") or "production")
        await push_devices.mark(db, d["key"], result, env, d.get("env"))
    else:
        result, reason = await push_send.send_fcm(d["token"], note)
        await push_devices.mark(db, d["key"], result)
    return result, reason


async def account_of(db, mobile: str):
    digits = re.sub(r"\D", "", mobile)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) != 10:
        raise HTTPException(400, "Type the 10-digit mobile number.")
    key, kid = student_numbers._key()
    if not key:
        raise HTTPException(503, "This server keeps no mobile numbers (CEO_API_TOKEN is not set), so a test cannot find the account.")
    macs = [student_numbers._mac(key, n) for n in ("+91" + digits, "91" + digits, digits)]
    row = await db.app_students.find_one({"phone_mac": {"$in": macs}, "phone_kid": kid, "erased_ts": {"$exists": False}}, {"_id": 0, "uid": 1})
    if not row:
        raise HTTPException(404, "No student with this number has opened the app since 30 Nov 2026. Sign in on that phone once, then try again.")
    return row["uid"], digits[-4:]


async def broadcast(db, sid: str, exam, note: dict):
    counts, reasons, sem = {"ok": 0, "failed": 0, "dead": 0}, {}, asyncio.Semaphore(CONCURRENCY)

    async def one(d):
        async with sem:
            try:
                result, reason = await deliver(db, d, note)
            except Exception:  # noqa: BLE001 - one phone's trouble never stops the others
                result, reason = "failed", "error"
        counts[result] += 1
        if reason:
            reasons[reason] = reasons.get(reason, 0) + 1

    state = "done"
    try:
        batch = []
        async for d in await db.push_devices.aggregate(push_devices.audience_pipeline(exam)):
            batch.append(d)
            if len(batch) >= BATCH:
                await asyncio.gather(*(one(x) for x in batch))
                batch = []
                now = time.time()
                await db.push_sends.update_one({"id": sid}, {"$set": {**counts, "beat": now}})
                await db.rf_meta.update_one({"_id": "push:lock"}, {"$set": {"until": now + LOCK_SECONDS}})
        if batch:
            await asyncio.gather(*(one(x) for x in batch))
    except Exception as trouble:  # noqa: BLE001 - written down as stopped; what was sent stays counted
        state = "stopped"
        logger.warning("a notification send stopped (%s)", type(trouble).__name__)
    finally:
        now = time.time()
        await db.push_sends.update_one({"id": sid}, {"$set": {**counts, "reasons": reasons, "state": state, "beat": now, "done_at": now}})
        await db.rf_meta.update_one({"_id": "push:lock"}, {"$set": {"until": now + PAUSE_AFTER}})


def shown(row: dict, now: float) -> dict:
    row = {k: v for k, v in row.items() if k not in ("_id", "digest")}
    if row.get("state") == "sending" and row.get("beat", 0) < now - STALE:
        row["state"] = "stopped"  # its server copy stopped in the middle (a release, a restart)
    return row


def make_router(db):
    router = APIRouter(prefix="/owner")

    @router.get("/notify", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    @router.get("/notify/data")
    async def data(request: Request):
        s = await owner_session(db, request)
        now = time.time()
        sends = await db.push_sends.find({}, {"_id": 0, "digest": 0}).sort("at", -1).limit(20).to_list(20)
        return JSONResponse({"who": s["who"], "keys": push_send.ready(), "phones": await push_devices.counts(db),
                             "screens": [{"id": x["id"], "label": x["label"]} for x in SCREENS], "sends": [shown(r, now) for r in sends]}, headers=NO_STORE)

    @router.post("/notify/check")
    async def check(request: Request):
        await owner_session(db, request, write=True)
        return JSONResponse(await push_send.check_keys(), headers=NO_STORE)

    @router.post("/notify/test")
    async def test(data: TestNote, request: Request):
        s = await owner_session(db, request, write=True)
        now = time.time()
        if await db.push_sends.count_documents({"kind": "test", "at": {"$gt": now - 600}}) >= TESTS_PER_10_MIN:
            raise HTTPException(429, "That is many tests in 10 minutes. Please wait a few minutes.")
        sid = new_id()
        note = note_of(data, sid)
        uid, last4 = await account_of(db, data.mobile)
        phones = await db.push_devices.find({"uid": uid, "on": True}, {"_id": 0, "key": 1, "token": 1, "platform": 1, "env": 1}).to_list(push_devices.MOST_PHONES)
        results = []
        for d in phones:
            result, reason = await deliver(db, d, note)
            results.append({"platform": d["platform"], "result": result, "reason": reason})
        ok = sum(r["result"] == "ok" for r in results)
        await db.push_sends.insert_one({"id": sid, "kind": "test", "audience": "number ending " + last4, "title": note["title"], "body": note["body"],
                                        "screen": note["screen"], "digest": digest(note), "by": s["who"], "at": now, "state": "done", "phones": len(phones),
                                        "ok": ok, "failed": sum(r["result"] == "failed" for r in results), "dead": sum(r["result"] == "dead" for r in results), "done_at": time.time()})
        return JSONResponse({"id": sid, "phones": len(phones), "ok": ok, "results": results}, headers=NO_STORE)

    @router.post("/notify/send")
    async def send(data: SendNote, request: Request):
        s = await owner_session(db, request, write=True)
        if data.confirm.strip().upper() != "SEND":
            raise HTTPException(400, "Type SEND to confirm.")
        sid = new_id()
        note = note_of(data, sid)
        now = time.time()
        if not await db.push_sends.find_one({"kind": "test", "digest": digest(note), "ok": {"$gte": 1}, "at": {"$gt": now - TEST_WINDOW}}, {"_id": 1}):
            raise HTTPException(409, "First send this same message as a test, and see it reach a phone (within the last 30 minutes).")
        exam = None if data.audience == "all" else data.audience
        if exam and exam not in {e["exam"] for e in (await push_devices.counts(db))["by_exam"]}:
            raise HTTPException(400, "Pick who gets it from the list.")
        try:
            await db.rf_meta.find_one_and_update({"_id": "push:lock", "until": {"$lt": now}}, {"$set": {"until": now + LOCK_SECONDS}}, upsert=True)
        except DuplicateKeyError:
            raise HTTPException(409, "Another send is going on, or one just ended. Please wait a minute.")
        phones = await db.push_devices.count_documents({"on": True}) if not exam else sum(e["phones"] for e in (await push_devices.counts(db))["by_exam"] if e["exam"] == exam)
        await db.push_sends.insert_one({"id": sid, "kind": "exam" if exam else "all", "audience": exam or "All students", "title": note["title"], "body": note["body"],
                                        "screen": note["screen"], "digest": digest(note), "by": s["who"], "at": now, "state": "sending", "phones": phones,
                                        "ok": 0, "failed": 0, "dead": 0, "beat": now})
        task = asyncio.create_task(broadcast(db, sid, exam, note))
        _running.add(task)
        task.add_done_callback(_running.discard)
        return JSONResponse({"id": sid, "phones": phones}, headers=NO_STORE)

    return router


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Notifications — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:880px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}h2{font-size:17px;margin:0 0 6px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:16px 0}
.tile{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:14px 16px}.tile b{display:block;font-size:22px;line-height:1.2;font-variant-numeric:tabular-nums}
.tile span{color:#8a8a9a;font-size:12px;font-weight:700;letter-spacing:.6px;text-transform:uppercase}
.g{color:#4ade80}.a{color:#fbbf24}.r{color:#f87171}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input,select,textarea{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:10px 14px}
textarea{min-height:96px;resize:vertical}.count{float:right;font-weight:500;color:#8a8a9a}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}button:disabled{opacity:.5;cursor:default}
.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:14px}.err{color:#ff8b8b;font-weight:600}.ok{color:#4ade80;font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}
.preview{display:flex;gap:12px;align-items:flex-start;background:#1c1c26;border-radius:18px;padding:14px;margin-top:14px}
.preview i{flex:0 0 36px;height:36px;border-radius:10px;background:#d91222;display:flex;align-items:center;justify-content:center;font:800 15px system-ui;font-style:normal;color:#fff}
.preview b{display:block;font-size:15px}.preview span{display:block;color:#c8c8d4;font-size:14px;white-space:pre-wrap;overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}th{color:#8a8a9a;font-weight:600;text-align:left;padding:6px 8px;border-bottom:1px solid #2a2a38}
td{padding:7px 8px;border-bottom:1px solid #1c1c26;vertical-align:top}td.num,th.num{text-align:right;white-space:nowrap}.wrap{overflow-x:auto}
ul{margin:8px 0;padding-left:20px}li{margin:4px 0}
@media (max-width:480px){main{padding:20px 14px 48px}h1{font-size:24px}.card{padding:14px}th,td{padding:6px 5px}}
</style></head><body><main data-testid="notify-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="notify-title">Notifications</h1>
<p>Sent straight through your own Firebase (Android) and Apple (iPhone) accounts: no Emergent credits per message. Only phones whose student turned notifications on get them.</p>
<section id="login" class="card" data-testid="notify-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="notify-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="notify-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" data-testid="notify-login-error" role="alert"></p>
<button id="login-btn" class="primary" data-testid="notify-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted"><span id="who" data-testid="notify-who"></span></p><div class="row" style="margin:0"><button id="refresh" class="ghost" data-testid="notify-refresh">Refresh</button><button id="logout" class="ghost" data-testid="notify-logout">Sign out</button></div></div>
<p id="panel-error" class="err" role="alert"></p>
<div class="tiles" id="tiles" data-testid="notify-tiles"></div>
<div class="card" data-testid="notify-keys"><div class="bar"><h2>Keys</h2><button id="check" class="ghost" data-testid="notify-check">Check keys with Google and Apple</button></div>
<p class="muted">Android needs the Firebase service account key; iPhone needs the Apple push key (.p8), its Key ID and your Team ID. Checking sends nothing to any phone.</p><div id="check-out" data-testid="notify-check-out" role="status"></div></div>
<div class="card" data-testid="notify-compose"><h2>1 · Write it</h2>
<label for="n-title">Title <span class="count" id="c-title"></span></label><input id="n-title" data-testid="notify-input-title" maxlength="65" placeholder="AITS Day 3 khul gaya">
<label for="n-body">Message <span class="count" id="c-body"></span></label><textarea id="n-body" data-testid="notify-input-body" maxlength="240" placeholder="Aaj ka paper 9 baje tak. Abhi do, rank kal subah."></textarea>
<label for="n-screen">A tap opens</label><select id="n-screen" data-testid="notify-input-screen"></select>
<div class="preview" data-testid="notify-preview"><i>J</i><div><b id="p-title">Title</b><span id="p-body">Message</span></div></div></div>
<div class="card" data-testid="notify-test"><h2>2 · Send a test</h2><p class="muted">To the phones of one account (yours, or a TEST account) that turned notifications on in the app. A real phone build is needed: the preview and Expo Go cannot receive them.</p>
<label for="t-mobile">Mobile number</label><input id="t-mobile" data-testid="notify-input-mobile" inputmode="numeric" maxlength="16" placeholder="10-digit number">
<div class="row"><button id="test-btn" class="primary" data-testid="notify-test-submit">Send test</button></div><div id="test-out" data-testid="notify-test-out" role="status"></div></div>
<div class="card" data-testid="notify-send"><h2>3 · Send to students</h2><p class="muted">Only after a test of this very message reached a phone in the last 30 minutes. One send at a time.</p>
<label for="s-aud">Who gets it</label><select id="s-aud" data-testid="notify-input-audience"></select>
<label for="s-confirm">Type SEND to confirm</label><input id="s-confirm" data-testid="notify-input-confirm" maxlength="10" autocomplete="off">
<div class="row"><button id="send-btn" class="primary" data-testid="notify-send-submit">Send now</button></div><div id="send-out" data-testid="notify-send-out" role="status"></div></div>
<div class="card" data-testid="notify-history"><h2>Last sends</h2><div class="wrap"><table><thead><tr><th>When</th><th>To</th><th>Message</th><th class="num">Phones</th><th class="num">Sent</th><th class="num">Failed</th><th class="num">Gone</th></tr></thead><tbody id="history"></tbody></table></div></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok){const d=b.detail;throw Object.assign(new Error(typeof d==="string"?d:Array.isArray(d)?"Check the title (up to 65 letters), the message (up to 240) and the number.":"Something went wrong. Please try again."),{status:r.status})}return b}
function show(signedIn){$("login").hidden=signedIn;$("panel").hidden=!signedIn}
const fmt=n=>n==null?"—":Number(n).toLocaleString();const phones=n=>fmt(n)+(n===1?" phone":" phones");
const WHY={firebase_key_missing:"Firebase key not added yet",firebase_key_refused:"Google refused the Firebase key (or the Cloud Messaging API is off)",apple_key_missing:"Apple key not added yet",apple_key_refused:"Apple refused the push key (check Key ID and Team ID)",apple_key_unreadable:"The Apple .p8 key could not be read",busy:"Google / Apple were busy: try again",no_answer:"Google / Apple did not answer: try again",bad_message:"Google refused the message",unregistered:"the app was removed or reinstalled on that phone",bad_address:"the phone's address was not valid",other_firebase_project:"the phone belongs to another Firebase project",error:"something went wrong"};
const RESULT={ok:["ok","Sent (accepted by Google / Apple)"],dead:["a","Address gone, that phone is switched off"],failed:["err","Not sent"]};
let screens=[],sending=false,timer=null;
function count(){$("c-title").textContent=$("n-title").value.length+"/65";$("c-body").textContent=$("n-body").value.length+"/240";$("p-title").textContent=$("n-title").value||"Title";$("p-body").textContent=$("n-body").value||"Message"}
function note(){return{title:$("n-title").value,body:$("n-body").value,screen:$("n-screen").value}}
function tile(label,value,cls,id){return el("div",{class:"tile","data-testid":"notify-tile-"+id},el("b",{class:cls,text:value}),el("span",{text:label}))}
function render(b){$("who").textContent="Signed in as "+b.who;
$("tiles").replaceChildren(tile("Android key",b.keys.android?"Added":"Not added",b.keys.android?"g":"a","android"),tile("iPhone key",b.keys.ios?"Added":"Not added",b.keys.ios?"g":"a","ios"),
tile("Phones on",fmt(b.phones.total),"","total"),tile("Android phones",fmt(b.phones.android),"","android-phones"),tile("iPhones",fmt(b.phones.ios),"","ios-phones"));
if(!screens.length){screens=b.screens;$("n-screen").replaceChildren(...screens.map(s=>el("option",{value:s.id,text:s.label})))}
const keep=$("s-aud").value;$("s-aud").replaceChildren(el("option",{value:"all",text:"All students ("+phones(b.phones.total)+")"}),...b.phones.by_exam.map(e=>el("option",{value:e.exam,text:e.exam+" ("+phones(e.phones)+")"})));if(keep&&[...$("s-aud").options].some(o=>o.value===keep))$("s-aud").value=keep;
const lab=Object.fromEntries(screens.map(s=>[s.id,s.label]));sending=b.sends.some(s=>s.state==="sending");
$("history").replaceChildren(...b.sends.map(s=>el("tr",{"data-testid":"notify-row-"+s.id},el("td",{text:new Date(s.at*1000).toLocaleString()}),el("td",{text:(s.kind==="test"?"Test · ":"")+s.audience+(s.state==="sending"?" · sending…":s.state==="stopped"?" · stopped":"")}),
el("td",{},el("b",{text:s.title}),el("div",{class:"muted",text:s.body}),el("div",{class:"muted",text:"Opens: "+(lab[s.screen]||s.screen)})),el("td",{class:"num",text:fmt(s.phones)}),el("td",{class:"num g",text:fmt(s.ok)}),el("td",{class:"num "+(s.failed?"r":""),text:fmt(s.failed)}),el("td",{class:"num",text:fmt(s.dead)}))));
if(!b.sends.length)$("history").append(el("tr",{},el("td",{colspan:"7",class:"muted",text:"Nothing sent yet."})));
clearTimeout(timer);if(sending)timer=setTimeout(load,3000)}
async function load(){$("panel-error").textContent="";try{render(await call("notify/data",{method:"GET",headers:{}}));show(true)}catch(x){if(x.status===401)show(false);else{show(true);$("panel-error").textContent=x.message}}}
async function busy(btn,out,fn){btn.disabled=true;out.className="muted";out.textContent="Working…";try{await fn()}catch(x){out.className="err";out.textContent=x.message}finally{btn.disabled=false}}
$("check").addEventListener("click",()=>busy($("check"),$("check-out"),async()=>{const r=await call("notify/check",{method:"POST",body:"{}"});const line=(name,x)=>name+": "+(x.state==="ready"?"working"+(x.project?" (Firebase project "+x.project+")":"")+(x.bundle?" (app "+x.bundle+")":""):x.state==="not_set"?"key not added yet":"not working: "+(WHY[x.reason]||x.reason));
$("check-out").className="";$("check-out").replaceChildren(el("div",{class:r.android.state==="ready"?"ok":r.android.state==="not_set"?"muted":"err",text:line("Android",r.android)}),el("div",{class:r.ios.state==="ready"?"ok":r.ios.state==="not_set"?"muted":"err",text:line("iPhone",r.ios)}))}));
$("test-btn").addEventListener("click",()=>busy($("test-btn"),$("test-out"),async()=>{const r=await call("notify/test",{method:"POST",body:JSON.stringify({...note(),mobile:$("t-mobile").value})});const out=$("test-out");out.className="";
if(!r.phones){out.className="a";out.textContent="This account has no phone with notifications on. On that phone: Account → Notifications → On.";}
else out.replaceChildren(el("div",{class:r.ok?"ok":"err",text:r.ok?"Sent to "+r.ok+" of "+phones(r.phones)+". Look at the phone: tapping it should open the screen you picked.":"Not sent to any phone."}),el("ul",{},...r.results.map(x=>el("li",{class:RESULT[x.result][0],text:(x.platform==="ios"?"iPhone":"Android")+": "+RESULT[x.result][1]+(x.reason?" ("+(WHY[x.reason]||x.reason)+")":"")}))));load()}));
$("send-btn").addEventListener("click",()=>busy($("send-btn"),$("send-out"),async()=>{const r=await call("notify/send",{method:"POST",body:JSON.stringify({...note(),audience:$("s-aud").value,confirm:$("s-confirm").value})});$("s-confirm").value="";$("send-out").className="ok";$("send-out").textContent="Sending to "+phones(r.phones)+". The counts below fill in as it goes.";load()}));
["n-title","n-body"].forEach(id=>$(id).addEventListener("input",count));count();
$("refresh").addEventListener("click",load);$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();
</script></body></html>"""
