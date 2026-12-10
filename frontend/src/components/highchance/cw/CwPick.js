// High chance chapter-wise, "Sawaal khud chuno", step 2 of 2: the questions of the ticked chapters (from all the subjects), without
// options, each under its chapter; a tap ticks it (the paper size at most). The review box shows them chapter by chapter before the mock is made.
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {NONE,SHORT,timeLabel} from '../../../lib/choice';
import {hcMinutes,subjectList} from '../../../lib/highChance';
import {allChapters,hasPick,hasTick,pickedIds,togglePick} from '../../../lib/hcChapterwise';
import {QuestionCard,StepBar,subjectKey} from '../../choice/ChoiceParts';
import {ErrorBox} from '../../Shared';
import {CwReview} from './CwReview';

import {PROFILE} from '../../../lib/examProfile';
function useQuestions(subjects){
 const [qs,setQs]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0),want=subjects.join(',');
 useEffect(()=>{
  if(!want)return undefined;const c=new AbortController();setQs(null);setError('');
  Promise.all(want.split(',').map(s=>subjectList(s,c.signal))).then(l=>{if(!c.signal.aborted)setQs(new Map(l.flat().map(q=>[q.id,q])));})
   .catch(e=>{if(!c.signal.aborted&&e.name!=='AbortError')setError(e.message);});
  return()=>c.abort();
 },[want,tick]);
 return {qs,error,retry:()=>setTick(v=>v+1)};
}

export function CwPick({data,go,onMade,onStale}){
 const mine=allChapters(data).filter(c=>hasTick(c.id));
 const {qs,error,retry}=useQuestions([...new Set(mine.map(c=>c.subject))]);
 const [review,setReview]=useState(false),[full,setFull]=useState(false);
 useEffect(()=>{if(!mine.length)go('chapters');},[mine.length,go]);
 if(!mine.length)return null;
 if(error)return <ErrorBox error={error} retry={retry}/>;
 if(!qs)return <p className="ch-muted" data-testid="hc-cw-pick-loading"><Loader2 size={15} className="spin"/>Sawaal load ho rahe hain…</p>;
 const top=Math.min(PROFILE.paper,data.max_questions||PROFILE.paper),on=new Set(pickedIds()),counts={...NONE};
 const ids=mine.flatMap(c=>c.ids.filter(id=>on.has(id)).map(id=>{counts[c.subject]+=1;return id;}));
 const toggle=q=>setFull(togglePick(q.id,top)==='full');
 const body={mode:'chapter_pick',chapters:mine.map(c=>({subject:c.subject,key:c.key})),question_ids:ids};
 return <div className="ch-step hc-pick" data-testid="hc-cw-pick">
  <div className="ch-step-head"><span className="ch-kicker dark">Sawaal khud chuno · Step 2 of 2</span><h1 data-testid="hc-cw-pick-title">Sawaal chuno</h1>
   <p className="ch-step-sub">Aapke {mine.length} chune chapters ke sawaal. Options mock mein dikhenge.</p></div>
  {full&&<p className="ch-error" role="alert" data-testid="hc-cw-pick-full">Ek mock mein {top} se zyada sawaal nahi ho sakte.</p>}
  <div className="ch-list">{mine.map((c,n)=>{const list=c.ids.map(id=>qs.get(id)).filter(Boolean);
   return <React.Fragment key={c.id}><p className={'ch-subject-label is-'+subjectKey(c.subject)} data-testid={'hc-cw-pick-chapter-'+n}>{SHORT[c.subject]} · {c.name.toUpperCase()}</p>
    {list.map(q=><QuestionCard key={q.id} q={q} on={hasPick(q.id)} onToggle={toggle}/>)}</React.Fragment>;})}</div>
  <StepBar testId="hc-cw-pick-bar" big={`${ids.length} / ${top} sawaal`} small={ids.length?timeLabel(hcMinutes(counts,data.minutes_per_question)):'Sawaal par tap karke chuno'}
   label="Review dekho" disabled={!ids.length} onGo={()=>setReview(true)}/>
  <CwReview open={review} setOpen={setReview} body={body} per={data.minutes_per_question} stamp={data} onMade={onMade} onStale={onStale}/>
 </div>;
}
