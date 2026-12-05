// BITSAT's main page, as the app draws it (5 Dec shots): a navy hero with the planet and arrow, three counts, PRACTICE (its
// sections) and YOUR PROGRESS (results). Same data and links as every exam page; only BITSAT uses this look (bitsat-look.css).
import React from 'react';
import {Link} from 'react-router-dom';
import {BookOpen,ChartNoAxesColumn,ChevronLeft,ChevronRight,ClipboardList} from 'lucide-react';
import {BitsatArt} from './score200/parts';
import {OwnerHiddenNote} from '../components/exams/ExamNavigation';
import {Skeleton} from '../components/ui/skeleton';

const ICONS={chapters:BookOpen,mocks:ClipboardList,pyq:ClipboardList};
const plural=(n,one,many)=>`${n} ${n===1?one:many}`;

const Row=({to,Icon,title,text,count,testId})=><Link to={to} className="xb-row" data-testid={testId}>
 <span className="xb-row-icon" aria-hidden="true"><Icon size={26} strokeWidth={1.6}/></span>
 <span className="xb-row-main"><b data-testid={testId+'-title'}>{title}</b><span data-testid={testId+'-description'}>{text}</span></span>
 <span className="xb-row-end">{count&&<small data-testid={testId+'-count'}>{count}</small>}<ChevronRight size={20}/></span>
</Link>;

export default function BitsatHub({exam,data}){
 const sections=data?.sections;
 const tests=(sections||[]).reduce((a,s)=>a+(s.live_count||0),0);
 return <div className="xb-bitsat xb-hub" data-testid="exam-hub-page">
  <section className="xb-hero"><BitsatArt/><div className="xb-wrap">
   <Link to="/home" className="xb-back" aria-label="Back to Home" data-testid="bitsat-back"><ChevronLeft size={22}/></Link>
   <p className="xb-kick" data-testid="exam-hub-eyebrow">BITSAT · ALL-IN-ONE</p>
   <h1 className="xb-title" data-testid="exam-hub-title">BITSAT.</h1>
   <p className="xb-tag">Beyond JEE</p>
   <p className="xb-meta" data-testid="exam-hub-description">Full syllabus test series / PYQs / Chapter-wise</p>
  </div></section>
  <div className="xb-wrap">
   {data&&!data.shown&&<OwnerHiddenNote exam={data}/>}
   <div className="xb-stats" data-testid="bitsat-stats">
    <div><strong data-testid="bitsat-stat-tests">{sections?tests:'—'}</strong><span>{tests===1?'Test':'Tests'}</span></div>
    <div><strong data-testid="bitsat-stat-subjects">{exam.subjects?.length||5}</strong><span>Subjects</span></div>
    <div><strong data-testid="bitsat-stat-sections">{sections?sections.length:'—'}</strong><span>{sections?.length===1?'Section':'Sections'}</span></div>
   </div>
   <p className="xb-label">Practice</p>
   {!sections?<div data-testid="exam-hub-sections-loading"><Skeleton className="h-24"/></div>:<div className="xb-list" data-testid="exam-hub-card-grid">
    {sections.map(s=><Row key={s.id} to={s.series_path||`/exams/bitsat/${s.slug}`} Icon={ICONS[s.kind]||ClipboardList} title={s.name}
     text={s.description||(s.kind==='chapters'?'Choose a subject, pick a chapter and build understanding.':`${s.live_count} live test${s.live_count===1?'':'s'}`)}
     count={plural(s.live_count||0,'test','tests')} testId={'exam-hub-card-'+s.slug}/>)}
    {!sections.length&&<p className="xb-empty" data-testid="exam-hub-no-sections">Tests for BITSAT will appear here as soon as they go live.</p>}
   </div>}
   <p className="xb-label">Your progress</p>
   <div className="xb-list"><Row to="/exams/bitsat/results" Icon={ChartNoAxesColumn} title="Results & history" text="Every attempt, saved answers and released solutions." testId="exam-hub-card-results"/></div>
   <p className="xb-foot">Each paper follows its own timing and marking rules. Your progress stays saved when you leave.</p>
  </div>
 </div>;
}
