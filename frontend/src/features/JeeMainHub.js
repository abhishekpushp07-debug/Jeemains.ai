// JEE Main's page, as the app draws it (5 Dec shot): back, EXAM / JEE Main, the pink High chance banner, a two-column grid
// (its sections, PHY / CHEM / MATHS 300 with the HIGH CHANCE ribbon, AITS) and rows for results. Same data and links as before.
import React from 'react';
import {Link} from 'react-router-dom';
import {ArrowRight,Atom,BookOpen,Calculator,CalendarCheck,ChevronLeft,ChevronRight,ClipboardList,FileCheck,FlaskConical,History,ListChecks,Target} from 'lucide-react';
import {OwnerHiddenNote} from '../components/exams/ExamNavigation';
import {Skeleton} from '../components/ui/skeleton';
import {SUBJECTS} from '../lib/choice';
import {isOpen,useHcBank} from '../lib/highChance';
import {useCwOpen} from '../lib/hcChapterwise';
import {isGlimpse} from '../lib/api';
import {useMatchedList} from '../lib/matched';
import {JEE_SERIES_DAYS} from '../lib/exams';
import '../jee-hub.css';

const KIND={pyq:['PYQ','PYQ papers',FileCheck],chapters:['Chapter wise','Chapter-wise practice',BookOpen]};
const HC={Physics:['PHY 300',Atom],Chemistry:['CHEM 300',FlaskConical],Mathematics:['MATHS 300',Calculator]};

const Tile=({to,Icon,title,text,ribbon,testId})=>{
 const body=<><span className="jh-ico" aria-hidden="true"><Icon size={22} strokeWidth={1.6}/></span>{ribbon&&<span className="jh-ribbon" aria-hidden="true">HIGH CHANCE</span>}
  <b data-testid={testId+'-title'}>{title}</b><span className="jh-sub" data-testid={testId+'-description'}>{text}{to&&<ChevronRight size={14} aria-hidden="true"/>}</span></>;
 return to?<Link to={to} className="jh-tile" data-testid={testId}>{body}</Link>:<span className="jh-tile is-soon" aria-disabled="true" data-testid={testId}>{body}</span>;
};
const Row=({to,Icon,title,testId})=><Link to={to} className="jh-row" data-testid={testId}><Icon size={18} aria-hidden="true"/><b>{title}</b><ChevronRight size={18} aria-hidden="true"/></Link>;

function Section({s,exam}){
 const [title,text,Icon]=s.series_path?['AITS',`${JEE_SERIES_DAYS} mocks`,CalendarCheck]:KIND[s.kind]||[s.name,`${s.live_count} live test${s.live_count===1?'':'s'}`,ClipboardList];
 return <Tile to={s.series_path||`/exams/${exam}/${s.slug}`} Icon={Icon} title={title} text={text} testId={'exam-hub-card-'+s.slug}/>;
}

// Matched shows once something is published, unless the owner holds Home's card Off (a rehearsal).
function MatchedRow(){
 const {data:d}=useMatchedList();
 if(!d||d.card==='off'||!(d.shifts.length||d.mocks.length))return null;
 return <Row to="/matched" Icon={ListChecks} title="Matched" testId="exam-hub-card-matched"/>;
}

export default function JeeMainHub({exam,data}){
 const sections=data?.sections,glimpse=isGlimpse();
 const {data:bank}=useHcBank(!glimpse);const cw=useCwOpen(!glimpse);  // the bank needs sign-in; the signed-out glimpse shows the tiles without asking
 const all=bank&&SUBJECTS.every(s=>isOpen(bank,s));
 const plain=(sections||[]).filter(s=>!s.series_path),series=(sections||[]).filter(s=>s.series_path);
 const big=<><span className="jh-hc-ico" aria-hidden="true"><Target size={24}/></span><span className="jh-hc-text"><strong>High chance questions</strong><small>questions based on highly repetitive concepts</small>
  {!all&&<em className="jh-hc-soon" data-testid="hc-strip-state">JALD AA RAHA HAI</em>}</span>
  {all&&<><span className="jh-hc-go" aria-hidden="true"><ArrowRight size={18}/></span><em className="sr-only" data-testid="hc-strip-state">MOCK BANAO</em></>}</>;
 return <div className="jh-hub" data-testid="exam-hub-page">
  <header className="jh-head"><Link to="/home" className="jh-back" aria-label="Back to Home" data-testid="jee-hub-back"><ChevronLeft size={22}/></Link>
   <div><p className="jh-kick" data-testid="exam-hub-eyebrow">EXAM</p><h1 className="jh-title" data-testid="exam-hub-title">{exam.name}</h1></div></header>
  {data&&!data.shown&&<OwnerHiddenNote exam={data}/>}
  <div data-testid="hc-strip">
   {all?<Link to="/high-chance" className="jh-hc" data-testid="hc-strip-big">{big}</Link>:<span className="jh-hc" aria-disabled="true" data-testid="hc-strip-big">{big}</span>}
   {!sections?<div className="jh-grid" data-testid="exam-hub-sections-loading">{[1,2,3,4].map(n=><Skeleton key={n} className="h-36"/>)}</div>:<div className="jh-grid" data-testid="exam-hub-card-grid">
    {plain.map(s=><Section key={s.id} s={s} exam={exam.slug}/>)}
    {SUBJECTS.map(s=>{const [title,Icon]=HC[s],open=isOpen(bank,s);
     return <Tile key={s} to={open?'/high-chance?subject='+s.toLowerCase():null} Icon={Icon} title={title} text={open?'high chance · high repetitive concepts':'Jald aa raha hai'} ribbon testId={'hc-strip-'+s.toLowerCase()}/>;})}
    {series.map(s=><Section key={s.id} s={s} exam={exam.slug}/>)}
   </div>}
  </div>
  {sections&&!sections.length&&<p className="jh-empty" data-testid="exam-hub-no-sections">Tests for {exam.name} will appear here as soon as they go live.</p>}
  <div className="jh-rows">
   <Row to={`/exams/${exam.slug}/results`} Icon={History} title="Results & history" testId="exam-hub-card-results"/>
   {cw===true&&<Row to="/high-chance" Icon={History} title="Mere High chance mocks" testId="jee-hub-hc-mine"/>}
   <MatchedRow/>
  </div>
 </div>;
}
