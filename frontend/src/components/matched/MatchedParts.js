// Matched (students): one question as a shift document carries it, the shift and mock cards of the list.
import React from 'react';
import {Link} from 'react-router-dom';
import {MathText} from '../QuestionContent';
import {SUBJECT_SHORT,shiftName} from '../../lib/matched';
import {PROFILE} from '../../lib/examProfile';

export function Pics({list,testId}){
 if(!list?.length)return null;
 return <div className="mx-pics" data-testid={testId}>{list.map((p,i)=>{const x=typeof p==='string'?{url:p}:p;
  return <img key={i} src={x.url} width={x.w} height={x.h} alt={'Picture '+(i+1)} loading="lazy"/>;})}</div>;
}

const LETTERS='ABCDEF';
export function QuestionBlock({q,answer=false,testId}){
 if(!q)return null;
 const right=q.correct!=null?(typeof q.correct==='number'?LETTERS[q.correct-1]:q.correct):null;
 return <div className="mx-q" data-testid={testId}>
  {q.text&&<MathText text={q.text}/>}
  <Pics list={q.images} testId={testId+'-pics'}/>
  {answer&&(right||q.answer)&&<p className="mx-answer" data-testid={testId+'-answer'}><b>Sahi jawab:</b> {right?`(${right})${q.options?.[LETTERS.indexOf(right)]?' '+q.options[LETTERS.indexOf(right)]:''}`:q.answer}</p>}
  {answer&&(q.solution||q.solution_images?.length)&&<div className="mx-solution" data-testid={testId+'-solution'}><b>Solution</b>{q.solution&&<MathText text={q.solution}/>}<Pics list={q.solution_images} testId={testId+'-solution-pics'}/></div>}
 </div>;
}

export function Subjects({counts,testId}){
 const rows=Object.entries(counts||{}).filter(([,n])=>n>0);
 return rows.length?<span className="mx-subjects" data-testid={testId}>{rows.map(([s,n])=><span key={s} className={'mx-sub is-'+s.toLowerCase()}>{SUBJECT_SHORT[s]||s} {n}</span>)}</span>:null;
}

const ORIGIN={memory:'Memory-based paper',nta:'Asli paper (NTA)'};
export function Origin({origin,testId}){
 return ORIGIN[origin]?<span className={'mx-origin is-'+origin} data-testid={testId}>{ORIGIN[origin]}</span>:null;
}

export function Sections({counts,testId}){
 const rows=Object.entries(counts||{}).filter(([s,n])=>s&&n>0).sort((a,b)=>b[1]-a[1]);
 return rows.length?<p className="mx-sections" data-testid={testId}>{rows.map(([s,n])=><span key={s}>{s} <b>{n}</b></span>)}</p>:null;
}

export function ShiftCard({s}){
 return <Link to={'/matched/'+s.id} className="ch-card mx-card" data-testid={'matched-shift-card-'+s.id}>
  <span className="mx-card-kicker">{PROFILE.key.toUpperCase()} {s.id.slice(0,4)}</span><b>{shiftName(s.id)}</b>
  <Origin origin={s.origin} testId={'matched-shift-origin-'+s.id}/>
  <span className="mx-big" data-testid={'matched-shift-count-'+s.id}>{s.matched}{s.asked>=s.matched?<small> of {s.asked} matched</small>:<small> matched</small>}</span>
  <Subjects counts={s.subjects} testId={'matched-shift-subjects-'+s.id}/>
 </Link>;
}

export function MockCard({m,user}){
 const total=Object.values(m.counts||{}).reduce((a,b)=>a+b,0);
 return <article className="ch-card mx-card" data-testid={'matched-mock-card-'+m.id}>
  <span className="mx-card-kicker">MOCK {m.number}</span><b>{m.title||'Matched Mock '+m.number}</b>
  <small className="ch-muted" data-testid={'matched-mock-shifts-'+m.id}>{(m.shifts||[]).map(x=>shiftName(x,true)).join(' · ')}</small>
  <Subjects counts={m.counts} testId={'matched-mock-subjects-'+m.id}/>
  <span className="ch-muted">{total} sawaal · {m.minutes} min · +4 / −1</span>
  {!m.paper_id?<span className="ch-muted">Is mock ka paper jald yahan khulega</span>
   :user?<Link className="ch-btn" to={'/sets/'+m.paper_id} state={{returnTo:'/matched?tab=mocks'}} data-testid={'matched-mock-start-'+m.id}>Mock do</Link>
   :<Link className="ch-btn" to="/login" data-testid={'matched-mock-login-'+m.id}>Free account banao, phir mock do</Link>}
 </article>;
}
