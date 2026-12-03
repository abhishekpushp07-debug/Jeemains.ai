// Super Admin › High chance, one subject: its own PDF goes to the main upload machine (read + cut as usual); the private tests it makes list here.
import React,{useEffect,useRef,useState} from 'react';
import {Loader2,Plus,RotateCw,Upload,Wrench} from 'lucide-react';
import {Link} from 'react-router-dom';
import {toast} from 'sonner';
import {post} from '../../lib/api';
import {sendBook} from '../master/uploadBook';
import {HcAddAll,HcRemoveButton} from './HcRemove';

const KINDS=[['chapters','Chapter-wise PDF','har chapter alag test banega'],['mocks','Mock-wise PDF','PDF mock ke hisaab se kategi']];
const BOOK={uploading:'Bhej rahe hain',received:'Line mein',reading:'Padh rahi hai',chapters_needed:'Chapter ke page mark karo',matching:'Kaat rahi hai',
 attention_needed:'Kuch sawaal theek karne hain',ready:'Taiyaar',published:'Test ban gaye',failed:'Ruk gaya'};
const WORKING=['received','reading','matching'];
const SET={draft:'Draft',published:'Private',scheduled:'Private'};

export function HcUpload({subject,short,onDone}){
 const ref=useRef(null),stopped=useRef(false),[kind,setKind]=useState('chapters'),[busy,setBusy]=useState(false),[msg,setMsg]=useState('');
 useEffect(()=>()=>{stopped.current=true;},[]);
 async function send(f){
  if(!f)return;setBusy(true);stopped.current=false;
  try{await sendBook({file:f,title:f.name.replace(/\.pdf$/i,'').slice(0,160)||'High Chance PDF',sectionId:'jee-main:'+kind,highChance:subject,stopped,onProgress:(m,p)=>setMsg(`${m}${p?` · ${Math.round(p*100)}%`:''}`)});
   toast.success('PDF machine mein pahunch gayi. Ab woh padh kar har sawaal kaategi.');setMsg('');onDone();}
  catch(e){toast.error(e.message,{duration:12000});setMsg(e.message);}
  finally{setBusy(false);if(ref.current)ref.current.value='';}
 }
 return <div className="hc-machine" data-testid="hc-admin-machine">
  <p className="ch-muted">{short} ki PDF yahin daaliye. Wahi main upload machine use padhegi aur har sawaal kaategi. Bana hua test sirf High Chance ka rahega, students ko kahin nahi dikhega.</p>
  <div className="hc-kind" role="group" aria-label="PDF ka tareeka">{KINDS.map(([k,label,hint])=><button key={k} type="button" aria-pressed={kind===k} disabled={busy} onClick={()=>setKind(k)} data-testid={'hc-admin-kind-'+k}><b>{label}</b><small>{hint}</small></button>)}</div>
  <label className={'ch-btn'+(busy?' is-busy':'')} data-testid="hc-admin-upload-pick">{busy?<Loader2 size={16} className="spin"/>:<Upload size={16}/>}PDF upload karo
   <input ref={ref} type="file" accept="application/pdf,.pdf" hidden disabled={busy} onChange={e=>send(e.target.files?.[0])} data-testid="hc-admin-upload-file"/></label>
  {msg&&<small className="ch-muted" data-testid="hc-admin-upload-progress">{msg}</small>}
 </div>;
}

function BookRow({b,busy,act,d,onPage}){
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
 async function add(id){setBusy(id);try{const r=await post(`/admin/high-chance/jee-main/${subject}/add-test`,{set_id:id,expected_revision:d.revision});toast.success(r.message);onPage(r);}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 return tests.length?<ul className="hc-admin-uploads" data-testid="hc-admin-tests">{tests.map(x=><li key={x.id} data-testid={'hc-admin-test-'+x.id}>
   <span><b>{x.title}</b>{x.book_series_title?` · ${x.book_series_title}`:''} · {SET[x.status]||x.status} · {x.count} sawaal{x.added?` · ${x.added} list mein`:''}</span>
   <span className="hc-admin-actions">{x.added<x.count&&<button type="button" disabled={!!busy} onClick={()=>add(x.id)} data-testid={'hc-admin-test-add-'+x.id}>{busy===x.id?<Loader2 size={14} className="spin"/>:<Plus size={14}/>}List mein jodo</button>}</span></li>)}</ul>
  :<p className="ch-muted" data-testid="hc-admin-tests-none">{short} ki PDF ka koi test abhi nahi bana. Upar PDF upload kijiye.</p>;
}
