import React,{useEffect,useState} from 'react';
import {Link,useLocation} from 'react-router-dom';
import {ArrowRight,ArrowUpRight,CalendarDays,Clock3,FileCheck2,RotateCcw,Hourglass} from 'lucide-react';
import {api} from '../lib/api';
import {Button} from '../components/ui/button';
import {Loading,ErrorBox} from '../components/Shared';
import {ExamBreadcrumbs} from '../components/exams/ExamNavigation';
import {examBySlug} from '../lib/exams';
import './attempt.css';

const ORIGIN={memory:'Memory-based',nta:'NTA'};
const dateLabel=d=>new Date(d+'T12:00:00Z').toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const minus=n=>String(n).replace('-','−');

function PaperCard({p,tone}){
 const location=useLocation();const state={returnTo:location.pathname};
 const active=p.attempt?.status==='active',done=p.attempt?.status==='completed';
 return <article className={'card pyq-paper-card attempt-paper-card pyq-tone-'+tone} data-state={active?'active':done?'completed':'new'} data-testid={'attempt-paper-'+p.id}>
  <div className="pyq-paper-heading"><span className="attempt-badges"><span className="badge pyq-shift-badge" data-testid={'attempt-shift-'+p.id}>Shift {p.shift}</span><span className={'badge attempt-origin is-'+p.origin} data-testid={'attempt-origin-'+p.id}>{ORIGIN[p.origin]}</span></span><span className="badge pyq-status-badge" data-testid={'attempt-status-'+p.id}>{active?'In progress':done?'Completed':'Not attempted'}</span></div>
  <div className="pyq-paper-body"><div className="pyq-paper-summary">
   <h2 data-testid={'attempt-paper-date-'+p.id}><CalendarDays size={19} aria-hidden="true"/>{p.date?dateLabel(p.date):p.title}</h2>
   <p className="pyq-paper-meta" data-testid={'attempt-paper-meta-'+p.id}><span><FileCheck2 size={16}/>{p.count} questions</span><span><Clock3 size={16}/>{p.minutes} min</span><span>+{p.correct} / {minus(p.wrong)}</span></p>
   {p.origin==='memory'&&<p className="attempt-memory-line" data-testid={'attempt-memory-note-'+p.id}>Students ki yaad se bana paper. NTA ka paper aate hi badal jayega.</p>}
   {p.attempt_count>0&&<p data-testid={'attempt-count-'+p.id}>{p.attempt_count} attempt{p.attempt_count===1?'':'s'} · Previous results stay available</p>}
  </div><div className="pyq-paper-actions">
   {p.latest_result_id&&<Button asChild variant="outline"><Link to={'/results/'+p.latest_result_id} state={state} data-testid={'attempt-result-'+p.id}>View Result<ArrowUpRight size={16}/></Link></Button>}
   <Button asChild className="btn btn-primary"><Link to={active?'/attempts/'+p.attempt.id:'/sets/'+p.id} state={state} data-testid={'attempt-start-'+p.id}>{active?'Resume Test':done?'Attempt Again':'Start Test'}{done&&!active?<RotateCcw size={16}/>:<ArrowRight size={16}/>}</Link></Button>
  </div></div>
 </article>;
}

export default function AttemptPapers(){
 const [data,setData]=useState(null),[error,setError]=useState(''),[reload,setReload]=useState(0);
 useEffect(()=>{const c=new AbortController();setError('');api('/attempt-papers/jan-2027',{signal:c.signal}).then(v=>{if(!c.signal.aborted)setData(v);}).catch(e=>{if(!c.signal.aborted)setError(e.message);});return()=>c.abort();},[reload]);
 return <div className="container page pyq-page attempt-page" data-testid="attempt-page">
  <ExamBreadcrumbs exam={examBySlug('jee-main')} section={{label:'2027 Jan Attempt'}}/>
  <header className="page-title"><div><span className="eyebrow" data-testid="attempt-eyebrow">2027 JEE MAIN · JAN ATTEMPT</span><h1 data-testid="attempt-title">2027 JEE Main · Jan Attempt</h1><p data-testid="attempt-description">The real January papers, one card per shift. Newest first.</p></div>{data?.total>0&&<span className="badge" data-testid="attempt-total">{data.total} paper{data.total===1?'':'s'}</span>}</header>
  <ErrorBox error={error} retry={()=>setReload(x=>x+1)}/>
  {!data&&!error&&<Loading/>}
  {data?.total===0&&<div className="attempt-empty" data-testid="attempt-empty"><Hourglass size={22} aria-hidden="true"/><p>Paper exam ke baad yahan aayenge.</p></div>}
  {data?.total>0&&<section className="pyq-paper-list" aria-label="2027 January papers" data-testid="attempt-paper-list">{data.items.map((p,i)=><PaperCard key={p.id} p={p} tone={i%4}/>)}</section>}
 </div>;
}
