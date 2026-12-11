"""Witcircle part 8: the owner's control room, one page (GET /api/owner/witcircle): the switches (safe mode, NEET, the
first-open question, the existing students' question), NEET's 84 chapters to approve one by one, and NEET Rank's tables
to check and turn on. It signs in with the owner panel's own 8-hour sign-in (/api/owner/deletions) and writes only
through the routes that already check the owner and the panel's mark (witcircle.py, wc_neet.py, wc_rank.py)."""
import secrets
from html import escape

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

NO_STORE = {"Cache-Control": "no-store"}

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Witcircle control room</title>
<style>
body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0E0F14;color:#F4F5F8}
main{max-width:760px;margin:0 auto;padding:20px 16px 64px}h1{font-size:24px;margin:8px 0 4px}h2{font-size:18px;margin:0 0 8px}
.card{background:#191B23;border:1px solid #2C2F3B;border-radius:16px;padding:16px;margin:16px 0}.muted{color:#B9BDC9;font-size:13px}
.row{display:flex;align-items:center;gap:12px;padding:10px 0;border-top:1px solid #2C2F3B}.row:first-of-type{border-top:0}.grow{flex:1;min-width:0}
button{font:inherit;border-radius:999px;border:1px solid #3A3E4C;background:#232633;color:#fff;padding:8px 14px;min-height:40px;cursor:pointer}
button.on{background:#1E7A46;border-color:#2FBF71}button.danger.on{background:#8A1220;border-color:#FF6B7A}button:disabled{opacity:.5;cursor:default}
.tag{font-size:12px;padding:2px 8px;border-radius:999px;background:#232633;color:#B9BDC9}.err{color:#FFB4B4}a{color:#7FDBFF}
table{border-collapse:collapse;width:100%;font-size:13px}td{padding:4px 6px;border-top:1px solid #2C2F3B}
</style></head><body><main>
<h1>Witcircle control room</h1><p class="muted">Everything here starts off. A switch reaches phones within about 30 seconds. Every change is logged; nothing is deleted.</p>
<p id="err" class="err" role="alert" data-testid="wc-control-error"></p>
<section id="signin" class="card" hidden data-testid="wc-control-signin"><h2>Sign in first</h2><p class="muted">Sign in on the <a href="/api/owner/deletions">owner panel</a>, then open this page again.</p></section>
<div id="panel" hidden>
<section class="card" data-testid="wc-control-switches"><h2>Switches</h2><div id="switches"></div></section>
<section class="card" data-testid="wc-control-chapters"><h2>NEET chapters</h2><p class="muted" id="chapters-sum"></p><div id="chapters"></div></section>
<section class="card" data-testid="wc-control-rank"><h2>NEET Rank tables</h2><p class="muted">Two different people check every number against its source; then the table can be turned on.</p><div id="rank"></div></section>
</div></main>
<script nonce="__NONCE__">
const $=id=>document.getElementById(id);
const WORDS={safe:["Safe mode","Every Witcircle change off at once (today's JEELIVE app for everyone)."],neet:["NEET","NEET can be chosen and played (approved chapters only)."],
choose:["First-open question","Exam and class asked once before sign-in; Home's exam chip; Account → Meri taiyari."],confirm:["Existing students' question","A student without a type is asked their class once on Home."],brand:["Witcircle name","The Witcircle logo in the app instead of JEELIVE's (the store icon and name come with the next published build)."]};
async function call(path,opt={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",...opt,headers:{"Content-Type":"application/json",...(opt.method?{"X-Owner-Panel":"1"}:{}),...(opt.headers||{})}});
 if(r.status===401){$("signin").hidden=false;$("panel").hidden=true;throw new Error("Please sign in.")}const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.detail||("Error "+r.status));return j}
function el(tag,attrs={},...kids){const e=document.createElement(tag);for(const[k,v]of Object.entries(attrs)){if(k==="on")e.addEventListener("click",v);else if(k==="cls")e.className=v;else e.setAttribute(k,v)}for(const k of kids)e.append(k);return e}
function guard(fn){return async(ev)=>{const b=ev.currentTarget;b.disabled=true;$("err").textContent="";try{await fn()}catch(e){$("err").textContent=e.message}finally{b.disabled=false}}}
function drawSwitches(s){const box=$("switches");box.replaceChildren();for(const[k,[name,line]]of Object.entries(WORDS)){
 box.append(el("div",{cls:"row"},el("div",{cls:"grow"},el("b",{},name),el("div",{cls:"muted"},line)),
 el("button",{cls:(k==="safe"?"danger ":"")+(s[k]?"on":""),"data-testid":"wc-switch-"+k,on:guard(async()=>{if(!confirm((s[k]?"Turn off ":"Turn on ")+name+"?"))return;drawSwitches((await call("witcircle/switches",{method:"POST",body:JSON.stringify({[k]:!s[k]})})).switches)})},s[k]?"On":"Off")))}}
function drawChapters(d){$("chapters-sum").textContent=d.on+" of "+d.total+" approved. Only approved chapters reach NEET students.";const box=$("chapters");box.replaceChildren();let head="";
 for(const c of d.chapters){const group=c.part||c.subject;if(group!==head){head=group;box.append(el("h3",{},group))}
 box.append(el("div",{cls:"row"},el("div",{cls:"grow"},c.chapter,el("div",{cls:"muted"},c.cards+" cards"+(c.by?" · "+c.by:""))),
 el("button",{cls:c.on?"on":"","data-testid":"wc-chapter-"+c.subject+"-"+c.chapter,on:guard(async()=>{await call("witcircle/neet/chapters",{method:"POST",body:JSON.stringify({items:[{subject:c.subject,chapter:c.chapter,on:!c.on}]})});await loadChapters()})},c.on?"Approved":"Off")))}}
function drawRank(d){const box=$("rank");box.replaceChildren();for(const t of d.tables){const rows=el("table");for(const[a,b]of t.rows)rows.append(el("tr",{},el("td",{},a),el("td",{},b)));
 box.append(el("div",{cls:"card"},el("b",{},t.title),el("div",{cls:"muted"},"Source: ",el("a",{href:t.source.url,target:"_blank",rel:"noopener noreferrer"},t.source.name)," · pages "+t.source.pages),rows,
 el("p",{cls:"muted"},"Checked by: "+(t.checks.map(c=>c.who).join(", ")||"nobody yet")),
 el("button",{"data-testid":"wc-rank-check-"+t.id,on:guard(async()=>{if(!confirm("I have checked every number against the source."))return;await call("witcircle/rank/check",{method:"POST",body:JSON.stringify({id:t.id})});await loadRank()})},"I checked it")," ",
 el("button",{cls:t.on?"on":"","data-testid":"wc-rank-switch-"+t.id,...(t.can_turn_on||t.on?{}:{disabled:""}),on:guard(async()=>{await call("witcircle/rank/switch",{method:"POST",body:JSON.stringify({id:t.id,on:!t.on})});await loadRank()})},t.on?"On":"Off")))}}
async function loadChapters(){drawChapters(await call("witcircle/neet/chapters"))}
async function loadRank(){drawRank(await call("witcircle/rank"))}
(async()=>{try{drawSwitches((await call("witcircle/switches")).switches);$("panel").hidden=false;await loadChapters();await loadRank()}catch(e){if(!$("signin").hidden)return;$("err").textContent=e.message}})();
</script></body></html>"""


def make_router():
    router = APIRouter(prefix="/owner")

    @router.get("/witcircle", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    return router
