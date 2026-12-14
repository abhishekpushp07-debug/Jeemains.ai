// Matched › Yaad: one card per question of the whole JEE Main database, read once by Claude Opus 5.5 (figures first in words).
// Per section: cards and reads; "Padhai chalao / Roko"; today's AI calls; the shift limits (38–51).
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Play,Square,RefreshCw} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import YaadCards from './YaadCards';
import {HAS_SHIFTS,PROFILE} from '../../../lib/examProfile';

function Section({s}){
 const pct=s.cards?Math.round(100*s.read/s.cards):0;
 return <li className="yaad-row" data-testid={'yaad-section-'+s.section.toLowerCase().replace(/\s+/g,'-')}>
  <span className="yaad-name">{s.section}</span><i className="yaad-bar"><b style={{width:pct+'%'}}/></i><span className="yaad-count">{s.read}/{s.cards}</span>
  <span className="ch-muted yaad-left" style={{gridColumn:'1 / -1',fontSize:12,marginTop:-4}} data-testid={'yaad-left-'+s.section.toLowerCase().replace(/\s+/g,'-')}>{s.reused?nl(`AITS se ${s.reused} · `):''}{s.left?`${s.left} baaki · ~${s.calls} AI calls`:'sab padhe'}</span></li>;
}

const day=iso=>new Date(iso+'T00:00:00Z').toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'UTC'});

function Cost({c}){
 if(!c)return null;
 if(!c.calls)return <p className="ch-muted" data-testid="yaad-cost">Padhne ko kuch baaki nahi.</p>;
 return <p className="ch-muted" data-testid="yaad-cost">Baaki: {c.left} card{c.figures?` (${c.figures} mein picture bhi)`:''} · ~{c.calls} AI calls sirf padhne ke ({nl('shift milaane ke calls alag')}, isi seema se) · Yaad ki roz ki seema {c.a_day} (aaj {c.today_left} bache) → <b data-testid="yaad-finish">{c.days?`lagbhag ${day(c.finish)} tak (${c.days} din aur)`:'aaj hi poora'}</b>{nl(", agar padhai chalti rahe. Shift matching ke calls bhi isi seema mein ginte hain. Din subah 5:30 baje badalta hai.")}</p>;
}

function Limits({d,onSaved}){
 const [low,setLow]=useState(d.limits.low),[high,setHigh]=useState(d.limits.high),[calls,setCalls]=useState(d.cost?.a_day||600);
 const save=async()=>{try{await put('/admin/matched/yaad/limits',{low:Number(low),high:Number(high),calls_a_day:Number(calls)});toast.success('Seema save hui.');onSaved();}catch(e){toast.error(e.message);}};
 return <div className="mt-row" data-testid="yaad-limits">{HAS_SHIFTS?nl('Har shift mein match'):'Har paper mein match'}: kam se kam <input type="number" min={1} max={PROFILE.paper} value={low} onChange={e=>setLow(e.target.value)} data-testid="yaad-limit-low" className="yaad-num"/>
  zyada se zyada <input type="number" min={1} max={PROFILE.paper} value={high} onChange={e=>setHigh(e.target.value)} data-testid="yaad-limit-high" className="yaad-num"/>
  · Yaad ke roz ke AI calls <input type="number" min={1} max={5000} value={calls} onChange={e=>setCalls(e.target.value)} data-testid="yaad-limit-calls" className="yaad-num"/>
  <button type="button" onClick={save} data-testid="yaad-limits-save">Save</button></div>;
}

export default function MatchedYaad(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api('/admin/matched/yaad').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();const t=setInterval(load,15000);return()=>clearInterval(t);},[load]);
 const [ask,setAsk]=useState('');
 const start=async()=>{setBusy(true);try{const r=await put('/admin/matched/yaad/switch',{on:true});if(r.need_confirm)setAsk(r.message);else{toast.success(r.message);await load();}}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 const run=async(path,body,method=put)=>{setBusy(true);try{const r=await method(path,body);toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(error&&!d)return <ErrorBox error={error} retry={load}/>;
 if(!d)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <section className="yaad" data-testid="matched-yaad">
  <div className="mt-row"><h2 className="ch-h2">Yaad · poore database ka ek card har sawaal</h2>
   <button type="button" className="ch-btn" disabled={busy||!!ask} onClick={()=>d.on?run('/admin/matched/yaad/switch',{on:false}):start()} data-testid="yaad-switch">{d.on?<><Square size={14}/>Roko</>:<><Play size={14}/>{d.reader==='db'?nl('Shift milan chalao'):'Padhai chalao'}</>}</button>
   <button type="button" disabled={busy} onClick={()=>run('/admin/matched/yaad/sync',{},post)} data-testid="yaad-sync"><RefreshCw size={14}/>Taaza karo</button></div>
  {ask&&<p className="mt-row" data-testid="yaad-switch-confirm">{ask}
   <button type="button" className="ch-btn" onClick={()=>{setAsk('');run('/admin/matched/yaad/switch',{on:true,confirm:true});}} data-testid="yaad-switch-yes">Haan, padho</button>
   <button type="button" onClick={()=>setAsk('')} data-testid="yaad-switch-no">Nahi</button></p>}
  <p className="ch-muted" data-testid="yaad-total">{d.read}/{d.cards} card padhe · {d.unread} baaki · {d.failed} ruke · padhne wala AI: {d.model}</p>
  {d.note&&<p className="mt-note" data-testid="yaad-note">{d.note}</p>}
  <ul className="yaad-list">{d.sections.map(s=><Section key={s.section} s={s}/>)}</ul>
  <Cost c={d.cost}/>
  <p className="ch-muted" data-testid="yaad-today">Aaj ke AI calls: {d.today.calls} (Opus {d.today.opus} · figure {d.today.figure} · doosra checker {d.today.second}) · Matched ki roz ki seema ke andar.
   {d.read>0?` Ab tak ~${(d.today.calls/Math.max(1,d.read)).toFixed(1)} call/card aaj.`:''}</p>
  <p className="ch-muted" data-testid="yaad-reals">Asli sawaal: {Object.entries(d.reals||{}).map(([k,n])=>`${k} ${n}`).join(' · ')||'abhi koi nahi'}</p>
  <Limits key={d.limits.low+'-'+d.limits.high+'-'+(d.cost?.a_day||'')} d={d} onSaved={load}/>
  <YaadCards/>
 </section>;
}
