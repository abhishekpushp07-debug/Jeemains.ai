import React,{useCallback,useEffect,useState} from 'react';
import {Link,useNavigate,useParams} from 'react-router-dom';
import {ArrowLeft,CalendarDays,ClipboardCheck,ClipboardList,FileCheck2,IndianRupee,ListTodo,Megaphone,MonitorPlay,UserMinus} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {logoSrc,initials} from '../../../lib/institute';
import {usePageTitle} from '../../../lib/pageMeta';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {ClassCard,dayLabel} from '../timetable/ttParts';
import {run} from '../people/peopleParts';
import {FeeSummary} from '../fees/feeParts';
import {CardButton,PRESETS} from '../reports/reportParts';
import {istToday} from '../timetable/ttParts';
import {OfflineResults} from '../offline/OfflinePage';
import '../../../institute.css';

const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});
const KIND={dpp:'DPP',test:'Test',worksheet:'Worksheet',notes:'Notes'};
const STATE={open:'To do',upcoming:'Coming up',in_progress:'Started',missed:'Missed'};

function Attendance({a}){
 const low=v=>v!=null&&v<75;
 return <section className="inst-card cv-card" data-testid="pc-attendance">
  <h3><ClipboardCheck size={18}/>Attendance{a.overall!=null&&<span className={'td-pct'+(low(a.overall)?' is-low':'')} data-testid="pc-attendance-overall">{a.overall}%</span>}</h3>
  {a.last_30_days!=null&&<p className="inst-muted inst-small" data-testid="pc-attendance-30">Last 30 days: <b className={low(a.last_30_days)?'is-low':''}>{a.last_30_days}%</b></p>}
  {a.items.length?<ul className="td-pcts">{a.items.map(i=><li key={i.batch+i.subject}><span>{i.subject}<small>{i.batch}</small></span><strong className={low(i.percent)?'is-low':''}>{i.percent==null?'—':i.percent+'%'}</strong></li>)}</ul>
   :<p className="inst-muted">Attendance shows here once teachers start marking it.</p>}
 </section>;
}

function Results({items}){
 return <section className="inst-card cv-card" data-testid="pc-results">
  <h3><FileCheck2 size={18}/>Results</h3>
  {items.length?<ul className="pc-list">{items.map(r=><li key={r.id} data-testid={'pc-result-'+r.id}><span><strong>{r.title}</strong><small>{KIND[r.kind]||r.kind}{r.at?' · '+AT(r.at):''}{r.late?' · submitted late':''}</small></span>
   <span className="pc-score"><b data-testid={'pc-score-'+r.id}>{r.score.score} / {r.score.maximum}</b>{r.rank&&<small data-testid={'pc-rank-'+r.id}>Rank {r.rank.rank} of {r.rank.of}</small>}</span></li>)}</ul>
   :<p className="inst-muted" data-testid="pc-results-none">No results yet.</p>}
 </section>;
}

function Pending({items}){
 if(!items.length)return null;
 return <section className="inst-card cv-card" data-testid="pc-pending"><h3><ListTodo size={18}/>Work</h3>
  <ul className="pc-list">{items.map(w=><li key={w.id} data-testid={'pc-work-'+w.id}><span><strong>{w.title}</strong><small>{KIND[w.kind]||w.kind}{w.due_at?' · due '+AT(w.due_at):w.start_at?' · starts '+AT(w.start_at):''}</small></span>
   <span className={'inst-muted-chip'+(w.state==='missed'?' is-low':'')}>{STATE[w.state]||w.state}</span></li>)}</ul></section>;
}

function Notices({items}){
 return <section className="inst-card cv-card" data-testid="pc-notices"><h3><Megaphone size={18}/>Notices</h3>
  {items.length?<ul className="td-notice-list">{items.map(n=><li key={n.id}><strong>{n.title}</strong><small>{AT(n.at)} · {n.by}</small>{n.body&&<p className="pc-notice-body">{n.body}</p>}</li>)}</ul>:<p className="inst-muted">No notices yet.</p>}
 </section>;
}

export default function ParentChild(){
 const {iid,sid}=useParams(),nav=useNavigate();
 const [d,setD]=useState(null),[error,setError]=useState(''),[ask,setAsk]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/parents/children/${sid}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,sid]);
 useEffect(()=>{load();},[load]);
 usePageTitle(d?d.child.name+' · '+d.institute.name:'My child');
 const leave=()=>run(()=>post(`/institutes/${iid}/parents/links/${d.link_id}/remove`),()=>nav('/institute'));
 return <div className="container page inst-landing" data-testid="parent-child-page">
  <Link to="/institute" className="wk-back pc-back" data-testid="pc-back"><ArrowLeft size={16}/>Run Your Institute</Link>
  <ErrorBox error={error} retry={load}/>
  {!d?!error&&<Loading/>:<>
   <header className="pc-head">{d.institute.logo?<img src={logoSrc(d.institute.logo)} alt="" width="52" height="52"/>:<span className="inst-initials" aria-hidden="true">{initials(d.institute.name)}</span>}
    <div><h1 data-testid="pc-child-name">{d.child.name}</h1><p className="inst-muted" data-testid="pc-institute">{d.institute.name} · read only, for parents</p></div></header>
   <div className="pc-grid">
    <section className="inst-card cv-card" data-testid="pc-today"><h3><CalendarDays size={18}/>Today, {dayLabel(d.today.date)}</h3>
     {d.today.classes.length?<div className="td-student-classes">{d.today.classes.map(c=><div key={c.id} className="td-student-class"><ClassCard c={c}/></div>)}</div>:<p className="inst-muted" data-testid="pc-today-none">No classes today.</p>}</section>
    <Attendance a={d.attendance}/>
    <Results items={d.results}/>
    {d.offline_results&&<section className="inst-card cv-card" data-testid="pc-offline"><h3><ClipboardList size={18}/>Offline tests</h3><OfflineResults items={d.offline_results} testId="pc-offline-list"/></section>}
    {d.report_card&&<section className="inst-card cv-card" data-testid="pc-report"><h3><FileCheck2 size={18}/>Report card</h3><p className="inst-muted inst-small">This year so far (from April): attendance, tests and homework, as a PDF.</p>
     <CardButton iid={iid} sid={sid} name={d.child.name} range={PRESETS.year[1](istToday())} label="Download report card" variant="outline" testId="pc-report-card"/></section>}
    <Pending items={d.pending}/>
    {d.lectures&&<section className="inst-card cv-card" data-testid="pc-lectures"><h3><MonitorPlay size={18}/>Recorded lectures</h3>
     <p data-testid="pc-lectures-value">{d.lectures.given?`${d.lectures.watched} of ${d.lectures.given} lectures from the last ${d.lectures.days} days marked watched.`:`No recorded lectures in the last ${d.lectures.days} days.`}</p></section>}
    <Notices items={d.notices}/>
    {d.fees&&<section className="inst-card cv-card" data-testid="pc-fees"><h3><IndianRupee size={18}/>Fees</h3><FeeSummary iid={iid} f={d.fees} testId="pc-fees-summary"/></section>}
   </div>
   <Button variant="ghost" className="pc-leave" onClick={()=>setAsk(true)} data-testid="pc-leave"><UserMinus size={15}/>Stop following {d.child.name}</Button>
   <Confirm open={ask} onClose={()=>setAsk(false)} onConfirm={()=>{setAsk(false);leave();}} title={`Stop following ${d.child.name}?`} button="Stop following">The institute can give you a new code later.</Confirm>
  </>}
 </div>;
}
