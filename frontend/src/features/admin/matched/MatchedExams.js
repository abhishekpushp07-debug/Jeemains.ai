// Matched › Exams (Phase 3): every exam's own pack and own database. NEET UG and BITSAT cards come from their published website tests (no AI, no money).
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Layers,RefreshCw,ChevronDown} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import ExamCards from './ExamCards';
import {HAS_SHIFTS} from '../../../lib/examProfile';

const when=t=>t?new Date(t*1000).toLocaleString('en-IN',{dateStyle:'medium',timeStyle:'short'}):'abhi nahi';
const list=o=>Object.entries(o||{}).map(([k,v])=>`${k} ${v}`).join(' · ')||'koi section nahi';
const FORMAT={mcq:'MCQ',numerical:'Numerical'};
const left=s=>{const n=(s?.subject||0)+(s?.type||0);return n?` · ${n} sawaal pack ke bahar chhode (subject ${s.subject||0}, prakaar ${s.type||0})`:'';};

function Chapters({x}){
 const [open,setOpen]=useState(false);
 if(!x.chapters)return <p className="ch-muted" data-testid={`exam-${x.id}-chapters`}>Chapter: {x.chapter_note}</p>;
 const per=Object.entries(x.chapters),n=per.reduce((a,[,l])=>a+l.length,0);
 return <div data-testid={`exam-${x.id}-chapters`}>
  <button type="button" className="ex-more" onClick={()=>setOpen(!open)} aria-expanded={open} data-testid={`exam-${x.id}-chapters-toggle`}>
   <ChevronDown size={16} className={open?'is-open':''}/><span>{n} chapter · {per.map(([s,l])=>`${s} ${l.length}`).join(' · ')}</span></button>
  {open&&<div className="ex-chapters" data-testid={`exam-${x.id}-chapter-list`}>{per.map(([s,l])=><div key={s}><b>{s}</b><p className="ch-muted">{l.join(', ')}</p></div>)}</div>}
  {x.chapter_note&&<p className="ch-muted ex-small">{x.chapter_note}</p>}
 </div>;
}

function Facts({x}){
 const rows=[['subjects','Subjects',x.subjects.join(', ')],['formats','Sawaal',x.formats.map(f=>FORMAT[f]||f).join(', ')],['shifts',HAS_SHIFTS?nl('Shift'):'Paper',x.shifts.join(', ')],
  ['sections','Sections',x.sections.join(', ')],['levels','Level',x.levels.map(l=>`${l.name} ≤${l.upto}`).join(' · ')],['fields','Card ke khaane',`${x.tags} tags · ${x.scores} score`]];
 return <dl className="ex-facts">{rows.map(([k,l,v])=><div key={k}><dt>{l}</dt><dd data-testid={`exam-${x.id}-${k}`}>{v}</dd></div>)}</dl>;
}

function Exam({x,onBuilt}){
 const [busy,setBusy]=useState(false),[cardsOpen,setCardsOpen]=useState(false),[stamp,setStamp]=useState(0);
 const build=async()=>{setBusy(true);try{const r=await post(`/admin/matched/exams/${x.id}/cards`,{});toast.success(r.message);await onBuilt();setStamp(Date.now());}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <section className="ch-card ex-card" data-testid={`exam-${x.id}`}>
  <div className="mt-row"><h3 className="ch-h2 ex-name" data-testid={`exam-${x.id}-name`}>{x.name}</h3><span className="ch-muted">pack v{x.version}</span></div>
  <Facts x={x}/>
  <Chapters x={x}/>
  <h4 className="yc-h">Apna database</h4>
  <p data-testid={`exam-${x.id}-cards`}><b>{x.database.cards}</b> card · {list(x.database.sections)}</p>
  <p className="ch-muted" data-testid={`exam-${x.id}-tests`}>Website ke test: {x.tests.live} live · {x.tests.library} Library mein{left(x.skipped)} · aakhri baar {when(x.synced_at)}</p>
  {x.own_store?<>
   <p className="ch-muted ex-small" data-testid={`exam-${x.id}-reader`}>Padhai abhi ruki hai: is exam ka reader baad mein aapke button par shuru hoga. Card banana bina AI, bina paisa.</p>
   <span className="mt-row"><button type="button" className="ch-btn" disabled={busy} onClick={build} data-testid={`exam-${x.id}-build`}>{busy?<Loader2 size={14} className="spin"/>:<RefreshCw size={14}/>}Card banao</button>
    {x.database.cards>0&&<button type="button" onClick={()=>setCardsOpen(!cardsOpen)} aria-expanded={cardsOpen} data-testid={`exam-${x.id}-cards-toggle`}>{cardsOpen?'Card band karo':'Card dekho'}</button>}</span>
   {cardsOpen&&<ExamCards exam={x.id} stamp={stamp} onChanged={onBuilt}/>}</>
  :<p className="ch-muted ex-small" data-testid={`exam-${x.id}-reader`}>Iske card Matched › Yaad mein bante aur padhe jaate hain.</p>}
 </section>;
}

export default function MatchedExams(){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api('/admin/matched/exams').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 if(!d)return error?<ErrorBox error={error} retry={load}/>:<p className="ch-muted" data-testid="exams-loading"><Loader2 size={14} className="spin"/>Exams load ho rahe hain…</p>;
 return <div className="ex-list" data-testid="matched-exams">
  <p className="ch-muted ex-note" data-testid="exams-note"><Layers size={14}/>{d.note}</p>
  {d.exams.map(x=><Exam key={x.id} x={x} onBuilt={load}/>)}
 </div>;
}
