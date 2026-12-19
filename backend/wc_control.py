"""Witcircle part 8: the owner's control room, one page (GET /api/owner/witcircle): the switches (safe mode, NEET, the
first-open question, the existing students' question, the name), NEET's 84 chapters (every one open unless closed here),
and NEET Rank's tables. Everything starts on (owner, 11 Dec 2026); safe mode is the one switch that starts off.
The page signs in by itself with the owner panel's own sign-in (POST /api/owner/session: the jeelive.ai owner/admin
email and password, the same 8-hour owner session) and writes only through the routes that already check the owner and
the panel's mark (witcircle.py, wc_neet.py, wc_rank.py).

GET /api/owner/witcircle/me tells the app whether the signed-in account may open the room (Account shows the row only
then): the website's own admin check (its student list), asked with this phone's website session. The answer is kept
in this server's memory for an hour, nothing is written."""
import secrets
import time
from html import escape

from fastapi import APIRouter, Header
from fastapi.responses import HTMLResponse

import jl_proxy
from jl_transport import UpstreamError, canonical_request

NO_STORE = {"Cache-Control": "no-store"}
OWNER_SEEN: dict = {}  # session handle -> (monotonic time, may open the room); memory only
OWNER_SECONDS = 3600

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
label{display:block;margin:12px 0 4px;font-size:13px;color:#B9BDC9}select{width:100%;min-height:48px;font:inherit;color:#fff;background:#0E0F14;border:1px solid #3A3E4C;border-radius:12px;padding:10px 12px}input{box-sizing:border-box;width:100%;min-height:48px;font:inherit;color:#fff;background:#0E0F14;border:1px solid #3A3E4C;border-radius:12px;padding:10px 12px}
button.wide{width:100%;min-height:48px;margin-top:16px;background:#2F6BFF;border-color:#2F6BFF;font-weight:600}
li.key{color:#7CF0A8;font-weight:600}.scroll{overflow-x:auto}
.chip{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;margin:4px 6px 4px 0;border-radius:999px;border:1px solid #3A3E4C;background:#232633;color:#fff;text-decoration:none}
</style></head><body><main>
<h1>Witcircle control room</h1><p class="muted">Everything starts on; turn off anything here. Safe mode turns every Witcircle change off at once. A switch reaches phones within about 30 seconds. Every change is logged; nothing is deleted.</p>
<p id="err" class="err" role="alert" data-testid="wc-control-error"></p>
<section id="signin" class="card" hidden data-testid="wc-control-signin"><h2>Sign in</h2><p class="muted">Your jeelive.ai owner or admin email and password. The sign-in lasts 8 hours on this browser.</p>
<form id="signin-form" novalidate><label for="email">Email</label><input id="email" type="email" autocomplete="username" required data-testid="wc-control-email">
<label for="password">Password</label><input id="password" type="password" autocomplete="current-password" required data-testid="wc-control-password">
<button id="signin-go" class="wide" type="submit" data-testid="wc-control-signin-button">Sign in</button></form></section>
<div id="panel" hidden>
<section class="card" data-testid="wc-control-switches"><h2>Switches</h2><div id="switches"></div></section>
<section class="card" data-testid="wc-control-seeas"><h2>See the app as</h2><p class="muted">Opens the app in this browser with that exam and class picked; tap Save there. It changes only this browser (and your own account if you are signed in there).</p><div id="seeas"></div></section>
<section class="card" data-testid="wc-control-students"><h2>Students by exam and class</h2><div id="students"></div></section>
<section class="card" data-testid="wc-control-chapters"><h2>NEET chapters</h2><p class="muted" id="chapters-sum"></p><div id="chapters"></div></section>
<section class="card" data-testid="wc-control-rank"><h2>NEET Rank tables</h2><p class="muted">Each table opens by itself once every number in it is found in its source document (the page is shown beside each number). You can turn any table off.</p><button id="rank-match" type="button" data-testid="wc-rank-match">Match with the sources again</button><div id="rank"></div></section>
<section class="card" data-testid="wc-control-college"><h2>NEET college data</h2><p class="muted">Every opening and closing rank is read from MCC's own allotment lists, each with its document page. The five college tools open together by themselves once MCC and all 36 states and union territories are covered; you can turn them off. A held number leaves every phone at once. Nothing is deleted.</p><div id="college"></div>
<label for="cl-round">Round</label><select id="cl-round" data-testid="wc-college-round"></select><label for="cl-college">College code or a word of its name (optional)</label><input id="cl-college" maxlength="80" data-testid="wc-college-search"><button id="cl-go" class="wide" type="button" data-testid="wc-college-show">Show numbers</button><div id="college-rows" class="scroll"></div></section>
<section class="card" data-testid="wc-control-cards"><h2>NEET cards</h2><p class="muted">A held card is in no deck, daily or offline bank until you release it. A fix keeps the old card; nothing is deleted.</p><div><button data-testid="wc-cards-held" data-what="held">Held</button> <button data-testid="wc-cards-reported" data-what="reported">Reported</button> <button data-testid="wc-cards-check" data-what="check">To check</button> <button data-testid="wc-cards-health" data-what="health">Chapter health</button></div><div id="cards"></div></section>
<section class="card" data-testid="wc-control-factory"><h2>Card factory (V8)</h2><p class="muted">Cards made from real sources: NCERT Exemplar, NCERT's own figures, past NEET papers. A batch is held until you approve it after reading its pilot report; any source can be switched off at once. Nothing is deleted.</p><div id="factory"></div><div id="factory-cards"></div></section>
<section class="card" data-testid="wc-control-company"><h2>Company name</h2><p class="muted">Shown on the privacy page while the Witcircle name is on.</p>
<label for="company">Company</label><input id="company" maxlength="80" data-testid="wc-control-company-input"><button id="company-save" class="wide" type="button" data-testid="wc-control-company-save">Save company name</button><p id="company-note" class="muted"></p></section>
<section class="card" data-testid="wc-control-history"><h2>Change history</h2><p class="muted">Every change made here: what, who and when. Newest first.</p><div id="history"></div></section>
</div></main>
<script nonce="__NONCE__">
const $=id=>document.getElementById(id);
const WORDS={safe:["Safe mode","Emergency button, off by default: every Witcircle change off at once (today's JEELIVE app for everyone)."],neet:["NEET","NEET can be chosen and played (every chapter open unless closed below)."],
choose:["First-open question","Exam and class asked once before sign-in; Home's exam chip; Account → Meri taiyari."],confirm:["Existing students' question","A student without a type is asked their class once on Home."],brand:["Witcircle name","The Witcircle logo in the app instead of JEELIVE's (the store icon and name come with the next published build)."]};
async function call(path,opt={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",...opt,headers:{"Content-Type":"application/json",...(opt.method?{"X-Owner-Panel":"1"}:{}),...(opt.headers||{})}});
 if(r.status===401){$("signin").hidden=false;$("panel").hidden=true;throw new Error("Please sign in.")}const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.detail||("Error "+r.status));return j}
function el(tag,attrs={},...kids){const e=document.createElement(tag);for(const[k,v]of Object.entries(attrs)){if(k==="on")e.addEventListener("click",v);else if(k==="cls")e.className=v;else e.setAttribute(k,v)}for(const k of kids)e.append(k);return e}
function guard(fn){return async(ev)=>{const b=ev.currentTarget;b.disabled=true;$("err").textContent="";try{await fn()}catch(e){$("err").textContent=e.message}finally{b.disabled=false}}}
function drawSwitches(s){const box=$("switches");box.replaceChildren();for(const[k,[name,line]]of Object.entries(WORDS)){
 box.append(el("div",{cls:"row"},el("div",{cls:"grow"},el("b",{},name),el("div",{cls:"muted"},line)),
 el("button",{cls:(k==="safe"?"danger ":"")+(s[k]?"on":""),"data-testid":"wc-switch-"+k,on:guard(async()=>{if(!confirm((s[k]?"Turn off ":"Turn on ")+name+"?"))return;drawSwitches((await call("witcircle/switches",{method:"POST",body:JSON.stringify({[k]:!s[k]})})).switches)})},s[k]?"On":"Off")))}}
function drawChapters(d){$("chapters-sum").textContent=d.on+" of "+d.total+" open. Every chapter is open unless you close it here; held cards never reach students.";const box=$("chapters");box.replaceChildren();let head="";
 for(const c of d.chapters){const group=c.part||c.subject;if(group!==head){head=group;box.append(el("h3",{},group))}
 box.append(el("div",{cls:"row"},el("div",{cls:"grow"},c.chapter,el("div",{cls:"muted"},c.cards+" cards"+(c.by?" · "+c.by:""))),
 el("button",{cls:c.on?"on":"","data-testid":"wc-chapter-"+c.subject+"-"+c.chapter,on:guard(async()=>{await call("witcircle/neet/chapters",{method:"POST",body:JSON.stringify({items:[{subject:c.subject,chapter:c.chapter,on:!c.on}]})});await loadChapters()})},c.on?"Open":"Closed")))}}
function drawRank(d){const box=$("rank");box.replaceChildren();for(const t of d.tables){const rows=el("table");for(const[a,b]of t.rows)rows.append(el("tr",{},el("td",{},a),el("td",{},b)));
 box.append(el("div",{cls:"card"},el("b",{},t.title),el("div",{cls:"muted"},"Source: ",el("a",{href:t.source.url,target:"_blank",rel:"noopener noreferrer"},t.source.name)," · pages "+t.source.pages),rows,
 el("p",{cls:"muted","data-testid":"wc-rank-match-"+t.id},t.match?(t.match.ok?"Every number found in the source (pages "+t.match.pages+") · "+new Date(t.match.at).toLocaleDateString():"Not matched: "+t.match.note):"Not matched with its source yet."),
 el("p",{cls:"muted"},"Also checked by: "+(t.checks.map(c=>c.who).join(", ")||"nobody yet")),
 el("button",{"data-testid":"wc-rank-check-"+t.id,on:guard(async()=>{if(!confirm("I have checked every number against the source."))return;await call("witcircle/rank/check",{method:"POST",body:JSON.stringify({id:t.id})});await loadRank();await loadHistory()})},"I checked it")," ",
 el("button",{cls:t.shown?"on":"","data-testid":"wc-rank-switch-"+t.id,...(t.can_turn_on||t.shown?{}:{disabled:""}),on:guard(async()=>{if(!confirm((t.shown?"Hide ":"Show ")+t.title+"?"))return;await call("witcircle/rank/switch",{method:"POST",body:JSON.stringify({id:t.id,on:!t.shown})});await loadRank();await loadHistory()})},t.shown?"Shown":"Off")))}}
async function loadChapters(){drawChapters(await call("witcircle/neet/chapters"))}
async function loadRank(){drawRank(await call("witcircle/rank"))}
async function loadCollege(){const d=await call("witcircle/college"),c=d.coverage,box=$("college");box.replaceChildren();
 box.append(el("p",{"data-testid":"wc-college-coverage"},"MCC: "+(c.mcc?"checked (build "+d.active+")":"not yet")+" · States and UTs covered: "+c.covered+" of "+c.of+" · "+d.colleges+" colleges · "+d.held+" numbers held"));
 if(c.gaps&&c.gaps.length)box.append(el("p",{cls:"muted","data-testid":"wc-college-gaps"},"Checked but not yet whole (a year or round still to find or note): "+c.gaps.join(", ")));
 const t=el("table"),sel=$("cl-round"),was=sel.value;t.append(el("tr",{},...["Year","Round","Rows","Seats"].map(h=>el("td",{},el("b",{},h)))));sel.replaceChildren();
 for(const r of d.rounds){t.append(el("tr",{},el("td",{},String(r.year)),el("td",{},r.name+(r.stray?" (stray)":"")+(r.version&&r.version!=="final"?" · "+r.version:"")),el("td",{},String(r.rows)),el("td",{},String(r.seats))));sel.append(el("option",{value:r.year+"|"+r.round},r.year+" · "+r.name))}
 if(was)sel.value=was;box.append(el("div",{cls:"scroll"},t));
 box.append(el("div",{cls:"row"},el("div",{cls:"grow"},el("b",{},"College tools"),el("div",{cls:"muted"},d.tools_open?"Open for students.":(c.complete?"Off: every state is covered; they open only when you turn them on.":"Waiting: coverage is not complete yet; then they open when you turn them on."))),
  el("button",{cls:d.tools_open?"on":"","data-testid":"wc-college-tools",...(c.complete?{}:{disabled:""}),on:guard(async()=>{if(!confirm((d.tools_open?"Turn off":"Turn on")+" the college tools?"))return;await call("witcircle/college/tools",{method:"POST",body:JSON.stringify({on:!d.tools_open})});await loadCollege()})},d.tools_open?"On":"Off")))}
async function showCollegeRows(){const[y,r]=$("cl-round").value.split("|");if(!y)return;const q=$("cl-college").value.trim();
 const d=await call("witcircle/college/cutoffs?year="+y+"&round="+encodeURIComponent(r)+(q?"&college="+encodeURIComponent(q):""));
 const box=$("college-rows");box.replaceChildren(el("p",{cls:"muted","data-testid":"wc-college-count"},d.rows.length+" numbers"+(d.rows.length>=400?" (the first 400: type a college to narrow)":"")));
 const t=el("table");t.append(el("tr",{},...["College","Course","Quota","Seat","Opening","Closing","Seats","Page",""].map(h=>el("td",{},el("b",{},h)))));
 for(const x of d.rows)t.append(el("tr",{},el("td",{},x.name||x.college),el("td",{},x.course),el("td",{},x.quota),el("td",{},x.cat),el("td",{},String(x.open)),el("td",{},String(x.close)),el("td",{},String(x.seats)),
  el("td",{},el("a",{href:x.source.url,target:"_blank",rel:"noopener noreferrer"},"p. "+x.source.page)),
  el("td",{},el("button",{cls:x.held?"danger on":"","data-testid":"wc-college-hold-"+x.key,on:guard(async()=>{const why=x.held?"":(prompt("Why hold this number?")||"").trim();if(!x.held&&!why)return;await call("witcircle/college/hold",{method:"POST",body:JSON.stringify({key:x.key,held:!x.held,why})});await showCollegeRows();await loadCollege()})},x.held?"Held":"Hold"))));
 box.append(t)}
const CLS=c=>c==="dropper"?"Dropper":"Class "+c;
function drawSeeAs(){const box=$("seeas");box.replaceChildren();for(const e of["jee","neet"])for(const c of["11","12","dropper"])
 box.append(el("a",{cls:"chip",href:"/choose?edit=1&as="+e+"."+c,target:"_blank",rel:"noopener","data-testid":"wc-see-"+e+"-"+c},e.toUpperCase()+" · "+CLS(c)))}
async function loadStudents(){const d=await call("witcircle/students");const t=el("table");for(const e of["JEE","NEET"])for(const c of["11","12","dropper"])
 t.append(el("tr",{},el("td",{},e+" · "+CLS(c)),el("td",{"data-testid":"wc-count-"+e+"-"+c},String(d.counts[e+"."+c]))));
 $("students").replaceChildren(el("p",{cls:"muted"},d.total+" students have chosen an exam. A student who has not chosen sees JEE."),t)}
let CARDS="held";
async function loadCards(what){CARDS=what;const box=$("cards");box.replaceChildren(el("p",{cls:"muted"},"Loading…"));
 if(what==="health"){const d=await call("witcircle/cards/health");const t=el("table");t.append(el("tr",{},...["Chapter","Class","Cards","Held","Reports",""].map(x=>el("td",{},el("b",{},x)))));
  for(const c of d.chapters)t.append(el("tr",{"data-testid":"wc-health-"+c.subject+"-"+c.chapter},el("td",{},(c.part||c.subject)+" · "+c.chapter),el("td",{},c.class),el("td",{},String(c.cards)),el("td",{},String(c.held)),el("td",{},String(c.reports)),
   el("td",{},el("button",{"data-testid":"wc-sample-"+c.subject+"-"+c.chapter,on:guard(async()=>drawCards((await call("witcircle/cards/sample?subject="+encodeURIComponent(c.subject)+"&chapter="+encodeURIComponent(c.chapter))).cards,"Five cards of "+c.chapter+" to spot-check"))},"Sample"))));
  box.replaceChildren(el("p",{cls:"muted"},d.held+" NEET cards held in all."),el("div",{cls:"scroll"},t));return}
 const d=await call("witcircle/cards/review?what="+what);drawCards(d.cards,d.total+" cards"+(d.total>d.cards.length?" (the first "+d.cards.length+" shown)":""))}
function drawCards(cards,head){const box=$("cards");box.replaceChildren(el("p",{cls:"muted","data-testid":"wc-cards-head"},head));
 for(const c of cards){const opts=el("ol",{type:"A"});(c.options||[]).forEach((o,i)=>opts.append(el("li",{cls:String(i)===String(c.answer)?"key":""},o)));
  const fix=guard(async()=>{const a=prompt("Correct option: A, B, C or D","ABCD"[Number(c.answer)]||"");if(a===null)return;const e=prompt("Explanation",c.explain||"");if(e===null)return;
   const why=prompt("Why this fix? (kept with the old card)","checked against NCERT");if(!why)return;const body={why};const k="ABCD".indexOf(a.trim().toUpperCase());
   if(k>=0&&String(k)!==String(c.answer))body.answer=k;if(e.trim()&&e.trim()!==(c.explain||""))body.explain=e.trim();if(!("answer"in body)&&!("explain"in body))return;
   await call("witcircle/cards/"+c.id+"/fix",{method:"POST",body:JSON.stringify(body)});await loadCards(CARDS);await loadHistory()});
  box.append(el("div",{cls:"card","data-testid":"wc-card-"+c.id},el("div",{cls:"muted"},(c.part||c.subject)+" · "+c.chapter+(c.held?" · held":"")+(c.reports?" · "+c.reports+" reports":"")+(c.versions?" · "+c.versions+" earlier versions kept":"")),
   el("b",{},c.prompt),opts,el("p",{cls:"muted"},"Explanation: "+(c.explain||"")),el("p",{cls:"muted"},"Why: "+(c.reasons.map(r=>r.why).filter(Boolean).join(" · ")||"no reason kept")),
   ...(c.exam==="NEET"?[el("button",{"data-testid":"wc-card-release-"+c.id,on:guard(async()=>{if(!confirm("Release this card to students?"))return;await call("witcircle/cards/"+c.id+"/release",{method:"POST",body:JSON.stringify({why:"checked in the control room"})});await loadCards(CARDS);await loadHistory()})},"Release")," ",
   el("button",{"data-testid":"wc-card-hold-"+c.id,on:guard(async()=>{await call("witcircle/cards/"+c.id+"/hold",{method:"POST",body:JSON.stringify({why:"kept held in the control room"})});await loadCards(CARDS);await loadHistory()})},"Keep held")," ",
   el("button",{"data-testid":"wc-card-fix-"+c.id,on:fix},"Fix key / explanation")]:[el("p",{cls:"muted"},"A JEE card: corrected in its card file.")])))}}
for(const b of document.querySelectorAll("[data-what]"))b.addEventListener("click",guard(()=>loadCards(b.dataset.what)));
async function loadFactory(){drawFactory(await call("witcircle/factory"))}
function drawFactory(d){const box=$("factory");box.replaceChildren();
 if(!d.batches.length)box.append(el("p",{cls:"muted"},"No batch released yet."));
 for(const b of d.batches)box.append(el("div",{cls:"row"},el("div",{cls:"grow"},el("b",{},b.title),el("div",{cls:"muted","data-testid":"wc-factory-batch-"+b.id},b.cards+" cards · "+b.pictures+" with a picture · "+b.sample+" in the sample · "+(b.approved?"approved: "+b.dealt+" dealt":"held until you approve"))),
  el("button",{"data-testid":"wc-factory-sample-"+b.id,on:guard(async()=>drawFactoryCards((await call("witcircle/factory?batch="+encodeURIComponent(b.id))).cards))},"Sample")," ",
  el("button",{cls:b.approved?"on":"","data-testid":"wc-factory-approve-"+b.id,on:guard(async()=>{if(!confirm(b.approved?"Hold this batch again?":"Approve this batch? Its cards reach students, before the older cards of their chapters."))return;drawFactory(await call("witcircle/factory/batch",{method:"POST",body:JSON.stringify({id:b.id,approved:!b.approved})}));await loadHistory()})},b.approved?"Hold again":"Approve")));
 if(d.sources.length)box.append(el("h3",{},"Sources"));
 for(const s of d.sources)box.append(el("div",{cls:"row"},el("div",{cls:"grow"},s.name,el("div",{cls:"muted"},s.cards+" cards")),
  el("button",{cls:s.on?"on":"","data-testid":"wc-factory-source-"+s.id,on:guard(async()=>{if(!confirm((s.on?"Switch off ":"Switch on ")+s.name+"?"))return;drawFactory(await call("witcircle/factory/source",{method:"POST",body:JSON.stringify({id:s.id,on:!s.on})}));await loadHistory()})},s.on?"On":"Off")))}
function lettered(p,target){const NS="http://www.w3.org/2000/svg",s=document.createElementNS(NS,"svg"),put=(e,a)=>{for(const[k,v]of Object.entries(a))e.setAttribute(k,String(v));return e};
 put(s,{viewBox:"0 0 "+p.w+" "+p.h,style:"width:100%;max-width:420px;background:#fff;border-radius:8px;display:block"});
 s.append(put(document.createElementNS(NS,"image"),{href:"/api/rf/pictures/"+encodeURIComponent(p.id)+"?v="+encodeURIComponent(p.sha),width:p.w,height:p.h}));
 const r=Math.max(p.w/34,12);for(const m of p.marks||[]){const on=m.letter===target;
  s.append(put(document.createElementNS(NS,"circle"),{cx:m.x,cy:m.y,r,fill:on?"#B45309":"#fff",stroke:"#374151","stroke-width":r*0.16}));
  const t=put(document.createElementNS(NS,"text"),{x:m.x,y:m.y+r*0.4,"text-anchor":"middle","font-size":r*1.15,"font-weight":"bold",fill:on?"#fff":"#111827"});t.textContent=m.letter;s.append(t)}return s}
function drawFactoryCards(cards){const box=$("factory-cards");box.replaceChildren(el("p",{cls:"muted","data-testid":"wc-factory-cards-head"},cards.length+" sample cards: check each key, picture letter and source."));
 for(const c of cards){const opts=el("ol",{type:"A"});(c.options||[]).forEach((o,i)=>opts.append(el("li",{cls:String(i)===String(c.answer)?"key":""},o)));
  const dg=c.diagram&&c.diagram.picture?c.diagram:null;
  box.append(el("div",{cls:"card","data-testid":"wc-factory-card-"+c.id},el("div",{cls:"muted"},c.chapter+" · "+((c.source||{}).credit||"")),el("b",{},c.prompt),
   ...(dg?[lettered(dg.picture,dg.target),el("div",{cls:"muted"},(dg.target?"Label "+dg.target+" · ":"")+dg.credit)]:[]),opts,el("p",{cls:"muted"},"Explanation: "+(c.explain||"(the chapter only)")),
   ...(c.reveal?[el("div",{cls:"muted"},"Shown after answering: "+c.reveal.title),lettered(c.reveal,"")]:[]),
   el("button",{"data-testid":"wc-factory-hold-"+c.id,on:guard(async()=>{const why=prompt("Why hold this card? (kept with it)","wrong key");if(!why)return;await call("witcircle/cards/"+c.id+"/hold",{method:"POST",body:JSON.stringify({why})});await loadHistory()})},"Hold this card")))}}
function few(list){const out=list.slice(0,6).join(", ");return list.length>6?out+" … and "+(list.length-6)+" more":out}
function said(h){const c=h.change||{};
 if(h.what==="switches")return few(Object.entries(c.changes||{}).map(([k,v])=>k==="company"?"Company name: "+v:(WORDS[k]?WORDS[k][0]:k)+(v?" on":" off")));
 if(h.what==="cards")return "Card "+(c.card||"")+": "+(c.did||"")+(c.why?" ("+c.why+")":"");
 if(h.what==="chapters")return Array.isArray(c.changes)?few(c.changes.map(x=>typeof x==="string"?x:x.chapter+(x.on?" opened":" closed"))):String(c.changes||"Chapters");
 return "Rank table "+(c.table||"")+": "+(c.did||"")}
async function loadHistory(){const d=await call("witcircle/history");const box=$("history");box.replaceChildren();if(!d.history.length){box.append(el("p",{cls:"muted"},"No changes yet."));return}
 for(const h of d.history)box.append(el("div",{cls:"row"},el("div",{cls:"grow"},el("b",{},said(h)),el("div",{cls:"muted"},(h.by||"someone")+" · "+(h.at?new Date(h.at).toLocaleString():"")))))}
async function loadCompany(){const r=await fetch("/api/app/company",{cache:"no-store"});if(r.ok)$("company").value=(await r.json()).name}
$("company-save").addEventListener("click",guard(async()=>{const j=await call("witcircle/company",{method:"POST",body:JSON.stringify({name:$("company").value})});$("company").value=j.name;$("company-note").textContent="Saved. Phones show it within 5 minutes.";await loadHistory()}));
$("rank-match").addEventListener("click",guard(async()=>{drawRank(await call("witcircle/rank/match",{method:"POST",body:"{}"}));await loadHistory()}));
$("cl-go").addEventListener("click",guard(showCollegeRows));
async function start(){try{drawSwitches((await call("witcircle/switches")).switches);$("signin").hidden=true;$("panel").hidden=false;drawSeeAs();await loadStudents();await loadChapters();await loadRank();await loadCollege();await loadCompany();await loadHistory();await loadCards("held");await loadFactory()}catch(e){if(!$("signin").hidden){$("email").focus();return}$("err").textContent=e.message}}
$("signin-form").addEventListener("submit",async ev=>{ev.preventDefault();const b=$("signin-go");b.disabled=true;b.textContent="Signing in…";$("err").textContent="";
 try{const r=await fetch("/api/owner/session",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:$("email").value.trim(),password:$("password").value})});
 const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(typeof j.detail==="string"?j.detail:"Please enter your email and password.");$("password").value="";await start()}
 catch(e){$("err").textContent=e.message}finally{b.disabled=false;b.textContent="Sign in"}});
start();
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

    @router.get("/witcircle/me", include_in_schema=False)
    async def may_open(x_jl_sid: str = Header("", max_length=128)):
        """{"owner": true} only when this phone's website session may read the website's student list."""
        now = time.monotonic()
        hit = OWNER_SEEN.get(x_jl_sid)
        if hit and now - hit[0] < OWNER_SECONDS:
            return {"owner": hit[1]}
        cookies = await jl_proxy.load_jeelive_jar(x_jl_sid) if x_jl_sid else {}  # the owner signs in on jeelive.ai
        if not cookies:
            return {"owner": False}
        try:
            probe = await canonical_request(jl_proxy.client(), "GET", f"{jl_proxy.JEELIVE_API}/admin/students", path="admin/students",
                                            params={"q": "0000000000"}, body=None,
                                            headers={"Accept": "application/json", "Cookie": "; ".join(f"{k}={v}" for k, v in cookies.items())})
        except UpstreamError:
            return {"owner": False}  # the website did not answer: ask again next time
        sets, gone = jl_proxy.cookie_changes(cookies, probe.headers)
        if sets or gone:  # keep any cookie the website renewed, as every relayed call does
            await jl_proxy.save_cookie_changes(x_jl_sid, sets, gone)
        if len(OWNER_SEEN) > 5000:
            OWNER_SEEN.clear()
        OWNER_SEEN[x_jl_sid] = (now, probe.status_code == 200)
        return {"owner": probe.status_code == 200}

    return router
