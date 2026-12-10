// High chance chapter-wise, step 1 of 2: tick chapters. A subject at a time, or by name in all the subjects; "Sab chuno" for what is shown.
import React,{useState} from 'react';
import {Search,X} from 'lucide-react';
import {SHORT} from '../../../lib/choice';
import {allChapters,hasTick,setTicks} from '../../../lib/hcChapterwise';
import {StepBar,SubjectTabs,Tick,subjectKey} from '../../choice/ChoiceParts';
import {MCQ_ONLY} from '../../../lib/examProfile';

export const WAY={weightage:'Weightage mock',pick:'Sawaal khud chuno'};

function Row({c,showSubject}){
 const on=hasTick(c.id);
 return <button type="button" role="checkbox" aria-checked={on} className={'ch-row'+(on?' is-on is-'+subjectKey(c.subject):'')} onClick={()=>setTicks([c],!on)} data-testid={'hc-cw-chapter-'+c.n}>
  <Tick on={on} subject={c.subject}/>
  <span className="ch-row-body"><strong data-testid={`hc-cw-chapter-${c.n}-title`}>{c.name}</strong>
   <small>{showSubject&&<b className={'is-'+subjectKey(c.subject)}>{SHORT[c.subject]} · </b>}{c.total} sawaal{MCQ_ONLY?'':` · ${c.mcq} MCQ · ${c.numerical} numerical`}</small></span>
 </button>;
}

export function CwChapters({data,way,go}){
 const [subject,setSubject]=useState(''),[q,setQ]=useState('');
 const all=allChapters(data).map((c,n)=>({...c,n})),subs=data.subjects.filter(s=>s.chapters.length);
 const current=subs.find(s=>s.name===subject)||subs[0];
 const words=q.trim().toLowerCase();
 const rows=words?all.filter(c=>c.name.toLowerCase().includes(words)):all.filter(c=>c.subject===current?.name);
 const on=all.filter(c=>hasTick(c.id)),sum=on.reduce((n,c)=>n+c.total,0),every=rows.length>0&&rows.every(c=>hasTick(c.id));
 const without=subs.reduce((n,s)=>n+(s.without_chapter||0),0);
 return <div className="ch-step" data-testid="hc-cw-chapters">
  <div className="ch-step-head"><span className="ch-kicker dark">{WAY[way]} · Step 1 of 2</span><h1 data-testid="hc-cw-chapters-title">Chapters chuno</h1></div>
  <label className="ch-search" data-testid="hc-cw-search"><Search size={18} aria-hidden="true"/><input value={q} onChange={e=>setQ(e.target.value.slice(0,60))} placeholder="Chapter ka naam likho…" aria-label="Chapter ka naam likh kar dhoondo" data-testid="hc-cw-search-input"/>
   {q&&<button type="button" onClick={()=>setQ('')} aria-label="Search hatao" data-testid="hc-cw-search-clear"><X size={16}/></button>}</label>
  {words?<p className="ch-muted" data-testid="hc-cw-search-count">{rows.length?`${rows.length} chapter${rows.length===1?'':'s'} mile · saare subjects mein dhoonda`:'Is naam ka chapter nahi mila. Spelling dekh lo, ya subject se chapter chuno.'}</p>
   :current&&<SubjectTabs prefix="hc-cw-subject" value={current.name} onChange={setSubject} items={subs.map(s=>({subject:s.name,count:on.filter(c=>c.subject===s.name).length}))}/>}
  {rows.length>0&&<button type="button" className="ch-btn ghost hc-cw-all" onClick={()=>setTicks(rows,!every)} data-testid="hc-cw-select-all">{every?'Sab hatao':'Sab chuno'}{words?'':` · ${SHORT[current.name]}`}</button>}
  <div className="ch-list" data-testid="hc-cw-chapter-list">{rows.map(c=><Row key={c.id} c={c} showSubject={!!words}/>)}</div>
  {without>0&&<p className="ch-muted" data-testid="hc-cw-without">Jin {without} sawaalon ka chapter abhi nahi diya, woh chapter-wise mein nahi aate.</p>}
  <StepBar testId="hc-cw-chapters-bar" big={on.length?`${on.length} chapter${on.length===1?'':'s'} chune`:'Chapter chuno'} small={on.length?`${sum} sawaal in chapters mein`:'Kam se kam ek chapter tick karo'}
   label={way==='weightage'?'Ginti batao':'Sawaal chuno'} disabled={!on.length} onGo={()=>go('next')}/>
 </div>;
}
