// Super Admin › High chance, one subject: its own PDF, cut by the machine from its own print (free) or read by AI; the private tests older uploads made list here.
import React,{useEffect,useRef,useState} from 'react';
import {Check,Loader2,Plus,RotateCw,Scissors,Sparkles,Upload,Wrench,X} from 'lucide-react';
import {Link} from 'react-router-dom';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {sendBook} from '../master/uploadBook';
import {HcAddAll,HcRemoveButton} from './HcRemove';
import {HcFixRow} from './HcFixRow';
import {MCQ_ONLY} from '../../lib/examProfile';
import {HOME_EXAM} from '../../lib/exams';

const BOOK={uploading:'Bhej rahe hain',received:'Line mein',reading:'Padh rahi hai',chapters_needed:'Chapter ke page mark karo',matching:'Kaat rahi hai',
 attention_needed:'Kuch sawaal theek karne hain',ready:'Taiyaar',published:'Test ban gaye',failed:'Ruk gaya'};
const WHOLE={uploading:'Bhej rahe hain (adhoora ho to wahi PDF dobara chuno)',received:'Line mein',reading:'AI padh raha hai',matching:'Sawaal list mein jud rahe hain',
 published:'List mein jud gaye',failed:'Ruk gaya'};
const WORKING=['received','reading','matching'];
const SET={draft:'Draft',published:'Private',scheduled:'Private'};

export function HcUpload({subject,short,onDone,ai}){
 const ref=useRef(null),mode=useRef('ai'),stopped=useRef(false),[busy,setBusy]=useState(''),[msg,setMsg]=useState(''),[ask,setAsk]=useState(false);
 useEffect(()=>()=>{stopped.current=true;},[]);
 function pick(m){if(m==='ai'&&!ask){setAsk(true);return;}setAsk(false);mode.current=m;ref.current?.click();}
 async function send(f){
  if(!f)return;const m=mode.current;setBusy(m);stopped.current=false;
  try{await sendBook({file:f,title:f.name.replace(/\.pdf$/i,'').slice(0,160)||'High Chance PDF',sectionId:HOME_EXAM+':mocks',highChance:subject,whole:true,reader:m,stopped,onProgress:(t,p)=>setMsg(`${t}${p?` · ${Math.round(p*100)}%`:''}`)});
   toast.success(m==='machine'?'PDF pahunch gayi. Machine apni samajh dikhayegi, phir sawaal kaat kar list mein jodegi.':'PDF pahunch gayi. Ab AI har page padhega aur sawaal seedha list mein judenge.');setMsg('');onDone();}
  catch(e){toast.error(e.message,{duration:12000});setMsg(e.message);}
  finally{setBusy('');mode.current='ai';if(ref.current)ref.current.value='';}
 }
 const Spin=<Loader2 size={16} className="spin"/>;
 return <div className="hc-machine" data-testid="hc-admin-machine">
  <p className="ch-muted">{short} ki poori PDF daaliye (100 MB tak). Do raaste, chunaav aapka. Sawaal seedha {short} ki list mein judenge; jo saaf nahi, woh page ke saath "Theek karo" mein dikhenge.</p>
  <div className="hc-two">
   <button type="button" className="ch-btn" disabled={!!busy} onClick={()=>pick('machine')} data-testid="hc-admin-upload-machine">{busy==='machine'?Spin:<Scissors size={16}/>}<span><b>Machine se kaato</b><small>free · turant · PHY-001 jaise label wali kitaab</small></span></button>
   <button type="button" className="ch-btn ghost" disabled={!!busy} onClick={()=>pick('ai')} data-testid="hc-admin-upload-ai">{busy==='ai'?Spin:<Sparkles size={16}/>}<span><b>AI se padho</b><small>kisi bhi PDF ke liye · AI balance se</small></span></button>
  </div>
  {ask&&<div className="hc-admin-dry" data-testid="hc-admin-upload-ai-cost"><p>Kharcha pehle: har PDF page = 1 AI page (AI balance se).{ai?` Aaj ${Math.max(0,ai.limit-ai.today)} / ${ai.limit} AI page bache; baaki agle din.`:''}</p>
   <span className="hc-admin-actions"><button type="button" onClick={()=>pick('ai')} data-testid="hc-admin-upload-ai-yes">Haan, PDF chuno</button><button type="button" onClick={()=>setAsk(false)} data-testid="hc-admin-upload-ai-no">Chhodo</button></span></div>}
  <input ref={ref} type="file" accept="application/pdf,.pdf" hidden disabled={!!busy} onChange={e=>send(e.target.files?.[0])} data-testid="hc-admin-upload-file"/>
  {msg&&<small className="ch-muted" data-testid="hc-admin-upload-progress"><Upload size={13}/> {msg}</small>}
 </div>;
}

const span=r=>(r||[]).map(([a,b])=>a===b?`${a}`:`${a}–${b}`).join(', ');
function Mark({ok}){return ok?<Check size={13} className="hc-ok"/>:<X size={13} className="hc-bad"/>;}

// The samajh-card: what the machine understood of the PDF before cutting it.
function HcCard({c,id}){
 const w=c.where||{},n=c.questions;
 const rows=[['questions',`Sawaal ${n} (${c.mcq} MCQ${MCQ_ONLY?'':`, ${c.integer} numerical`})${c.missing?` · ${c.missing} key mein hain par sawaal nahi mile`:''}`,w.question,n>0&&!c.missing],['keys',`Key ${c.keys}`,w.key,n>0&&c.keys===n],
  ['solutions',`Solutions ${c.solutions}`,w.solution,n>0&&c.solutions===n],['chapters',`Chapter ${c.chapters}/${n}`,null,n>0&&c.chapters===n]];
 return <div className="hc-card" data-testid={'hc-admin-card-'+id}>
  <b>Machine ki samajh{c.label?` · label ${c.label}-001…`:''}</b>
  {rows.map(([k,t,r,ok])=><span key={k} data-testid={`hc-admin-card-${k}-${id}`}><Mark ok={ok}/>{t}{r&&r.length?` · page ${span(r)}`:''}</span>)}
  {w.index&&w.index.length>0&&<span data-testid={'hc-admin-card-index-'+id}><Mark ok/>Index page {span(w.index)} chhode</span>}
 </div>;
}

const OWN=/^(AI |Aaj |Saare |Machine )/;
const wait=b=>b.state==='published'?'':b.state==='failed'||OWN.test(b.message||'')?b.message:b.state==='uploading'?'PDF aa rahi hai.'
 :b.reader==='machine'?'PDF mil gayi. Machine kuch second mein har page padhegi.':'PDF mil gayi. AI jaldi har page padhna shuru karega.';
const stateOf=b=>b.reader==='machine'&&b.state==='reading'?'Machine padh rahi hai':b.reader==='machine'&&b.state==='failed'&&b.card&&!b.card.ok?'Machine ko samajh nahi aayi':WHOLE[b.state]||b.state;

// "AI se padho" is paid: its cost is fetched and shown first; the press sends the pages it showed (a changed cost is refused).
function AiButton({b,d,onPage}){
 const [busy,setBusy]=useState(false),[cost,setCost]=useState(null);
 async function see(){setBusy(true);try{setCost(await api(`/admin/high-chance/${HOME_EXAM}/pdfs/book/${b.id}/ai-cost`));}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 async function go(){setBusy(true);try{const r=await post(`/admin/high-chance/${HOME_EXAM}/pdfs/book/${b.id}/read-with-ai`,{expected_revision:d.revision,cost_pages:cost.pages});toast.success(r.message);setCost(null);onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});setCost(null);}finally{setBusy(false);}}
 if(cost)return <span className="hc-admin-actions" data-testid={'hc-admin-book-ai-cost-'+b.id}><small>{cost.message}</small>
  <button type="button" disabled={busy} onClick={go} data-testid={'hc-admin-book-ai-yes-'+b.id}>{busy?<Loader2 size={14} className="spin"/>:<Sparkles size={14}/>}Haan, padho</button>
  <button type="button" disabled={busy} onClick={()=>setCost(null)} data-testid={'hc-admin-book-ai-no-'+b.id}>Chhodo</button></span>;
 return <button type="button" className="hc-icon" disabled={busy} onClick={see} data-testid={'hc-admin-book-ai-'+b.id}>{busy?<Loader2 size={14} className="spin"/>:<Sparkles size={14}/>}AI se padho</button>;
}

function WholeRow({b,busy,act,d,onPage}){
 const note=wait(b),lost=b.reader==='machine'&&b.state==='failed'&&b.card&&!b.card.ok;
 return <li data-testid={'hc-admin-book-'+b.id}>
  <span><b>{b.title}</b> · <span data-testid={'hc-admin-book-state-'+b.id}>{stateOf(b)}</span>{b.pages?` · ${b.read_pages}/${b.pages} page`:''}
   {b.state==='published'&&<span data-testid={'hc-admin-book-result-'+b.id}> · {b.found} sawaal mile · {b.added} list mein{b.held?` · ${b.held} theek karne hain`:''}</span>}
   {b.state==='published'&&b.unread>0&&<span> · {b.unread} page nahi padhe gaye</span>}
   {note&&<small className="ch-muted hc-whole-note" data-testid={'hc-admin-book-message-'+b.id}>{note}</small>}</span>
  <span className="hc-admin-actions">{lost&&<AiButton b={b} d={d} onPage={onPage}/>}
   {b.state==='failed'&&!lost&&<button type="button" disabled={busy} onClick={()=>act(b,'retry')} data-testid={'hc-admin-book-retry-'+b.id}><RotateCw size={14}/>Dobara chalao</button>}
   {b.state!=='uploading'&&<HcRemoveButton d={d} kind="book" id={b.id} onPage={onPage}/>}</span>
  {b.card&&<HcCard c={b.card} id={b.id}/>}
  {b.whole_fix.length>0&&<ul className="hc-fix" data-testid={'hc-admin-book-fix-'+b.id}>{b.whole_fix.map(h=><HcFixRow key={`${h.page}-${h.number}`} b={b} h={h} d={d} onPage={onPage}/>)}</ul>}
 </li>;
}

function BookRow({b,busy,act,d,onPage}){
 if(b.whole)return <WholeRow b={b} busy={busy} act={act} d={d} onPage={onPage}/>;
 const open=b.chapters?{to:'/super-admin/chapters/'+b.id,label:b.state==='chapters_needed'?'Chapter mark karo':'Chapters'}:{to:'/super-admin/upload?book='+b.id,label:'Pages'};
 return <li data-testid={'hc-admin-book-'+b.id}>
  <span><b>{b.title}</b> · <span data-testid={'hc-admin-book-state-'+b.id}>{BOOK[b.state]||b.state}</span>{b.pages?` · ${b.read_pages}/${b.pages} page`:''} · {b.made} test bane{b.held?` · ${b.held} theek karne hain`:''}
   {b.state==='failed'&&b.message&&<small className="ch-muted" data-testid={'hc-admin-book-message-'+b.id}> · {b.message}</small>}</span>
  <span className="hc-admin-actions">{b.state!=='uploading'&&<Link to={open.to} data-testid={'hc-admin-book-open-'+b.id}>{open.label}</Link>}
   {b.ready>0&&<button type="button" disabled={busy} onClick={()=>act(b,'publish_ready')} data-testid={'hc-admin-book-make-'+b.id}><Plus size={14}/>Test banao ({b.ready})</button>}
   {b.state==='failed'&&<button type="button" disabled={busy} onClick={()=>act(b,'retry')} data-testid={'hc-admin-book-retry-'+b.id}><RotateCw size={14}/>Dobara chalao</button>}
   {b.made>0&&<HcAddAll d={d} b={b} onPage={onPage}/>}
   {b.state!=='uploading'&&<HcRemoveButton d={d} kind="book" id={b.id} onPage={onPage}/>}</span>
  {b.fix.length>0&&<ul className="hc-fix" data-testid={'hc-admin-book-fix-'+b.id}>{b.fix.map(m=><li key={m.id}><Link to={`/super-admin/fix/${b.id}/${m.id}`} data-testid={'hc-admin-fix-'+m.id}><Wrench size={13}/>{m.name}{m.issues?` (${m.issues})`:''}</Link></li>)}</ul>}
 </li>;
}

export function HcBooks({books,reload,d,onPage}){
 const [busy,setBusy]=useState(false);
 const working=books.some(b=>WORKING.includes(b.state));
 useEffect(()=>{if(!working)return undefined;const t=setInterval(reload,10000);return ()=>clearInterval(t);},[working,reload]);
 async function act(b,action){setBusy(true);try{await post(`/admin/books/${b.id}/control`,{revision:b.revision,action});toast.success(action==='retry'?'Phir se shuru. Jo pages padhe ja chuke hain woh rakhe gaye hain.':'Taiyaar tests ban rahe hain.');reload();}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 if(!books.length)return null;
 return <ul className="hc-admin-uploads" data-testid="hc-admin-books">{books.map(b=><BookRow key={b.id} b={b} busy={busy} act={act} d={d} onPage={onPage}/>)}</ul>;
}

export function MachineTests({d,subject,short,tests,onPage}){
 const [busy,setBusy]=useState('');
 async function add(id){setBusy(id);try{const r=await post(`/admin/high-chance/${HOME_EXAM}/${subject}/add-test`,{set_id:id,expected_revision:d.revision});toast.success(r.message);onPage(r);}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 return tests.length?<ul className="hc-admin-uploads" data-testid="hc-admin-tests">{tests.map(x=><li key={x.id} data-testid={'hc-admin-test-'+x.id}>
   <span><b>{x.title}</b>{x.book_series_title?` · ${x.book_series_title}`:''} · {SET[x.status]||x.status} · {x.count} sawaal{x.added?` · ${x.added} list mein`:''}</span>
   <span className="hc-admin-actions">{x.added<x.count&&<button type="button" disabled={!!busy} onClick={()=>add(x.id)} data-testid={'hc-admin-test-add-'+x.id}>{busy===x.id?<Loader2 size={14} className="spin"/>:<Plus size={14}/>}List mein jodo</button>}</span></li>)}</ul>
  :<p className="ch-muted" data-testid="hc-admin-tests-none">{short} ki PDF se koi test nahi bana. Poori PDF ke sawaal seedha list mein judte hain; test sirf purane PDF upload se bante the.</p>;
}
