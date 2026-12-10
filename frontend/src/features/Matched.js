// Matched (public): the JEE Main shifts in which our All India questions came, and the mocks made of them. Only what the owner published.
import React from 'react';
import {Link,useParams,useSearchParams} from 'react-router-dom';
import {ArrowLeft,Loader2} from 'lucide-react';
import {usePageTitle} from '../lib/pageMeta';
import {useAuth} from '../lib/auth';
import {shiftName,useMatchedList,useShift} from '../lib/matched';
import {MockCard,Origin,QuestionBlock,Sections,ShiftCard} from '../components/matched/MatchedParts';
import {ErrorBox} from '../components/Shared';
import '../choice.css';
import '../matched-student.css';
import {MCQ_ONLY} from '../lib/examProfile';
import {PROFILE} from '../lib/examProfile';
import {HOME_EXAM} from '../lib/exams';
const PAPER = MCQ_ONLY ? 'paper' : 'shift';   // NEET has one paper a year, no shifts

function Item({it,i}){
 const k=it.n||'x'+i;
 return <article className="ch-card mx-item" data-testid={'matched-item-'+k}>
  <div className="mx-line"><b>Q{it.n||'—'}</b>{it.subject&&<span>{it.subject}</span>}{it.chapter&&<span>{it.chapter}</span>}</div>
  <span className="mx-label">{PROFILE.key.toUpperCase()} MEIN AAYA</span>
  <QuestionBlock q={it.jee} testId={'matched-jee-'+k}/>
  {it.ours.map((o,j)=><div className="mx-ours" key={j} data-testid={'matched-ours-'+k+'-'+j}>
   <span className="mx-label">HAMARA QUESTION{o.source?' · '+o.source:''}<em className="mx-seal" data-testid={'matched-tag-'+k+'-'+j}>{(o.tag||'Matched').toUpperCase()}</em></span>
   <QuestionBlock q={{text:o.text,images:o.images}} testId={'matched-ours-q-'+k+'-'+j}/>
  </div>)}
 </article>;
}

function ShiftPage({sid,user}){
 const d=useShift(sid);
 usePageTitle('Matched · '+shiftName(sid));
 return <>
  <Link className="breadcrumb" to="/matched" data-testid="matched-back"><ArrowLeft size={15}/>Matched</Link>
  <header className="ch-hero mx-hero"><span className="ch-kicker">{PROFILE.key.toUpperCase()} · MATCHED</span><h1>{shiftName(sid)}</h1>
   {d&&<Origin origin={d.origin} testId="matched-origin"/>}
   {d&&<p data-testid="matched-shift-summary">{d.headline?d.headline+'.':<>{d.items.length}{d.asked>=d.items.length?` of ${d.asked}`:''} sawaal hamare All India Test Series mein pehle aa chuke the.</>}</p>}
   {d&&<Sections counts={d.sections} testId="matched-sections"/>}
   {d?.paper_id&&(user?<Link className="ch-btn mx-light" to={'/sets/'+d.paper_id} state={{returnTo:'/matched/'+sid}} data-testid="matched-attempt-all">Attempt all matched</Link>
    :<Link className="ch-btn mx-light" to="/login" data-testid="matched-attempt-login">Free account banao, phir attempt karo</Link>)}</header>
  {d===undefined&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
  {d===null&&<section className="ch-card" data-testid="matched-shift-missing"><p className="ch-muted">Yeh {PAPER} abhi Matched mein nahi hai.</p></section>}
  {d&&!d.items.length&&<p className="ch-muted" data-testid="matched-shift-empty">Is {PAPER} mein koi match nahi mila.</p>}
  {d&&<div className="mx-items">{d.items.map((it,i)=><Item key={i} it={it} i={i}/>)}</div>}
 </>;
}

function ListPage({user}){
 usePageTitle('Matched');
 const [params,setParams]=useSearchParams();const tab=params.get('tab')==='mocks'?'mocks':'shifts';
 const {data:d,error,reload}=useMatchedList();
 return <>
  <Link className="breadcrumb" to={'/exams/'+HOME_EXAM} data-testid="matched-back"><ArrowLeft size={15}/>{PROFILE.key}</Link>
  <header className="ch-hero mx-hero"><span className="ch-kicker">{PROFILE.key.toUpperCase()} · MATCHED</span><h1>Matched</h1>
   <p>{PROFILE.key} 2027 ke woh sawaal jo hamare All India Test Series mein pehle aa chuke the: {PAPER} ke hisaab se, aur unke mock. Is paper par Rank nahi banta.</p></header>
  <ErrorBox error={error} retry={reload}/>
  {!d&&!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
  {d&&<>
   <div className="ch-subjects" role="tablist" aria-label="Matched">{[['shifts',MCQ_ONLY?'Papers':'Shifts',d.shifts.length],['mocks','Mocks',d.mocks.length]].map(([k,l,n])=>
    <button type="button" role="tab" key={k} aria-selected={tab===k} className={'ch-subject'+(tab===k?' is-on':'')} onClick={()=>setParams(k==='mocks'?{tab:k}:{})} data-testid={'matched-tab-'+k}>{l} · {n}</button>)}</div>
   {tab==='shifts'&&(d.shifts.length?<div className="mx-grid" data-testid="matched-shift-list">{d.shifts.map(s=><ShiftCard key={s.id} s={s}/>)}</div>
    :<section className="ch-card" data-testid="matched-no-shifts"><p className="ch-muted">{PROFILE.key} 2027 ke {MCQ_ONLY?'paper':'pehli shift'} ke baad yahan matched sawaal aayenge.</p></section>)}
   {tab==='mocks'&&(d.mocks.length?<div className="mx-grid" data-testid="matched-mock-list">{d.mocks.map(m=><MockCard key={m.id} m={m} user={user}/>)}</div>
    :<section className="ch-card" data-testid="matched-no-mocks"><p className="ch-muted">Matched mock jald aayenge.</p></section>)}
  </>}
 </>;
}

export default function Matched(){
 const {sid}=useParams();const {user}=useAuth();
 return <div className="container page ch-page mx-page" data-testid="matched-student-page">{sid?<ShiftPage sid={sid} user={user}/>:<ListPage user={user}/>}</div>;
}
