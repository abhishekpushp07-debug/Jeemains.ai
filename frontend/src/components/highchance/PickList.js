// High chance, one subject's "Sawaal khud chuno": the list without options, each under its chapter's name; a tap ticks it (the paper size at most).
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {NONE,SHORT,timeLabel} from '../../lib/choice';
import {hcMinutes,subjectList} from '../../lib/highChance';
import {QuestionCard,StepBar,subjectKey} from '../choice/ChoiceParts';
import {ErrorBox} from '../Shared';
import {MockSheet} from './HcParts';

import {PROFILE} from '../../lib/examProfile';
export function PickList({bank,subject,onMade}){
 const [list,setList]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0),[on,setOn]=useState([]),[sheet,setSheet]=useState(false),[full,setFull]=useState(false),[stale,setStale]=useState(false);
 useEffect(()=>{
  const c=new AbortController();setList(null);setError('');
  subjectList(subject,c.signal).then(x=>{if(!c.signal.aborted)setList(x);}).catch(e=>{if(!c.signal.aborted&&e.name!=='AbortError')setError(e.message);});
  return()=>c.abort();
 },[subject,tick]);
 if(error)return <ErrorBox error={error} retry={()=>setTick(v=>v+1)}/>;
 if(!list)return <p className="ch-muted" data-testid="hc-pick-loading"><Loader2 size={15} className="spin"/>Sawaal load ho rahe hain…</p>;
 const top=Math.min(PROFILE.paper,bank.max_questions||PROFILE.paper);
 const toggle=q=>setOn(v=>{if(v.includes(q.id)){setFull(false);return v.filter(x=>x!==q.id);}if(v.length>=top){setFull(true);return v;}return [...v,q.id];});
 const ids=list.filter(q=>on.includes(q.id)).map(q=>q.id),counts={...NONE,[subject]:ids.length};
 let last='';
 return <div className="hc-pick" data-testid="hc-pick">
  {full&&<p className="ch-error" role="alert" data-testid="hc-pick-full">Ek mock mein {top} se zyada sawaal nahi ho sakte.</p>}
  {stale&&<p className="ch-error" role="alert" data-testid="hc-pick-stale">Chune hue kuch sawaal ab list mein nahi rahe. List taaza kar di gayi hai; baaki chune hue waise hi hain. Dobara "Mock banao" dabaiye.</p>}
  <div className="ch-list">{list.map(q=>{const head=q.chapter!==last;last=q.chapter;
   return <React.Fragment key={q.id}>{head&&<p className={'ch-subject-label is-'+subjectKey(subject)} data-testid={'hc-chapter-'+q.number}>{q.chapter.toUpperCase()}</p>}
    <QuestionCard q={q} on={on.includes(q.id)} onToggle={toggle}/></React.Fragment>;})}</div>
  <StepBar testId="hc-pick-bar" big={`${ids.length} / ${top} sawaal`} small={ids.length?`${SHORT[subject]} · ${timeLabel(hcMinutes(counts,bank.minutes_per_question))}`:'Sawaal par tap karke chuno'}
   label="Mock banao" disabled={!ids.length} onGo={()=>{setStale(false);setSheet(true);}}/>
  <MockSheet open={sheet} setOpen={setSheet} bank={bank} body={{mode:'pick',subject,question_ids:ids}} counts={counts} onMade={onMade} onStale={()=>{setSheet(false);setStale(true);setTick(v=>v+1);}} testId="hc-pick-sheet"/>
 </div>;
}
