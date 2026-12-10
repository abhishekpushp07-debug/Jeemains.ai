"""The owner's "Partner app" page: /api/owner/partner (a web page; the same sign-in as App Health and the deletion panel).

For the new app with only Rank and Rapid Fire (plan.md): the live data feed (on/off, the partner's message address,
the partner key and the message signing secret, each shown once when made), every dataset's version next to the
version the partner's server has applied (a warning once it is more than 1 hour behind), the messages sent, the
failures, "Send now", the data package (build, then a 7-day download link) and the build guide's download links.
A key or secret is kept here only as needed: the partner key as a hash, the signing secret as the value it signs with
(it never leaves this server after it was shown once)."""
import asyncio
import secrets
import time
import uuid
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import escape

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

import partner_feed as pf
import partner_package
import partner_share
from owner_downloads import (ARTIFACTS, PARTNER_BOOK_MD_TYPE, PARTNER_BOOK_PDF_TYPE, PARTNER_BOOK_ZIP_TYPE, PARTNER_CODE_TYPE,
                             PARTNER_MISSION_TYPE, PARTNER_PACKAGE_TYPE)
from owner_panel import NO_STORE, owner_session

BEHIND = 3600  # seconds: the partner is "behind" once a version they have not applied is older than this
KEY_OVERLAP = 24 * 3600  # an old partner key keeps working this long after a new one is made, so their server can switch
LINKS = {"package": PARTNER_PACKAGE_TYPE, "mission_pdf": PARTNER_MISSION_TYPE, "book_pdf": PARTNER_BOOK_PDF_TYPE, "book_md": PARTNER_BOOK_MD_TYPE,
         "book_zip": PARTNER_BOOK_ZIP_TYPE, "code_zip": PARTNER_CODE_TYPE}


class FeedSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    on: bool | None = None
    webhook_url: str | None = Field(default=None, max_length=500)


class ShareSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    inbound_on: bool | None = None
    outbound_on: bool | None = None
    outbound_url: str | None = Field(default=None, max_length=500)
    outbound_key: str | None = Field(default=None, max_length=300)


class LinkAsk(BaseModel):
    model_config = ConfigDict(extra="forbid")
    what: str = Field(max_length=20)


def _iso(v):
    return v.replace(tzinfo=timezone.utc).isoformat() if isinstance(v, datetime) else None


def _ago(v):
    return round(time.time() - v.replace(tzinfo=timezone.utc).timestamp()) if isinstance(v, datetime) else None


async def status(db) -> dict:
    s = await pf.settings(db)
    heads = {d["_id"]: d for d in await db.partner_feed_versions.find({}).to_list(None)}
    applied = {d["_id"]: d for d in await db.partner_feed_applied.find({}).to_list(None)}
    last_msg = {}
    for d in await db.partner_feed_deliveries.find({}, {"_id": 0}).sort("created_at", -1).limit(200).to_list(200):
        last_msg.setdefault(d["dataset"], d)
    rows = []
    for name, about in pf.DATASETS.items():
        h, a, m = heads.get(name, {}), applied.get(name, {}), last_msg.get(name)
        version, have = int(h.get("version") or 0), int(a.get("version") or 0)
        waiting = version > have
        # Judged by the oldest version they have not applied, so a stream of new versions never hides the warning.
        oldest = await db.partner_feed_log.find_one({"dataset": name, "version": {"$gt": have}}, {"_id": 0, "at": 1}, sort=[("version", 1)]) if waiting else None
        behind = waiting and (_ago((oldest or {}).get("at") or h.get("changed_at")) or 0) > BEHIND
        rows.append({"dataset": name, "about": about, "version": version, "changed_at": _iso(h.get("changed_at")), "items": h.get("items", 0),
                     "applied": have, "applied_at": _iso(a.get("at")), "state": "behind" if behind else "waiting" if waiting else "up_to_date",
                     "message": {"version": m["version"], "state": m["state"], "attempts": m["attempts"], "last": m.get("last")} if m else None})
    msgs = await db.partner_feed_deliveries.find({}, {"_id": 0, "id": 0}).sort("created_at", -1).limit(20).to_list(20)
    errs = await db.partner_feed_errors.find({}, {"_id": 0}).sort("at", -1).limit(20).to_list(20)
    pkg = await db.partner_package.find_one({"_id": "package"}, {"_id": 0}) or {"state": "never"}
    book = {k: ARTIFACTS[t][0].exists() for k, t in LINKS.items() if k != "package"}
    sh = await partner_share.settings(db)
    days = await db.partner_share_days.find({}, {"_id": 0}).sort("day", -1).limit(14).to_list(14)
    share = {"inbound_on": bool(sh.get("inbound_on")), "outbound_on": bool(sh.get("outbound_on")), "outbound_url": sh.get("outbound_url", ""),
             "outbound_key_set": bool(sh.get("outbound_key")), "inbound_key_set": bool(sh.get("inbound_key_sha256")),
             "inbound_key_made_at": _iso(sh.get("inbound_key_made_at")), "days": days}
    return {
        "feed": {"on": bool(s.get("on")), "webhook_url": s.get("webhook_url", ""), "webhook_ok": pf.webhook_ok(s.get("webhook_url", "")),
                 "key_set": bool(s.get("key_sha256")), "key_made_at": _iso(s.get("key_made_at")), "secret_set": bool(s.get("secret")),
                 "secret_made_at": _iso(s.get("secret_made_at")), "last_seen": _iso(s.get("last_seen")),
                 "old_key_until": datetime.fromtimestamp(s["prev_until"], timezone.utc).isoformat() if s.get("prev_until", 0) > time.time() else None},
        "datasets": rows, "behind": any(r["state"] == "behind" for r in rows),
        "messages": [{**m, "created_at": _iso(m["created_at"]), "changed_at": _iso(m.get("changed_at")), "next_at": _iso(m.get("next_at")),
                      "ended_at": _iso(m.get("ended_at"))} for m in msgs],
        "errors": [{**e, "at": _iso(e["at"])} for e in errs],
        "package": {k: (_iso(v) if isinstance(v, datetime) else v) for k, v in pkg.items()},
        "book": book, "share": share,
    }


async def mint(db, artifact_type: str) -> dict:
    """A 7-day download link (owner_downloads.py checks it): shown once, kept here only as a hash."""
    path, name, hours = ARTIFACTS[artifact_type]
    try:
        payload = await asyncio.to_thread(path.read_bytes)
    except OSError:
        raise HTTPException(409, "This file is not made yet.")
    raw = secrets.token_bytes(32)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=hours)
    await db.owner_download_grants.insert_one({"id": str(uuid.uuid4()), "token_sha256": sha256(raw).hexdigest(), "artifact_type": artifact_type,
                                               "artifact_sha256": sha256(payload).hexdigest(), "created_at": now, "expires_at": expires,
                                               "revoked_at": None, "issued_for": "owner-panel"})
    return {"path": f"/api/owner-downloads/{raw.hex()}", "name": name, "expires_at": expires.isoformat(), "bytes": len(payload)}


def make_router(db):
    router = APIRouter(prefix="/owner/partner")
    building = {"task": None}

    @router.get("", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    @router.get("/data")
    async def data(request: Request):
        s = await owner_session(db, request)
        return JSONResponse({"who": s["who"], **await status(db)}, headers=NO_STORE)

    @router.post("/settings")
    async def save(data: FeedSettings, request: Request):
        s = await owner_session(db, request, write=True)
        change = {"updated_at": datetime.now(timezone.utc), "by": s["who"]}
        if data.webhook_url is not None:
            url = data.webhook_url.strip()
            if url and not pf.webhook_ok(url):
                raise HTTPException(422, "The message address must start with https://")
            change["webhook_url"] = url
        if data.on is not None:
            change["on"] = data.on
        await db.partner_settings.update_one({"_id": "feed"}, {"$set": change}, upsert=True)
        return JSONResponse({"ok": True}, headers=NO_STORE)

    @router.post("/key")
    async def key(request: Request):
        s = await owner_session(db, request, write=True)
        old = await pf.settings(db)
        value = pf.new_key()
        change = {"key_sha256": sha256(value.encode()).hexdigest(), "key_made_at": datetime.now(timezone.utc), "by": s["who"]}
        if old.get("key_sha256"):
            change.update({"prev_key_sha256": old["key_sha256"], "prev_until": time.time() + KEY_OVERLAP})
        await db.partner_settings.update_one({"_id": "feed"}, {"$set": change}, upsert=True)
        return JSONResponse({"key": value, "note": "Shown only now. The old key (if any) keeps working for 24 hours."}, headers=NO_STORE)

    @router.post("/secret")
    async def secret(request: Request):
        s = await owner_session(db, request, write=True)
        value = "whsec_" + secrets.token_urlsafe(32)
        await db.partner_settings.update_one({"_id": "feed"}, {"$set": {"secret": value, "secret_made_at": datetime.now(timezone.utc), "by": s["who"]}},
                                             upsert=True)
        return JSONResponse({"secret": value, "note": "Shown only now. Messages are signed with it from now on."}, headers=NO_STORE)

    @router.post("/send-now")
    async def send_now(request: Request):
        await owner_session(db, request, write=True)
        changed = await pf.scan_all(db)
        fresh = {c["dataset"] for c in changed}
        for d in await db.partner_feed_versions.find({"version": {"$gte": 1}}, {"_id": 1}).to_list(None):
            if d["_id"] not in fresh:
                await pf.requeue(db, d["_id"])
        sent = await pf.deliver(db)
        return JSONResponse({"changed": changed, "sent": sent}, headers=NO_STORE)

    @router.post("/package")
    async def package(request: Request):
        s = await owner_session(db, request, write=True)
        if building["task"] and not building["task"].done():
            return JSONResponse({"state": "building"}, headers=NO_STORE)
        building["task"] = asyncio.create_task(partner_package.build(db, s["who"]))
        return JSONResponse({"state": "building"}, headers=NO_STORE)

    @router.post("/share")
    async def share(data: ShareSettings, request: Request):
        s = await owner_session(db, request, write=True)
        change = {"updated_at": datetime.now(timezone.utc), "by": s["who"]}
        if data.outbound_url is not None:
            url = data.outbound_url.strip()
            if url and not pf.webhook_ok(url):
                raise HTTPException(422, "Their check address must start with https://")
            change["outbound_url"] = url
        if data.outbound_key is not None:
            key = data.outbound_key.strip()
            if key and not 20 <= len(key) <= 300:
                raise HTTPException(422, "Their key looks too short.")
            change["outbound_key"] = key
        for k in ("inbound_on", "outbound_on"):
            if getattr(data, k) is not None:
                change[k] = getattr(data, k)
        await db.partner_settings.update_one({"_id": "share"}, {"$set": change}, upsert=True)
        return JSONResponse({"ok": True}, headers=NO_STORE)

    @router.post("/share/key")
    async def share_key(request: Request):
        s = await owner_session(db, request, write=True)
        old = await partner_share.settings(db)
        value = partner_share.new_key()
        change = {"inbound_key_sha256": sha256(value.encode()).hexdigest(), "inbound_key_made_at": datetime.now(timezone.utc), "by": s["who"]}
        if old.get("inbound_key_sha256"):
            change.update({"prev_inbound_key_sha256": old["inbound_key_sha256"], "prev_until": time.time() + KEY_OVERLAP})
        await db.partner_settings.update_one({"_id": "share"}, {"$set": change}, upsert=True)
        return JSONResponse({"key": value, "note": "Shown only now. Their server sends it to check a JEELIVE student. The old key (if any) works 24 more hours."},
                            headers=NO_STORE)

    @router.post("/link")
    async def link(data: LinkAsk, request: Request):
        await owner_session(db, request, write=True)
        if data.what not in LINKS:
            raise HTTPException(404, "No such download.")
        return JSONResponse(await mint(db, LINKS[data.what]), headers=NO_STORE)

    return router


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Partner app — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:1040px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}h2{font-size:17px;margin:0 0 10px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}
table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}th{color:#8a8a9a;font-weight:600;text-align:left;padding:6px 8px;border-bottom:1px solid #2a2a38}
td{padding:7px 8px;border-bottom:1px solid #1c1c26;vertical-align:top}td.num,th.num{text-align:right;white-space:nowrap}.wrap{overflow-x:auto}.mono{font-family:ui-monospace,monospace;font-size:13px;overflow-wrap:anywhere}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:0 14px}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
button:disabled{opacity:.5;cursor:default}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.err{color:#ff8b8b;font-weight:600}.g{color:#4ade80}.a{color:#fbbf24}.r{color:#f87171}
.shown{border:1px dashed #fbbf24;border-radius:12px;padding:12px;margin:10px 0;background:#17140a}.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}
.warn{border:1px solid #7f1d1d;background:#1f0a0a;border-radius:12px;padding:12px;color:#fecaca;font-weight:600}
@media (max-width:480px){main{padding:20px 14px 48px}h1{font-size:24px}.card{padding:14px}table{font-size:13px}th,td{padding:6px 5px}}
</style></head><body><main data-testid="partner-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="partner-title">Partner app</h1>
<p>The new app with only Rank and Rapid Fire: its live data feed, its data package and its build guide. No student's data ever goes to it.</p>
<section id="login" class="card" data-testid="partner-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="partner-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="partner-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" role="alert"></p>
<button id="login-btn" class="primary" data-testid="partner-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted" id="who" data-testid="partner-who"></p><div class="row"><button id="refresh" class="ghost" data-testid="partner-refresh">Refresh</button><button id="logout" class="ghost">Sign out</button></div></div>
<p id="panel-error" class="err" role="alert"></p>
<div id="behind" class="warn" data-testid="partner-behind" hidden>The partner app is more than 1 hour behind on at least one dataset. Check its failures below, or press "Send now".</div>
<div class="card" data-testid="partner-feed"><h2>Live data feed</h2>
<p id="feed-state" data-testid="partner-feed-state"></p>
<div class="row"><button id="feed-toggle" class="primary" data-testid="partner-feed-toggle"></button><button id="send-now" class="ghost" data-testid="partner-send-now">Send now</button></div>
<label for="hook">Their message address (https)</label><input id="hook" data-testid="partner-webhook" placeholder="https://their-server.example/jeelive/feed">
<div class="row" style="margin-top:10px"><button id="save-hook" class="ghost" data-testid="partner-save-webhook">Save address</button>
<button id="new-key" class="ghost" data-testid="partner-new-key">Make a new partner key</button><button id="new-secret" class="ghost" data-testid="partner-new-secret">Make a new signing secret</button></div>
<div id="shown" class="shown" data-testid="partner-shown" hidden></div>
<p class="muted" id="feed-keys" data-testid="partner-keys"></p><p id="feed-note" role="status"></p></div>
<div class="card"><h2>Datasets</h2><p class="muted">JEELIVE's version and the version their server has applied. Every change in JEELIVE raises the version within about 5 minutes.</p>
<div class="wrap"><table data-testid="partner-datasets"><thead><tr><th>Dataset</th><th class="num">Items</th><th class="num">JEELIVE</th><th class="num">They have</th><th>State</th><th>Message</th></tr></thead><tbody id="datasets"></tbody></table></div></div>
<div class="card"><h2>Data package</h2><p class="muted">Every Rapid Fire and Rank dataset, picture and sound as files, with a checklist (SHA256SUMS). Built from the live data now; each build needs a new link.</p>
<p id="pkg" data-testid="partner-package-state"></p><div class="row"><button id="build" class="primary" data-testid="partner-build">Build the package now</button><button id="pkg-link" class="ghost" data-testid="partner-package-link">Make a 7-day download link</button></div>
<div id="pkg-shown" class="shown" data-testid="partner-package-shown" hidden></div></div>
<div class="card"><h2>Build guide</h2><p class="muted">The book with pictures (PDF), the same text as one file for their project, and a ZIP with every picture and example data.</p>
<div class="row" id="book" data-testid="partner-book"></div><div id="book-shown" class="shown" data-testid="partner-book-shown" hidden></div></div>
<div class="card" data-testid="partner-share"><h2>Shared students</h2>
<p class="muted">One phone + PIN in both apps. A student is copied only at their first sign-in to the other app; after that each app keeps its own account. Keep both off until the shared tests pass.</p>
<p id="share-state" data-testid="partner-share-state"></p>
<div class="row"><button id="share-in" class="ghost" data-testid="partner-share-in"></button><button id="share-out" class="ghost" data-testid="partner-share-out"></button><button id="share-key" class="ghost" data-testid="partner-share-key">Make a new sharing key (for their server)</button></div>
<label for="out-url">Their check address (https)</label><input id="out-url" data-testid="partner-share-url" placeholder="https://their-server.example/partner/v1/students/verify">
<label for="out-key">Their key for JEELIVE (paste once; never shown again)</label><input id="out-key" data-testid="partner-share-their-key" type="password" autocomplete="off">
<div class="row" style="margin-top:10px"><button id="save-share" class="ghost" data-testid="partner-share-save">Save</button></div>
<div id="share-shown" class="shown" data-testid="partner-share-shown" hidden></div><p id="share-note" role="status"></p>
<div class="wrap"><table data-testid="partner-share-days"><thead><tr><th>Day (IST)</th><th>Direction</th><th class="num">Yes</th><th class="num">No / wrong</th><th class="num">Paused</th><th class="num">Errors</th></tr></thead><tbody id="share-days"></tbody></table></div></div>
<div class="card"><h2>Messages sent</h2><div class="wrap"><table data-testid="partner-messages"><thead><tr><th>When</th><th>Dataset</th><th class="num">Version</th><th>State</th><th class="num">Tries</th><th>Last answer</th></tr></thead><tbody id="messages"></tbody></table></div></div>
<div class="card"><h2>Failures</h2><div class="wrap"><table data-testid="partner-errors"><thead><tr><th>When</th><th>Where</th><th>Dataset</th><th>What</th></tr></thead><tbody id="errors"></tbody></table></div></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(typeof b.detail==="string"?b.detail:"Something went wrong. Please try again."),{status:r.status});return b}
const when=v=>v?new Date(v).toLocaleString():"—";const MSG={pending:"Waiting for their answer",confirmed:"They confirmed",superseded:"Replaced by a newer one",gave_up:"Stopped after 24 hours"};
const STATE={up_to_date:["g","Up to date"],waiting:["a","Waiting for them"],behind:["r","More than 1 hour behind"]};
function show(on){$("login").hidden=on;$("panel").hidden=!on}
let last=null;
function render(b){last=b;$("who").textContent="Signed in as "+b.who;const f=b.feed;$("behind").hidden=!b.behind;
$("feed-state").replaceChildren(el("b",{class:f.on?"g":"a",text:f.on?"On":"Off"}),f.on?" — their server can read the feed and gets a signed message after every change.":" — nothing is read or sent. Switch it on when their server is ready.");
$("feed-toggle").textContent=f.on?"Switch the feed off":"Switch the feed on";if(document.activeElement!==$("hook"))$("hook").value=f.webhook_url||"";
$("feed-keys").textContent="Partner key: "+(f.key_set?"made "+when(f.key_made_at):"not made yet")+(f.old_key_until?" (old key works until "+when(f.old_key_until)+")":"")+" · Signing secret: "+(f.secret_set?"made "+when(f.secret_made_at):"not made yet")+" · Their server last read the feed: "+when(f.last_seen);
$("datasets").replaceChildren(...b.datasets.map(d=>{const s=STATE[d.state];return el("tr",{"data-testid":"partner-dataset-"+d.dataset},el("td",{},el("b",{text:d.dataset}),el("div",{class:"muted",text:d.about})),el("td",{class:"num",text:Number(d.items).toLocaleString()}),el("td",{class:"num",text:"v"+d.version}),el("td",{class:"num",text:d.applied?"v"+d.applied:"—"}),el("td",{class:s[0],text:s[1]}),el("td",{class:"muted",text:d.message?("v"+d.message.version+": "+MSG[d.message.state]+(d.message.last?" ("+d.message.last+")":"")):"—"}))}));
const p=b.package;$("pkg").textContent=p.state==="never"?"Not built yet.":p.state==="building"?"Building… (a minute or two)":p.state==="failed"?"The last build failed: "+(p.error||""):"Built "+when(p.built_at)+" · "+(p.bytes/1e6).toFixed(1)+" MB · "+p.files+" files · checksum "+String(p.sha256).slice(0,12)+"…";
$("pkg-link").disabled=p.state!=="ready";$("build").disabled=p.state==="building";
$("book").replaceChildren(...[["mission_pdf","Mission (PDF) link"],["book_pdf","Book (PDF) link"],["book_md","Book text (.md) link"],["book_zip","Pictures + example data (ZIP) link"],["code_zip","Code pack (ZIP) link"]].map(([k,t])=>{const x=el("button",{class:"ghost","data-testid":"partner-link-"+k,text:b.book[k]?t:t+" (not made yet)"});x.disabled=!b.book[k];x.addEventListener("click",()=>link(k,"book-shown"));return x}));
const sh=b.share;$("share-state").replaceChildren(el("span",{text:"Their app asks JEELIVE: "}),el("b",{class:sh.inbound_on?"g":"a",text:sh.inbound_on?"On":"Off"}),el("span",{text:" · JEELIVE asks their app: "}),el("b",{class:sh.outbound_on?"g":"a",text:sh.outbound_on?"On":"Off"}),el("div",{class:"muted",text:"Our sharing key: "+(sh.inbound_key_set?"made "+when(sh.inbound_key_made_at):"not made yet")+" · Their key: "+(sh.outbound_key_set?"saved":"not saved")}));
$("share-in").textContent=sh.inbound_on?"Stop: their app asking JEELIVE":"Start: their app asking JEELIVE";$("share-out").textContent=sh.outbound_on?"Stop: JEELIVE asking their app":"Start: JEELIVE asking their app";
if(document.activeElement!==$("out-url"))$("out-url").value=sh.outbound_url||"";
$("share-days").replaceChildren(...sh.days.map(d=>el("tr",{},el("td",{text:d.day}),el("td",{text:d.direction==="in"?"Their app asked":"JEELIVE asked"}),el("td",{class:"num",text:String((d.valid||0)+(d.joined||0))}),el("td",{class:"num",text:String((d.wrong||0)+(d.no||0))}),el("td",{class:"num",text:String(d.paused||0)}),el("td",{class:"num",text:String(d.error||0)}))));
if(!sh.days.length)$("share-days").append(el("tr",{},el("td",{colspan:"6",class:"muted",text:"No sharing yet."})));
$("messages").replaceChildren(...b.messages.map(m=>el("tr",{},el("td",{text:when(m.created_at)}),el("td",{text:m.dataset}),el("td",{class:"num",text:"v"+m.version}),el("td",{text:MSG[m.state]||m.state}),el("td",{class:"num",text:String(m.attempts)}),el("td",{class:"muted",text:m.last==null?"—":String(m.last)}))));
if(!b.messages.length)$("messages").append(el("tr",{},el("td",{colspan:"6",class:"muted",text:"No message yet."})));
$("errors").replaceChildren(...b.errors.map(e=>el("tr",{},el("td",{text:when(e.at)}),el("td",{text:{jeelive:"JEELIVE",message:"Message to them",partner:"Their server"}[e.side]||e.side}),el("td",{text:(e.dataset||"")+(e.version?" v"+e.version:"")}),el("td",{text:e.message||""}))));
if(!b.errors.length)$("errors").append(el("tr",{},el("td",{colspan:"4",class:"muted",text:"No failures."})))}
async function load(){$("panel-error").textContent="";try{render(await call("partner/data",{method:"GET",headers:{}}));show(true)}catch(x){if(x.status===401)show(false);else{show(true);$("panel-error").textContent=x.message}}}
function reveal(box,label,value,note){const b=$(box);b.hidden=false;b.replaceChildren(el("div",{class:"a",text:label}),el("div",{class:"mono","data-testid":box+"-value",text:value}),el("div",{class:"muted",text:note||""}))}
async function act(btn,fn){btn.disabled=true;$("feed-note").textContent="";try{await fn()}catch(x){$("feed-note").className="err";$("feed-note").textContent=x.message}finally{btn.disabled=false;load()}}
async function link(what,box){try{const r=await call("partner/link",{method:"POST",body:JSON.stringify({what})});reveal(box,"Download link for "+r.name+" (works until "+when(r.expires_at)+"; shown only now):",location.origin+r.path,"Send it to their team. Anyone with the link can download the file until then.")}catch(x){reveal(box,"Could not make the link:",x.message)}}
$("feed-toggle").addEventListener("click",e=>act(e.target,()=>call("partner/settings",{method:"POST",body:JSON.stringify({on:!(last&&last.feed.on)})})));
$("save-hook").addEventListener("click",e=>act(e.target,async()=>{await call("partner/settings",{method:"POST",body:JSON.stringify({webhook_url:$("hook").value})});$("feed-note").className="g";$("feed-note").textContent="Address saved."}));
$("new-key").addEventListener("click",e=>{if(!confirm("Make a new partner key? Their server must switch to it within 24 hours."))return;act(e.target,async()=>{const r=await call("partner/key",{method:"POST",body:"{}"});reveal("shown","New partner key (shown only now):",r.key,r.note)})});
$("new-secret").addEventListener("click",e=>{if(!confirm("Make a new signing secret? Messages are signed with it at once."))return;act(e.target,async()=>{const r=await call("partner/secret",{method:"POST",body:"{}"});reveal("shown","New signing secret (shown only now):",r.secret,r.note)})});
$("send-now").addEventListener("click",e=>act(e.target,async()=>{const r=await call("partner/send-now",{method:"POST",body:"{}"});$("feed-note").className="g";$("feed-note").textContent="Checked every dataset ("+r.changed.length+" changed) and sent "+r.sent+" message(s)."}));
$("share-in").addEventListener("click",e=>act(e.target,()=>call("partner/share",{method:"POST",body:JSON.stringify({inbound_on:!(last&&last.share.inbound_on)})})));
$("share-out").addEventListener("click",e=>act(e.target,()=>call("partner/share",{method:"POST",body:JSON.stringify({outbound_on:!(last&&last.share.outbound_on)})})));
$("share-key").addEventListener("click",e=>{if(!confirm("Make a new sharing key? Their server must switch to it within 24 hours."))return;act(e.target,async()=>{const r=await call("partner/share/key",{method:"POST",body:"{}"});reveal("share-shown","New sharing key (shown only now):",r.key,r.note)})});
$("save-share").addEventListener("click",e=>act(e.target,async()=>{const body={outbound_url:$("out-url").value};if($("out-key").value)body.outbound_key=$("out-key").value;await call("partner/share",{method:"POST",body:JSON.stringify(body)});$("out-key").value="";$("share-note").className="g";$("share-note").textContent="Saved."}));
$("build").addEventListener("click",e=>act(e.target,()=>call("partner/package",{method:"POST",body:"{}"})));
$("pkg-link").addEventListener("click",()=>link("package","pkg-shown"));
$("refresh").addEventListener("click",load);$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();setInterval(()=>{if(!$("panel").hidden&&!document.hidden)load()},30000);
</script></body></html>"""
