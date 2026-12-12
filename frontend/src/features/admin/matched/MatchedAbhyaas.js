// Matched › Abhyaas: the owner picks a published JEE Main shift and it is matched against Yaad as if held today (the shift's own cards,
// book copies included, left out). The AI calls are shown before it starts. Kept apart: no Publish, never shown to students or the app.
// Each run: the five checks, the nearest matches per question, the time taken and the AI calls used; "Abhyaas hatao / Wapas lo".
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Play,Square,ArrowLeft,EyeOff,Eye} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {Marks} from './MatchedBank';

const took=s=>s==null?'—':s<60?`${s} sec`:`${Math.round(s/60)} min`;
const STATUS={running:'Chal raha hai',done:'Poora',stopped:'Roka gaya'};
const wait=<p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;

function Plan({id,active,onStarted}){
 const [p,setP]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 useEffect(()=>{setP(null);setError('');if(id){api('/admin/matched/abhyaas/plan/'+id).then(setP).catch(e=>setError(e.message));}},[id]);
 if(!id)return null;
 if(error)return <p className="mt-note" data-testid="abhyaas-plan-error">{error}</p>;
 if(!p)return wait;
 const ready=p.questions>0&&p.ready===p.questions;
 const start=async()=>{setBusy(true);try{const r=await post(`/admin/matched/abhyaas/${id}/start`,{});toast.success(r.message);onStarted();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <div className="ch-card" data-testid="abhyaas-plan">
  <p>{p.questions} sawaal · inke {p.left_out} Yaad card bahar rahenge · {p.reads} card padhne baaki · <b data-testid="abhyaas-calls">lagbhag {p.low}–{p.high} AI calls</b> {nl("(Yaad ki roz ki seema ke andar, AITS pehle)")}</p>
  {!ready&&<p className="mt-note" data-testid="abhyaas-not-ready">Yaad mein is shift ke {p.questions-p.ready} sawaal abhi nahi. Pehle Yaad mein "Taaza karo" dabaiye.</p>}
  <div className="mt-row"><button type="button" className="ch-btn" disabled={busy||!ready||!!active} onClick={start} data-testid="abhyaas-start"><Play size={14}/>Abhyaas chalao</button>
   {active&&<span className="ch-muted" data-testid="abhyaas-busy">Ek Abhyaas chal raha hai; naya uske baad.</span>}</div>
 </div>;
}

function RunRow({r,open,act}){
 return <li className="ch-card" data-testid={'abhyaas-run-'+r.id}>
  <div className="mt-row"><b>{r.title}</b>
   <span className={'mt-badge '+(r.status==='done'?'s-ready':'')} data-testid={'abhyaas-status-'+r.id}>{STATUS[r.status]||r.status}</span>
   <span className="ch-muted" data-testid={'abhyaas-cost-'+r.id}>{r.calls} AI calls · {took(r.seconds)}</span>
   {r.hidden&&<span className="mt-badge">Chhupa hua</span>}
   <button type="button" onClick={()=>open(r.id)} data-testid={'abhyaas-open-'+r.id}>Dekho</button>
   {r.status==='running'
    ?<button type="button" onClick={()=>act(`/admin/matched/abhyaas/run/${r.id}/stop`,{},post)} data-testid={'abhyaas-stop-'+r.id}><Square size={13}/>Roko</button>
    :<button type="button" onClick={()=>act(`/admin/matched/abhyaas/run/${r.id}/hidden`,{hidden:!r.hidden},put)} data-testid={'abhyaas-hide-'+r.id}>{r.hidden?<><Eye size={13}/>Wapas lo</>:<><EyeOff size={13}/>Abhyaas hatao</>}</button>}
  </div>
  {r.note&&<p className="mt-note" data-testid={'abhyaas-note-'+r.id}>{r.note}</p>}
 </li>;
}

function Question({x}){
 return <li className={'bank-q'+(x.chosen?' is-chosen':'')} data-testid={'abhyaas-row-'+x.number}>
  <span className="bank-no">Q{x.number}</span>
  <div className="bank-main">{x.nearest.length
   ?<ol className="abh-near">{x.nearest.map(m=><li key={m.card}><b>{m.name}</b> · {m.score}% · {m.sources[0]}{m.by==='tags'?' · tags se':''}</li>)}</ol>
   :<span className="ch-muted">{x.stage==='done'?'Koi paas wala sawaal nahi':'Jaanch chal rahi hai ('+x.stage+')'}</span>}</div>
 </li>;
}

function Result({id,back}){
 const [v,setV]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api('/admin/matched/abhyaas/run/'+id).then(x=>{setV(x);setError('');}).catch(e=>setError(e.message)),[id]);
 useEffect(()=>{load();},[load]);
 const running=v?.status==='running';
 useEffect(()=>{if(!running){return undefined;}const t=setInterval(load,15000);return()=>clearInterval(t);},[running,load]);
 if(error&&!v)return <ErrorBox error={error} retry={load}/>;
 if(!v)return wait;
 return <section data-testid="abhyaas-result">
  <button type="button" className="mt-back" onClick={back} data-testid="abhyaas-back"><ArrowLeft size={14}/>Saare Abhyaas</button>
  <h2 className="ch-h2">Abhyaas · {v.title} · {v.matched} match</h2>
  <p className="ch-muted" data-testid="abhyaas-summary">{STATUS[v.status]||v.status} · {v.checked}/{v.asked} jaanche · {v.calls} AI calls · {took(v.seconds)} · aaj ke Yaad se, is shift ke apne {v.plan.left_out} card bahar · Publish nahi hota, students ko nahi dikhta</p>
  <Marks checks={v.checks}/>
  <ul className="bank-rows">{v.rows.map(x=><Question key={x.real} x={x}/>)}</ul>
 </section>;
}

export default function MatchedAbhyaas(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[pick,setPick]=useState(''),[open,setOpen]=useState(null),[all,setAll]=useState(false);
 const load=useCallback(()=>api('/admin/matched/abhyaas').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();const t=setInterval(load,10000);return()=>clearInterval(t);},[load]);
 const act=async(path,body,method)=>{try{const r=await method(path,body);toast.success(r.message);await load();}catch(e){toast.error(e.message);}};
 if(open)return <Result id={open} back={()=>{setOpen(null);load();}}/>;
 if(error&&!d)return <ErrorBox error={error} retry={load}/>;
 if(!d)return wait;
 const runs=d.runs.filter(r=>all||!r.hidden);
 return <section data-testid="matched-abhyaas">
  <h2 className="ch-h2">{nl("Abhyaas · ek published shift, aaj ke Yaad se")}</h2>
  <p className="ch-muted">{nl("Shift ke apne sawaal (aur unki book copies) bahar rehte hain. Sirf aapke liye: Publish nahi, students aur app mein kabhi nahi.")}</p>
  <select className="abh-pick" value={pick} onChange={e=>setPick(e.target.value)} data-testid="abhyaas-shift-select">
   <option value="">{nl("Shift chuniye…")}</option>{d.shifts.map(s=><option key={s.set_id} value={s.set_id}>{s.title} ({s.questions})</option>)}</select>
  <Plan id={pick} active={d.active} onStarted={load}/>
  <div className="mt-row"><h3 className="ch-h2">Abhyaas runs</h3>
   <label className="ch-muted"><input type="checkbox" checked={all} onChange={e=>setAll(e.target.checked)} data-testid="abhyaas-show-hidden"/> Chhupe hue bhi dikhao</label></div>
  {!runs.length&&<p className="ch-muted" data-testid="abhyaas-empty">Abhi koi Abhyaas nahi.</p>}
  <ul className="mt-list" data-testid="abhyaas-runs">{runs.map(r=><RunRow key={r.id} r={r} open={setOpen} act={act}/>)}</ul>
 </section>;
}
