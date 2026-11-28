// Matched › Settings: the aim per mock (and its floor), the owner's gate, the AI switch and its own daily allowance.
import React,{useState} from 'react';
import {Loader2,Play,Save} from 'lucide-react';
import {toast} from 'sonner';
import {post,put} from '../../../lib/api';
import {Switch} from '../../../components/ui/switch';
import {ErrorBox} from '../../../components/Shared';

const LADDER=[['A','Same question'],['B','Twin'],['C1','Mirror'],['C2','Close variant'],['D','Same concept'],['S','Same subtopic'],['T','Same topic'],['F','Same chapter']];
const num=v=>v.replace(/\D/g,'').slice(0,5);

function Num({label,value,onChange,testId,hint}){
 return <label className="ch-admin-field"><span>{label}</span><input inputMode="numeric" value={value} onChange={e=>onChange(num(e.target.value))} data-testid={testId}/>{hint&&<small>{hint}</small>}</label>;
}

function Ai({ai,refresh}){
 const run=async()=>{try{await post('/admin/matched/ai/run');toast.success('AI chal raha hai');refresh();}catch(e){toast.error(e.message);}};
 const st=ai.real_stages||{};
 return <section className="ch-card" data-testid="matched-ai-status"><h2 className="ch-h2">AI</h2>
  <p className="ch-muted">Model {ai.model} · aaj {ai.used_today} calls · {ai.running?'chal raha':'ruka'} · AITS line mein {ai.aits_waiting} · nahi padh saka {ai.aits_failed}</p>
  <p className="ch-muted">Real sawaal: line {st.queued||0} · padhe {st.read||0} · shortlist {st.shortlisted||0} · poore {st.done||0} · ruke {st.failed||0}</p>
  {ai.note&&<p className="mt-say">{ai.note}</p>}
  <button type="button" className="ch-btn ghost" onClick={run} data-testid="matched-ai-run"><Play size={15}/>AI chalao</button></section>;
}

export default function MatchedSettings({s,refresh}){
 const st=s.settings;
 const [f,setF]=useState({aim:String(st.aim),floor:String(st.floor),gate:st.gate,ai_on:st.ai_on,ai_daily:String(st.ai_daily)}),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const set=(k,v)=>setF(x=>({...x,[k]:v}));
 async function save(){
  setBusy(true);setError('');
  try{await put('/admin/matched/settings',{aim:parseInt(f.aim,10)||0,floor:parseInt(f.floor,10)||0,gate:f.gate,ai_on:f.ai_on,ai_daily:parseInt(f.ai_daily,10)||0,expected_revision:st.revision});toast.success('Save');refresh();}
  catch(e){setError(e.message);}finally{setBusy(false);}
 }
 return <div data-testid="matched-settings">
  <section className="ch-card ch-admin-form"><h2 className="ch-h2">Har mock mein kitne match</h2>
   <p className="ch-muted">Pehle aapke gate tak ke match gine jaate hain. Kisi mock mein aim se kam hon to gate us mock ke liye apne aap ek-ek seedhi dheela hota hai, chapter tak. Har match apni seedhi ke naam ke saath dikhta hai.</p>
   <div className="ch-admin-grid">
    <Num label="Aim (har mock)" value={f.aim} onChange={v=>set('aim',v)} testId="matched-set-aim" hint="1 se 75"/>
    <Num label="Kam se kam" value={f.floor} onChange={v=>set('floor',v)} testId="matched-set-floor" hint="Isse kam = laal"/>
    <label className="ch-admin-field"><span>Aapka gate</span><select value={f.gate} onChange={e=>set('gate',e.target.value)} data-testid="matched-set-gate">{LADDER.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select><small>Is tak hamesha gina jaata hai</small></label>
    <Num label="AI calls roz (Matched ki apni seema)" value={f.ai_daily} onChange={v=>set('ai_daily',v)} testId="matched-set-ai-daily" hint="Students ki AI se alag"/>
   </div>
   <div className="ch-admin-switch"><Switch checked={f.ai_on} onCheckedChange={v=>set('ai_on',v)} id="matched-ai-on" data-testid="matched-set-ai-on"/><label htmlFor="matched-ai-on"><b>AI apne aap padhe</b><small>Mock website par aate hi, aur real paper jodte hi. Har sawaal ek hi baar.</small></label></div>
   <ErrorBox error={error}/>
   <button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="matched-settings-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}Save</button>
  </section>
  <Ai ai={s.ai} refresh={refresh}/>
 </div>;
}
