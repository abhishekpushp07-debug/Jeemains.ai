// Matched › Settings: the bar and the aim per mock (and its floor), the AI switches and its own daily allowance.
import {nl,PROFILE} from '../../../lib/examProfile';
import React,{useState} from 'react';
import {Loader2,Play,Save} from 'lucide-react';
import {toast} from 'sonner';
import {post,put} from '../../../lib/api';
import {Switch} from '../../../components/ui/switch';
import {ErrorBox} from '../../../components/Shared';

const num=v=>v.replace(/\D/g,'').slice(0,5);

function Toggle({id,on,set,title,hint}){
 return <div className="ch-admin-switch"><Switch checked={on} onCheckedChange={set} id={id} data-testid={id}/><label htmlFor={id}><b>{title}</b><small>{hint}</small></label></div>;
}

function Num({label,value,onChange,testId,hint}){
 return <label className="ch-admin-field"><span>{label}</span><input inputMode="numeric" value={value} onChange={e=>onChange(num(e.target.value))} data-testid={testId}/>{hint&&<small>{hint}</small>}</label>;
}

function Ai({ai,refresh}){
 const run=async()=>{try{await post('/admin/matched/ai/run');toast.success('AI chal raha hai');refresh();}catch(e){toast.error(e.message);}};
 const st=ai.real_stages||{};
 return <section className="ch-card" data-testid="matched-ai-status"><h2 className="ch-h2">AI</h2>
  <p className="ch-muted">Model {ai.model} · aaj {ai.used_today} calls · {ai.running?'chal raha':'ruka'} · {nl('AITS line mein')} {ai.aits_waiting} · nahi padh saka {ai.aits_failed}</p>
  <p className="ch-muted">Real sawaal: line {st.queued||0} · padhe {st.read||0} · shortlist {st.shortlisted||0} · poore {st.done||0} · ruke {st.failed||0}</p>
  {ai.note&&<p className="mt-say">{ai.note}</p>}
  <button type="button" className="ch-btn ghost" onClick={run} data-testid="matched-ai-run"><Play size={15}/>AI chalao</button></section>;
}

export default function MatchedSettings({s,refresh}){
 const st=s.settings;
 const [f,setF]=useState({bar:String(st.bar??60),aim:String(st.aim),floor:String(st.floor),ai_on:st.ai_on,extra_on:!!st.extra_on,second_on:!!st.second_on,ai_daily:String(st.ai_daily)}),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const set=(k,v)=>setF(x=>({...x,[k]:v}));
 async function save(){
  const bar=parseInt(f.bar,10);
  if(!(bar>=20&&bar<=100)){setError('Bar 20 se 100 % ke beech rakhiye.');return;}
  setBusy(true);setError('');
  try{await put('/admin/matched/settings',{bar,aim:parseInt(f.aim,10)||0,floor:parseInt(f.floor,10)||0,gate:st.gate,ai_on:f.ai_on,extra_on:f.extra_on,second_on:f.second_on,ai_daily:parseInt(f.ai_daily,10)||0,expected_revision:st.revision});toast.success('Save');refresh();}
  catch(e){setError(e.message);}finally{setBusy(false);}
 }
 return <div data-testid="matched-settings">
  <section className="ch-card ch-admin-form"><h2 className="ch-h2">Har mock mein kitne match</h2>
   <p className="ch-muted">Bar: kam se kam kitna % ho to jodi gini jaaye. Kisi mock mein bar par aim se kam jodiyan hon to sirf us mock ka bar 10-10 karke neeche aata hai, 20 se neeche kabhi nahi. Kisi jodi ka % nahi badalta.</p>
   <div className="ch-admin-grid">
    <Num label="Bar (%)" value={f.bar} onChange={v=>set('bar',v)} testId="matched-set-bar" hint="20 se 100, shuru mein 60"/>
    <Num label="Aim (har mock)" value={f.aim} onChange={v=>set('aim',v)} testId="matched-set-aim" hint={PROFILE.paper===75?"1 se 75":`1 se ${PROFILE.paper}`}/>
    <Num label="Kam se kam" value={f.floor} onChange={v=>set('floor',v)} testId="matched-set-floor" hint="Isse kam = laal"/>
    <Num label="AI calls roz (Matched ki apni seema)" value={f.ai_daily} onChange={v=>set('ai_daily',v)} testId="matched-set-ai-daily" hint="Students ki AI se alag"/>
   </div>
   <Toggle id="matched-set-ai-on" on={f.ai_on} set={v=>set('ai_on',v)} title="AI apne aap padhe" hint="Mock website par aate hi, aur real paper jodte hi. Har sawaal ek hi baar."/>
   <Toggle id="matched-set-extra-on" on={f.extra_on} set={v=>set('extra_on',v)} title="Kam wale mock ki extra jaanch" hint="Bar par aim se kam wale mock ki tags wali sabse kareebi jodiyan AI ek-ek baar gehrai se jaanchta hai (roz ki seema ke andar). Paid AI."/>
   <Toggle id="matched-set-second-on" on={f.second_on} set={v=>set('second_on',v)} title="Doosra AI checker (Claude)" hint="60% ya upar ki AI wali jodi doosri company ka model dobara jaanchta hai. Dono sehmat = Pass; alag = Issues mein aapke paas. Paid AI."/>
   <ErrorBox error={error}/>
   <button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="matched-settings-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}Save</button>
  </section>
  <Ai ai={s.ai} refresh={refresh}/>
 </div>;
}
