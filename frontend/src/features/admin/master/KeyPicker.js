import React,{useEffect,useState} from 'react';
import {Link,useParams} from 'react-router-dom';
import {ArrowLeft,KeyRound} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {usePageTitle} from '../../../lib/pageMeta';
import {Button} from '../../../components/ui/button';
import {MasterCrumbs} from '../../../components/master/MasterShared';
import SITE from '../../../exam-site.json';

// Phase 35 K1: the owner's key-correction picker for a Live NEET paper. Saving makes a new key version beside the old one and re-grades.
const CHOICES=[['standard','Sahi option badlo'],['bonus_all','Sabko +4 (bonus) — dropped sawaal ke liye sahi'],['multiple_accepted','Ek se zyada option sahi'],['dropped','Paper se hatao (maximum ghatega)']];

const NOW={standard:q=>'sahi ('+q.answer+')',bonus_all:()=>'sabko +4 (bonus)',multiple_accepted:q=>(q.accepted_answers||[]).join(' / ')+' sab sahi',dropped:()=>'paper se hataya hua'};

function Row({q,pick,onPick}){
 const p=pick||{disposition:q.disposition,answer:q.answer,accepted_answers:q.accepted_answers};const set=v=>onPick(q.id,{...p,...v});
 return <li className="key-row" data-testid={'key-row-'+q.number}>
  <strong>{q.label}</strong><small data-testid={'key-now-'+q.number}>Abhi: {NOW[q.disposition||'standard'](q)}</small>
  <select value={p.disposition} onChange={e=>set({disposition:e.target.value})} aria-label={q.label+' ki key'} data-testid={'key-choice-'+q.number}>{CHOICES.map(([v,t])=><option key={v} value={v}>{t}</option>)}</select>
  {p.disposition==='standard'&&<span className="key-letters">{q.options.map(l=><Button key={l} size="sm" variant={p.answer===l?'default':'outline'} onClick={()=>set({answer:l})} data-testid={`key-answer-${q.number}-${l}`}>{l}</Button>)}</span>}
  {p.disposition==='multiple_accepted'&&<span className="key-letters">{q.options.map(l=>{const on=(p.accepted_answers||[]).includes(l);return <Button key={l} size="sm" variant={on?'default':'outline'} aria-pressed={on} onClick={()=>set({accepted_answers:on?p.accepted_answers.filter(x=>x!==l):[...(p.accepted_answers||[]),l].sort()})} data-testid={`key-accept-${q.number}-${l}`}>{l}</Button>;})}</span>}
  {p.disposition==='dropped'&&<small className="key-warn" data-testid={'key-dropped-warning-'+q.number}>Dhyan do: yeh sawaal paper se hatega, maximum 4 kam ho jayega. NTA dropped sawaal par sabko +4 deta hai: uske liye "Sabko +4" chuno.</small>}
 </li>;
}

// Phase 95 I (NeetLive): the owner watches the background regrade; students keep the old result until theirs is ready
function RegradeProgress({job}){
 const [j,setJ]=useState(job);
 useEffect(()=>{if(!job?.id)return;let t,stop=false;const tick=async()=>{try{const n=await api('/jobs/'+job.id);if(stop)return;setJ(n);if(['queued','running'].includes(n.status))t=setTimeout(tick,1500);}catch{if(!stop)t=setTimeout(tick,4000);}};tick();return()=>{stop=true;clearTimeout(t);};},[job?.id]);
 if(!j)return null;const p=j.regrade||{};const fin=j.status==='done';
 return <p className="admin-note" role="status" data-testid="key-regrade-progress">{j.status==='failed'?'Dobara jaanch ruk gayi. Thodi der baad phir se save karo.':fin?`Dobara jaanch poori: ${p.total??p.done??0} / ${p.total??p.done??0} attempts.`:`Dobara jaanch chal rahi hai: ${p.done||0} / ${p.total??'…'} attempts.`}</p>;
}

export default function KeyPicker(){
 const {setId}=useParams();usePageTitle('Key sudhaaro');
 const [d,setD]=useState(null),[picks,setPicks]=useState({}),[note,setNote]=useState(''),[busy,setBusy]=useState(false),[done,setDone]=useState(null),[filter,setFilter]=useState('');
 const load=()=>api('/admin/key-corrections/'+setId).then(setD).catch(e=>toast.error(e.message));
 useEffect(()=>{load();},[setId]);// eslint-disable-line react-hooks/exhaustive-deps
 async function save(){setBusy(true);try{const changes=Object.entries(picks).map(([question_id,p])=>({question_id,disposition:p.disposition,answer:p.answer||null,accepted_answers:p.accepted_answers||[]}));
  const r=await post('/admin/key-corrections/'+setId,{changes,note});setDone(r);setPicks({});(r.warnings||[]).forEach(w=>toast.warning(w));toast.success('Nayi key save ho gayi. Attempts dobara jaanche ja rahe hain.');load();}
  catch(e){toast.error(e.message);}finally{setBusy(false);}}
 if(!d)return <div className="admin-page master-page" data-testid="key-picker-loading">Load ho raha hai…</div>;
 const shown=d.questions.filter(q=>!filter||q.label.toLowerCase().includes(filter.toLowerCase()));
 return <div className="admin-page master-page key-picker" data-testid="key-picker-page">
  <MasterCrumbs last="Key sudhaaro"/>
  <Button asChild variant="outline"><Link to="/super-admin" data-testid="key-picker-back"><ArrowLeft size={16}/>Wapas</Link></Button>
  <h1 className="key-title" data-testid="key-picker-title"><KeyRound size={20}/> Key sudhaaro · {d.title}</h1>
  <p data-testid="key-picker-version">Key version {d.version}{d.versions.length?` · purane: ${d.versions.map(v=>'v'+v.version).join(', ')}`:''}. Purana score aur report waise hi rahenge; badle hue attempts ka naya score banega.</p>
  <input className="key-filter" value={filter} onChange={e=>setFilter(e.target.value)} placeholder="Sawaal dhoondo (jaise Botany Q101)" aria-label="Sawaal dhoondo" data-testid="key-filter"/>
  <ul className="key-list">{shown.map(q=><Row key={q.id} q={q} pick={picks[q.id]} onPick={(id,p)=>setPicks(x=>({...x,[id]:p}))}/>)}</ul>
  <textarea value={note} onChange={e=>setNote(e.target.value)} maxLength={300} placeholder="Students ke liye chhota note (optional)" aria-label="Students ke liye note" data-testid="key-note"/>
  <Button disabled={busy||!Object.keys(picks).length} onClick={save} data-testid="key-save">{busy?'Save ho raha hai…':`${Object.keys(picks).length} sawaal ki key save karo`}</Button>
  {done&&<p className="admin-note" data-testid="key-saved-note">{done.note}</p>}
  {done&&SITE.regrade_progress===true&&<RegradeProgress job={done.job}/>}
 </div>;
}
