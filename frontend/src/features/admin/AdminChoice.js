// Super Admin › Student Choice: the two switches (both Off by default), the paper's limits and each subject's minutes,
// with today's numbers and the chapters students can choose from. The website follows within 15 s; the app within 2–4 minutes.
import React,{useEffect,useState} from 'react';
import {Loader2,Save} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {Switch} from '../../components/ui/switch';
import {ErrorBox} from '../../components/Shared';
import {CAP,SHORT,SUBJECTS,minutesFor} from '../../lib/choice';
import '../../choice.css';

import {PROFILE,MCQ_ONLY} from '../../lib/examProfile';
import {HOME_EXAM} from '../../lib/exams';
const asForm=s=>({pick:s.pick,random:s.random,max_questions:String(s.max_questions),max_per_subject:s.max_per_subject==null?'':String(s.max_per_subject),
 misfire:s.misfire===true,misfire_daily_limit:String(s.misfire_daily_limit??5),shuffle:s.shuffle===true,shuffle_more:s.shuffle_more===true,shuffle_exact:s.shuffle_exact===true,...Object.fromEntries(SUBJECTS.map(x=>[x,String(s.minutes[x])]))});

function Num({label,value,onChange,testId,hint}){
 return <label className="ch-admin-field"><span>{label}</span><input inputMode="decimal" value={value} onChange={e=>onChange(e.target.value.replace(/[^0-9.]/g,'').slice(0,6))} data-testid={testId}/>{hint&&<small>{hint}</small>}</label>;
}

function Stats({s}){
 return <div className="ch-admin-stats" data-testid="admin-choice-stats">{[['today','Aaj ke papers'],['creators_today','Aaj banane wale'],['total','Sab papers'],['creators','Sab students'],['pick','Chune sawaal'],['random','Random mock'],['shuffle','Random sawaal'],['started','Shuru hue']].map(([k,l])=>
  <div key={k}><strong data-testid={'admin-choice-stat-'+k}>{s[k]}</strong><span>{l}</span></div>)}</div>;
}

function MisfireMock({f,set,s}){
 return <section className="ch-card ch-admin-form" data-testid="admin-misfire-mock"><h2 className="ch-h2">Misfire Mock</h2>
  <p className="ch-muted">A student makes a timed {PROFILE.key} mock from his own open Misfire questions. Every right answer moves that question to "Samajh gaya". Off = website and app work exactly as before; mocks already made can still be finished.</p>
  <div className="ch-admin-switch"><Switch checked={f.misfire} onCheckedChange={v=>set('misfire',v)} id="choice-misfire" data-testid="admin-misfire-switch"/><label htmlFor="choice-misfire"><b>Misfire Mock</b><small>Opens the Mock tab inside Misfire, on the website and in the app.</small></label></div>
  <div className="ch-admin-grid"><Num label="Misfire Mocks a student may make a day" value={f.misfire_daily_limit} onChange={v=>set('misfire_daily_limit',v)} testId="admin-misfire-daily" hint="Separate from Student Choice · per IST day"/></div>
  <p className="ch-muted">Minutes per question are the Student Choice minutes above, {CAP} min at most. A full paper ({PROFILE.subjects.map(()=>PROFILE.per_subject).join(' + ')} questions) is {CAP} min.</p>
  <div className="ch-admin-stats" data-testid="admin-misfire-stats">{[['today','Aaj ke mocks'],['total','Sab mocks'],['creators','Sab students'],['finished','Result aaye']].map(([k,l])=>
   <div key={k}><strong data-testid={'admin-misfire-stat-'+k}>{s?.[k]??0}</strong><span>{l}</span></div>)}</div>
 </section>;
}

export default function AdminChoice(){
 usePageTitle('Student Choice');
 const [d,setD]=useState(null),[f,setF]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[tick,setTick]=useState(0);
 useEffect(()=>{api(`/admin/choice/${HOME_EXAM}`).then(x=>{setD(x);setF(asForm(x.settings));}).catch(e=>setError(e.message));},[tick]);
 const set=(k,v)=>setF(x=>({...x,[k]:v}));
 async function save(){
  setBusy(true);setError('');
  try{
   const body={expected_revision:d.settings.revision,pick:f.pick,random:f.random,max_questions:parseInt(f.max_questions,10)||0,max_per_subject:f.max_per_subject===''?null:parseInt(f.max_per_subject,10)||0,
    minutes_per_question:Object.fromEntries(SUBJECTS.map(x=>[x,Number(f[x])||0])),
    misfire:f.misfire,misfire_daily_limit:parseInt(f.misfire_daily_limit,10)||0,shuffle:f.shuffle,shuffle_more:f.shuffle&&f.shuffle_more,shuffle_exact:f.shuffle&&f.shuffle_exact};
   const r=await put(`/admin/choice/${HOME_EXAM}`,body);toast.success(r.message);setTick(v=>v+1);
  }catch(e){setError(e.message);}finally{setBusy(false);}
 }
 if(!d||!f)return <div className="ch-admin" data-testid="admin-choice-page"><ErrorBox error={error} retry={()=>setTick(v=>v+1)}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>}</div>;
 const per=Object.fromEntries(SUBJECTS.map(x=>[x,Number(f[x])||0]));
 return <div className="ch-admin" data-testid="admin-choice-page">
  <header><span className="ch-kicker dark">{PROFILE.key.toUpperCase()}</span><h1>Student Choice</h1><p className="ch-muted">Students make their own paper from the live {PROFILE.key} chapter-wise questions. Both Off = website and app work exactly as before.</p></header>
  <Stats s={d.stats}/>
  <section className="ch-card ch-admin-form">
   <div className="ch-admin-switch"><Switch checked={f.pick} onCheckedChange={v=>set('pick',v)} id="choice-pick" data-testid="admin-choice-pick-switch"/><label htmlFor="choice-pick"><b>Sawaal khud chunna</b><small>Chapters, then questions (shown without options), one paper of them.</small></label></div>
   <div className="ch-admin-switch"><Switch checked={f.random} onCheckedChange={v=>set('random',v)} id="choice-random" data-testid="admin-choice-random-switch"/><label htmlFor="choice-random"><b>Random mock</b><small>The student gives only a count; questions are drawn equally over the subjects.</small></label></div>
   <div className="ch-admin-switch"><Switch checked={f.shuffle} onCheckedChange={v=>set('shuffle',v)} id="choice-shuffle" data-testid="admin-choice-shuffle-switch"/><label htmlFor="choice-shuffle"><b>Random sawaal (chune chapters se)</b><small>The student ticks chapters and gives only a count for each subject; questions are drawn at random from those chapters, new ones first.</small></label></div>
   <div className="ch-admin-switch"><Switch checked={f.shuffle&&f.shuffle_more} disabled={!f.shuffle} onCheckedChange={v=>set('shuffle_more',v)} id="choice-shuffle-more" data-testid="admin-choice-shuffle-more-switch"/><label htmlFor="choice-shuffle-more"><b>Chapter weightage ("Zyada ×2")</b><small>Only with Random sawaal. Every question of a chapter the student marks "Zyada ×2" has twice the chance; the count is not promised. New questions first still wins.</small></label></div>
   <div className="ch-admin-switch"><Switch checked={f.shuffle&&f.shuffle_exact} disabled={!f.shuffle} onCheckedChange={v=>set('shuffle_exact',v)} id="choice-shuffle-exact" data-testid="admin-choice-shuffle-exact-switch"/><label htmlFor="choice-shuffle-exact"><b>Chapter ki pakki ginti</b><small>Only with Random sawaal. A student may ask exactly so many questions from a chapter; the subject's count can never be less than these together, {PROFILE.paper} at most.</small></label></div>
   <div className="ch-admin-grid">
    <Num label="Most questions in a paper" value={f.max_questions} onChange={v=>set('max_questions',v)} testId="admin-choice-max" hint={`1 to ${PROFILE.paper}`}/>
    <Num label="Top per subject" value={f.max_per_subject} onChange={v=>set('max_per_subject',v)} testId="admin-choice-per-subject" hint="Empty = no top"/>
    <label className="ch-admin-field" data-testid="admin-choice-daily"><span>Papers a student may make a day</span><b>No limit</b><small>Owner, 30 Nov · Misfire Mock keeps its own limit below</small></label>
    {SUBJECTS.map(x=><Num key={x} label={`${SHORT[x]}: minutes a question`} value={f[x]} onChange={v=>set(x,v)} testId={'admin-choice-minutes-'+x.toLowerCase()}/>)}
   </div>
   <p className="ch-muted" data-testid="admin-choice-sum-line">{PROFILE.subjects.map(x=>`${SHORT[x]} ${PROFILE.per_subject} × ${Number(per[x]).toFixed(1)} = ${Math.round(PROFILE.per_subject*per[x]*100)/100}`).join(' + ')} = <b>{minutesFor(Object.fromEntries(PROFILE.subjects.map(x=>[x,PROFILE.per_subject])),per)} min</b></p>
   <p className="ch-muted" data-testid="admin-choice-preview">With these minutes: {PROFILE.subjects.map(()=>PROFILE.per_subject).join(' + ')} = {minutesFor(Object.fromEntries(PROFILE.subjects.map(x=>[x,PROFILE.per_subject])),per)} min · {PROFILE.subjects.map(()=>2).join(' + ')} = {minutesFor(Object.fromEntries(PROFILE.subjects.map(x=>[x,2])),per)} min · {PROFILE.per_subject} {PROFILE.short[PROFILE.subjects[PROFILE.subjects.length-1]]} = {minutesFor({[PROFILE.subjects[PROFILE.subjects.length-1]]:PROFILE.per_subject},per)} min · a paper is {CAP} min at most.</p>
   <ErrorBox error={error}/>
   <button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="admin-choice-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}Save</button>
   <small className="ch-muted" data-testid="admin-choice-revision">Revision {d.settings.revision}{d.settings.updated_at?` · saved ${new Date(d.settings.updated_at*1000).toLocaleString('en-IN')}`:''}</small>
  </section>
  <MisfireMock f={f} set={set} s={d.stats.misfire}/>
  <button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="admin-misfire-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}Save</button>
  <section className="ch-card"><h2 className="ch-h2">Chapters students can choose from</h2><p className="ch-muted">Only live {PROFILE.key} chapter-wise tests appear; dropped and bonus questions are left out.</p>
   <div className="ch-admin-pool" data-testid="admin-choice-pool">{d.pool.map(s=><div key={s.name}><h3>{SHORT[s.name]} · {s.chapters.length} chapters · {s.chapters.reduce((n,c)=>n+c.count,0)} sawaal</h3>
    <ul>{s.chapters.map(c=><li key={c.id} data-testid={'admin-choice-chapter-'+c.id}><span>{c.number?c.number+'. ':''}{c.title}</span><small>{MCQ_ONLY?`${c.mcq} MCQ`:`${c.mcq} MCQ · ${c.integer} num`}</small></li>)}</ul></div>)}</div>
  </section>
 </div>;
}
