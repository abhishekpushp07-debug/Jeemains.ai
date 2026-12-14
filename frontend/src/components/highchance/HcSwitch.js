// Super Admin › High chance: the chapter-wise switch, three states (Off as it starts / only the owner's test account / all students),
// and how many PDF pages AI may read in a day for High Chance.
import {PROFILE} from '../../lib/examProfile';
import React,{useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {put} from '../../lib/api';
import {HOME_EXAM} from '../../lib/exams';

const STATES=[['off','Off'],['test','Sirf test account'],['all','Sab students']];

function AiPages({d,onPage}){
 const a=d.ai_pages||{limit:600,today:0,most:5000};
 const [n,setN]=useState(String(a.limit)),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);
  try{const r=await put('/admin/high-chance/'+HOME_EXAM+'/ai-pages',{pages:Number(n),expected_revision:d.revision});toast.success(r.message,{duration:8000});onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 const ok=/^\d+$/.test(n)&&Number(n)>=1&&Number(n)<=a.most;
 return <div className="hc-ai-pages" data-testid="hc-ai-pages">
  <div><b>AI se PDF padhna</b><small data-testid="hc-ai-pages-today">Aaj {a.today} / {a.limit} page padhe. Students ke AI solution isse alag hain.</small></div>
  <span><input type="number" min={1} max={a.most} value={n} onChange={e=>setN(e.target.value)} aria-label="Roz kitne page" data-testid="hc-ai-pages-input"/> page roz
   <button type="button" disabled={busy||!ok||Number(n)===a.limit} onClick={save} data-testid="hc-ai-pages-save">{busy&&<Loader2 size={14} className="spin"/>}Save</button></span>
 </div>;
}

export function HcSwitch({d,onPage}){
 const [busy,setBusy]=useState(''),now=d.chapterwise||'off';
 async function pick(k){if(k===now)return;setBusy(k);
  try{const r=await put('/admin/high-chance/'+HOME_EXAM+'/chapterwise',{state:k,expected_revision:d.revision});toast.success(r.message,{duration:8000});onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 return <section className="ch-card hc-switch" data-testid="hc-switch-chapterwise">
  <div><b>Chapter-wise</b>{PROFILE.paper>100?<small>Test account = Students mein "Test account" aur "Aage ke All India series" wala phone. Yahi switch students ke Chapter-wise, coverage aur "Mere mocks" kholta hai; Random mocks hamesha jaise hain.</small>
   :<small>Test account = Students mein "Test account" aur "Aage ke AITS" wala phone. Yahi switch students ke Chapter-wise, coverage aur "Mere mocks" kholta hai; Random mocks hamesha jaise hain.</small>}</div>
  <div className="hc-seg" role="radiogroup" aria-label="Chapter-wise">{STATES.map(([k,l])=><button key={k} type="button" role="radio" aria-checked={now===k}
   className={now===k?'is-on':''} disabled={!!busy} onClick={()=>pick(k)} data-testid={'hc-switch-chapterwise-'+k}>{busy===k&&<Loader2 size={14} className="spin"/>}{l}</button>)}</div>
  <AiPages key={d.ai_pages?.limit} d={d} onPage={onPage}/>
 </section>;
}
