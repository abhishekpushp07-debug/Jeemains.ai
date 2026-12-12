// Matched › Jaanch: every pair of the count with its %, filters, Pass / Hatao, "X% se upar sab pass", and "Khud jodo" for a real question without a pair.
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Check,Eye,Loader2,RotateCcw,X} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {BY,STATE} from './MatchedPairs';
import PairView from './PairView';
import {HAS_SHIFTS,HOME_SUBJECTS} from '../../../lib/examProfile';

const STATUS=[['','Sab jodiyan'],['open','Khuli'],['passed','Pass'],['removed','Hatayi']];
const SUBJECTS=['',...HOME_SUBJECTS];
const num=(v,max)=>{const n=v.replace(/\D/g,'').slice(0,3);return n&&+n>max?String(max):n;};

function Filters({f,set,papers}){
 return <div className="mt-filters" data-testid="review-filters">
  <select value={f.mock} onChange={e=>set('mock',e.target.value)} data-testid="review-filter-mock"><option value="">Sab mocks</option>{Array.from({length:50},(_,i)=><option key={i} value={i+1}>Mock {i+1}</option>)}</select>
  <select value={f.paper} onChange={e=>set('paper',e.target.value)} data-testid="review-filter-shift"><option value="">{HAS_SHIFTS?nl('Sab shifts'):'Sab papers'}</option>{papers.map(p=><option key={p.set_id} value={p.set_id}>{p.shift} · {p.origin==='nta'?'NTA':'Memory'}</option>)}</select>
  <select value={f.subject} onChange={e=>set('subject',e.target.value)} data-testid="review-filter-subject">{SUBJECTS.map(s=><option key={s} value={s}>{s||'Sab subjects'}</option>)}</select>
  <label className="mt-range">%<input inputMode="numeric" value={f.lo} onChange={e=>set('lo',num(e.target.value,100))} aria-label="Kam se kam %" data-testid="review-filter-lo"/>se<input inputMode="numeric" value={f.hi} onChange={e=>set('hi',num(e.target.value,100))} aria-label="Zyada se zyada %" data-testid="review-filter-hi"/></label>
  <select value={f.status} onChange={e=>set('status',e.target.value)} disabled={f.unpaired} data-testid="review-filter-status">{STATUS.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select>
  <label className="mt-check"><input type="checkbox" checked={f.unpaired} onChange={e=>set('unpaired',e.target.checked)} data-testid="review-filter-unpaired"/>Bina jodi wale real sawaal</label>
 </div>;
}

function Row({r,act,see,busy}){
 const id=r.card+'-'+r.real;
 return <li className="mt-review" data-testid={'review-row-'+id}><span className="mt-review-name">{r.name}</span>
  <span className="mt-review-tags"><span className={'mt-badge by-'+r.by}>{BY[r.by]}</span><span className={'mt-badge s-'+r.status.toLowerCase()} data-testid={'review-status-'+id}>{STATE[r.status]}</span>
   {r.before&&<span className="mt-badge s-stored" data-testid={'review-before-'+id}>pehle se manzoor</span>}{r.agree&&<span className={'mt-badge s-'+r.agree.toLowerCase()}>{r.agree==='CONFIRMED'?'dono AI sehmat':'do AI alag'}</span>}</span>
  <span className="mt-row">{r.status==='REMOVED'?<button type="button" className="ch-btn ghost" disabled={busy} onClick={()=>act(r,'SUGGESTED')} data-testid={'review-reopen-'+id}><RotateCcw size={14}/>Wapas kholo</button>:<>
   {r.status!=='CONFIRMED'&&<button type="button" className="ch-btn" disabled={busy} onClick={()=>act(r,'CONFIRMED')} data-testid={'review-pass-'+id}><Check size={14}/>Pass</button>}
   <button type="button" className="ch-btn ghost" disabled={busy} onClick={()=>act(r,'REMOVED')} data-testid={'review-remove-'+id}><X size={14}/>Hatao</button></>}
   <button type="button" className="ch-btn ghost" onClick={()=>see(r)} data-testid={'review-see-'+id}><Eye size={14}/>Dekho</button></span></li>;
}

function Unpaired({r,done}){
 const [v,setV]=useState(''),[busy,setBusy]=useState(false);
 const go=async()=>{setBusy(true);try{const x=await post('/admin/matched/review/hand',{real:r.real,aits_id:v.trim()});toast.success(x.message);setV('');done();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <li className="mt-review" data-testid={'review-unpaired-'+r.real}><span className="mt-review-name">{r.shift} · Q{r.number} · {r.subject}</span>
  <span className="mt-row"><input className="mt-hand" value={v} onChange={e=>setV(e.target.value.toUpperCase())} placeholder={nl("AITS-M07-Q23")} aria-label={nl("AITS ID")} data-testid={'review-hand-input-'+r.real}/>
   <button type="button" className="ch-btn" disabled={busy||v.trim().length<5} onClick={go} data-testid={'review-hand-'+r.real}>{busy?<Loader2 size={14} className="spin"/>:null}Khud jodo</button></span></li>;
}

function Bulk({f,done}){
 const [x,setX]=useState('60'),[sure,setSure]=useState(false),[busy,setBusy]=useState(false);
 const lo=Math.max(+x||60,+f.lo||0),hi=f.hi===''?100:Math.max(20,+f.hi);
 const go=async()=>{setBusy(true);try{const r=await post('/admin/matched/review/pass-above',{min:lo,hi,mock:f.mock?+f.mock:null,paper:f.paper,subject:f.subject});toast.success(r.message);done();}catch(e){toast.error(e.message);}finally{setBusy(false);setSure(false);}};
 return <div className="mt-row mt-bulk" data-testid="review-bulk"><input inputMode="numeric" value={x} onChange={e=>{setX(num(e.target.value,100));setSure(false);}} aria-label="Pass ka %" data-testid="review-bulk-pct"/>
  {!sure?<button type="button" className="ch-btn ghost" disabled={!x||+x<20} onClick={()=>setSure(true)} data-testid="review-bulk-start">{x||'—'}% se upar sab pass</button>
   :<><span className="ch-muted" data-testid="review-bulk-say">Filter ke andar {lo}%{hi<100?` se ${hi}%`:' ya upar'} ki saari khuli jodiyan pass hongi.</span><button type="button" className="ch-btn" disabled={busy} onClick={go} data-testid="review-bulk-confirm">Haan, pass karo</button><button type="button" className="ch-btn ghost" onClick={()=>setSure(false)} data-testid="review-bulk-cancel">Chhodo</button></>}</div>;
}

export default function MatchedReview(){
 const [f,setF]=useState({mock:'',paper:'',subject:'',lo:'',hi:'',status:'',unpaired:false}),[page,setPage]=useState(1),[d,setD]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0),[busy,setBusy]=useState(false),[open,setOpen]=useState(null);
 const set=(k,v)=>{setF(x=>({...x,[k]:v}));setPage(1);};
 const reload=useCallback(()=>setTick(t=>t+1),[]);
 useEffect(()=>{let live=true;const t=setTimeout(()=>{const p=new URLSearchParams({page});Object.entries(f).forEach(([k,v])=>{if(v!==''&&v!==false)p.set(k,v);});
  api('/admin/matched/review?'+p).then(x=>{if(live){setD({...x,unpaired:f.unpaired});setError('');}}).catch(e=>{if(live)setError(e.message);});},250);return()=>{live=false;clearTimeout(t);};},[f,page,tick]);
 const act=async(r,status)=>{setBusy(true);try{await post('/admin/matched/review/decide',{card:r.card,real:r.real,status,expected_revision:r.pair?r.revision:null});toast.success(status==='CONFIRMED'?'Pass':status==='REMOVED'?'Hata di':'Wapas khuli');reload();}catch(e){toast.error(e.message);reload();}finally{setBusy(false);}};
 return <div data-testid="matched-review"><p className="ch-muted">{nl('Ginti mein aayi har jodi, sabse zyada % pehle. "Hatao" ki hui jodi kahin nahi gini jaati, tags se bhi nahi. Bina jodi wale real sawaal par AITS ID likh kar "Khud jodo": AI use ek baar jaanchta hai.')}</p>
  <Filters f={f} set={set} papers={d?.papers||[]}/>{!f.unpaired&&!['removed','passed'].includes(f.status)&&<Bulk f={f} done={reload}/>}<ErrorBox error={error}/>
  {!d||d.unpaired!==f.unpaired?<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>:<>
   <p className="ch-muted" data-testid="review-total">{d.total} {d.unpaired?'real sawaal bina jodi':'jodiyan'}</p>
   <ul className="mt-list" data-testid="review-list">{d.items.map(r=>d.unpaired?<Unpaired key={r.real} r={r} done={reload}/>:<Row key={r.card+r.real} r={r} act={act} see={setOpen} busy={busy}/>)}</ul>
   <div className="mt-row"><button type="button" className="ch-btn ghost" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid="review-prev">Pichhe</button><span className="ch-muted">Page {page}</span>
    <button type="button" className="ch-btn ghost" disabled={page*d.page_size>=d.total} onClick={()=>setPage(p=>p+1)} data-testid="review-next">Aage</button></div></>}
  {open&&<PairView card={open.card} real={open.real} onClose={()=>setOpen(null)}/>}
 </div>;
}
