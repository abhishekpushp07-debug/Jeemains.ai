// Matched › Yaad: one card per question of the whole JEE Main database, read once by Claude Opus 5.5 (figures first in words).
// Per section: cards and reads; "Padhai chalao / Roko"; today's AI calls; the shift limits (38–51).
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Play,Square,RefreshCw} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

function Section({s}){
 const pct=s.cards?Math.round(100*s.read/s.cards):0;
 return <li className="yaad-row" data-testid={'yaad-section-'+s.section.toLowerCase().replace(/\s+/g,'-')}>
  <span className="yaad-name">{s.section}</span><i className="yaad-bar"><b style={{width:pct+'%'}}/></i><span className="yaad-count">{s.read}/{s.cards}</span></li>;
}

function Limits({d,onSaved}){
 const [low,setLow]=useState(d.limits.low),[high,setHigh]=useState(d.limits.high);
 const save=async()=>{try{await put('/admin/matched/yaad/limits',{low:Number(low),high:Number(high)});toast.success('Seema save hui.');onSaved();}catch(e){toast.error(e.message);}};
 return <div className="mt-row" data-testid="yaad-limits">Har shift mein match: kam se kam <input type="number" min={1} max={75} value={low} onChange={e=>setLow(e.target.value)} data-testid="yaad-limit-low" className="yaad-num"/>
  zyada se zyada <input type="number" min={1} max={75} value={high} onChange={e=>setHigh(e.target.value)} data-testid="yaad-limit-high" className="yaad-num"/>
  <button type="button" onClick={save} data-testid="yaad-limits-save">Save</button></div>;
}

export default function MatchedYaad(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api('/admin/matched/yaad').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();const t=setInterval(load,15000);return()=>clearInterval(t);},[load]);
 const run=async(path,body,method=put)=>{setBusy(true);try{const r=await method(path,body);toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(error&&!d)return <ErrorBox error={error} retry={load}/>;
 if(!d)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <section className="yaad" data-testid="matched-yaad">
  <div className="mt-row"><h2 className="ch-h2">Yaad · poore database ka ek card har sawaal</h2>
   <button type="button" className="ch-btn" disabled={busy} onClick={()=>run('/admin/matched/yaad/switch',{on:!d.on})} data-testid="yaad-switch">{d.on?<><Square size={14}/>Roko</>:<><Play size={14}/>Padhai chalao</>}</button>
   <button type="button" disabled={busy} onClick={()=>run('/admin/matched/yaad/sync',{},post)} data-testid="yaad-sync"><RefreshCw size={14}/>Taaza karo</button></div>
  <p className="ch-muted" data-testid="yaad-total">{d.read}/{d.cards} card padhe · {d.unread} baaki · {d.failed} ruke · padhne wala AI: {d.model}</p>
  {d.note&&<p className="mt-note" data-testid="yaad-note">{d.note}</p>}
  <ul className="yaad-list">{d.sections.map(s=><Section key={s.section} s={s}/>)}</ul>
  <p className="ch-muted" data-testid="yaad-today">Aaj ke AI calls: {d.today.calls} (Opus {d.today.opus} · figure {d.today.figure} · doosra checker {d.today.second}) · Matched ki roz ki seema ke andar.
   {d.read>0?` Ab tak ~${(d.today.calls/Math.max(1,d.read)).toFixed(1)} call/card aaj.`:''}</p>
  <p className="ch-muted" data-testid="yaad-reals">Asli sawaal: {Object.entries(d.reals||{}).map(([k,n])=>`${k} ${n}`).join(' · ')||'abhi koi nahi'}</p>
  <Limits key={d.limits.low+'-'+d.limits.high} d={d} onSaved={load}/>
 </section>;
}
