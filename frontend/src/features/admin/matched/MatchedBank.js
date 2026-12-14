// Matched › Poora database: every counted shift with "Pakki jaanch" (five marks), and one shift's questions with their nearest
// database matches (rung, score, source, the AI's reason). "Hatao / Wapas lo" on a match; "Publish" when all five are green.
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Check,X,Loader2,ArrowLeft} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import BankRemoved from './BankRemoved';

export function Marks({checks}){
 return <ul className="bank-marks" data-testid="bank-checks">{checks.map(c=><li key={c.key} className={c.ok?'ok':'bad'} data-testid={'bank-check-'+c.key}>{c.ok?<Check size={14}/>:<X size={14}/>}{c.text}</li>)}</ul>;
}

function Row({x,remove}){
 const m=x.nearest[0];
 return <li className={'bank-q'+(x.chosen?' is-chosen':'')} data-testid={'bank-row-'+x.number}>
  <span className="bank-no">Q{x.number}</span>
  <div className="bank-main">{m?<><b>{m.name}</b> · {m.score}% · {m.sources[0]}{m.by==='tags'?' · tags se':''}{m.why?<small> · {m.why}</small>:null}
   {x.nearest.length>1&&<small className="bank-more"> + {x.nearest.slice(1).map(n=>n.name).join(', ')}</small>}</>:<span className="ch-muted">{x.all_removed?'Is sawaal ke saare match aapne hataye':x.stage==='done'?'Koi paas wala sawaal nahi':x.stage==='failed'?'Ruka hua (AI jawab nahi de saka)':'Jaanch chal rahi hai ('+x.stage+')'}</span>}
   {(x.removed||[]).map(r=><small key={r.card} className="bank-more" data-testid={'bank-removed-'+x.number+'-'+r.card}> · hataya: {r.name} <button type="button" onClick={()=>remove(x,r,false)} data-testid={'bank-restore-'+x.number+'-'+r.card}>Wapas lo</button></small>)}</div>
  {m&&<button type="button" onClick={()=>remove(x,m,true)} data-testid={'bank-remove-'+x.number}>Hatao</button>}
  {x.all_removed?<button type="button" onClick={()=>remove(x,{card:'*'},false)} data-testid={'bank-restore-all-'+x.number}>Saare wapas lo</button>
   :(x.nearest.length>1&&<button type="button" onClick={()=>remove(x,{card:'*'},true)} data-testid={'bank-remove-all-'+x.number}>Saare hatao</button>)}
 </li>;
}

function Shift({id,back}){
 const [v,setV]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api('/admin/matched/bank/'+id).then(x=>{setV(x);setError('');}).catch(e=>setError(e.message)),[id]);
 useEffect(()=>{load();},[load]);
 const act=async(path,body)=>{setBusy(true);try{const r=await post(path,body);toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(error&&!v)return <ErrorBox error={error} retry={load}/>;
 if(!v)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <section data-testid="bank-shift">
  <button type="button" className="mt-back" onClick={back} data-testid="bank-back"><ArrowLeft size={14}/>{nl("Saari shifts")}</button>
  <h2 className="ch-h2">{v.title} · {v.matched} match</h2>
  <Marks checks={v.checks}/>
  {v.red&&<p className="mt-note bank-red" data-testid="bank-red">Laal: {v.filled.F} match sirf Same chapter ke. Publish ke liye aapki haan chahiye.</p>}
  <div className="mt-row"><button type="button" className="ch-btn" disabled={busy||(!v.green&&!(v.red&&v.checks.filter(c=>!c.ok).every(c=>c.key==='rung')))}
   onClick={()=>act(`/admin/matched/bank/${id}/publish`,{red_ok:v.red})} data-testid="bank-publish">{v.red?'Laal ke saath publish':'Publish'}</button>
   {v.stuck>0&&v.checks.filter(c=>!c.ok).every(c=>c.key==='read')&&<button type="button" disabled={busy} onClick={()=>act(`/admin/matched/bank/${id}/publish`,{red_ok:false,skip_stuck:true})} data-testid="bank-publish-skip">Ruke sawaal ({v.stuck}) chhod kar bhejo</button>}
   {v.more_firm>0&&<span className="ch-muted">{v.more_firm} aur bhi pakke the (seema {v.limits.high})</span>}</div>
  <div className="mt-row" style={{margin:'8px 0 12px'}}><button type="button" disabled={busy} onClick={()=>act(`/admin/matched/bank/${id}/hide`,{on:!v.student_hidden})} data-testid="bank-hide">{v.student_hidden?'Paper students ko wapas do':'Poora paper students se hatao'}</button>
   <button type="button" disabled={busy} onClick={()=>act(`/admin/matched/bank/${id}/one-ai`,{on:!v.one_ai})} data-testid="bank-one-ai">{v.one_ai?'Dono AI se jaancho':'Sirf ek AI se bhejo'}</button>
   {v.student_hidden&&<span className="mt-badge" data-testid="bank-hidden-badge">Students se hataya hua</span>}</div>
  <ul className="bank-rows">{v.rows.map(x=><Row key={x.real} x={x} remove={(x2,m,on)=>act(`/admin/matched/bank/${id}/remove`,{real:x2.real,card:m.card,on})}/>)}</ul>
 </section>;
}

function Auto({on,reload}){
 const flip=async()=>{try{const r=await put('/admin/matched/bank/auto',{on:!on});toast.success(r.message);reload();}catch(e){toast.error(e.message);}};
 return <div className="ch-card mt-row" data-testid="bank-auto"><b>Naya Matched students ko:</b> <span data-testid="bank-auto-state">{on?'On':'Off'}</span>
  <button type="button" className="ch-btn" onClick={flip} data-testid="bank-auto-switch">{on?'Off karo':'On karo'}</button>
  <span className="ch-muted" style={{flexBasis:'100%'}}>{on?nl('Jo shift paanchon jaanch paas karti hai, woh apne aap students tak jaati hai. Jaanch fail ho to pehle wala hi dikhta hai.'):nl('Off: kuch bhi naya apne aap students tak nahi jaata. Aap har shift khud Publish kar sakte hain.')}</span></div>;
}

export default function MatchedBank(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null),[log,setLog]=useState(false);
 const load=useCallback(()=>api('/admin/matched/bank').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 if(open)return <Shift id={open} back={()=>{setOpen(null);load();}}/>;
 if(log)return <BankRemoved back={()=>{setLog(false);load();}}/>;
 if(error&&!d)return <ErrorBox error={error} retry={load}/>;
 if(!d)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <section data-testid="matched-bank"><h2 className="ch-h2">Matched · poore database se</h2>
  <Auto on={d.auto} reload={load}/>
  <div className="mt-row" style={{margin:'0 0 10px'}}><button type="button" onClick={()=>setLog(true)} data-testid="bank-removed-open">Hataye hue dekho</button></div>
  {!d.shifts.length&&<p className="ch-muted" data-testid="bank-empty">Abhi koi asli paper ginti mein nahi (Real papers mein On kijiye).</p>}
  <ul className="mt-list">{d.shifts.map(s=><li key={s.set_id} className="ch-card" data-testid={'bank-shift-'+s.set_id}>
   <div className="mt-row"><b>{s.title}</b><span className="mt-badge">{s.read}/{s.asked} padhe · {s.checked}/{s.asked} jaanche</span>
    <span className={'mt-badge '+(s.green?'s-ready':'')}>{s.green?'Pakki jaanch hari':'Jaanch baaki'}</span>
    {s.published&&<span className="mt-badge s-ready">{s.engine==='bank'?'Published (poora database)':'Published'}</span>}
    {s.student_hidden&&<span className="mt-badge">Students se hataya hua</span>}
    <button type="button" onClick={()=>setOpen(s.set_id)} data-testid={'bank-open-'+s.set_id}>{s.matched} match dekho</button>
    {d.auto&&s.auto_note&&<span className="ch-muted" style={{flexBasis:'100%',fontSize:12.5}} data-testid={'bank-auto-note-'+s.set_id}>Apne aap nahi gaya: {s.auto_note}</span>}</div></li>)}</ul>
 </section>;
}
