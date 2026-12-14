// High chance chapter-wise, Weightage mock, step 2 of 2: only the count, for the whole paper or subject by subject. Each ticked
// chapter gives its share of the questions (by how many it has); "Zyada ×2" doubles a chapter's share. The review box shows the exact parts.
import React,{useEffect,useState} from 'react';
import {Flame} from 'lucide-react';
import {MARKS,SHORT,SUBJECTS,timeLabel,totalOf} from '../../../lib/choice';
import {hcMinutes} from '../../../lib/highChance';
import {allChapters,askOf,hasMore,hasTick,setAsk,toggleMore} from '../../../lib/hcChapterwise';
import {StepBar,subjectKey} from '../../choice/ChoiceParts';
import {Stepper} from '../HcParts';
import {CwReview} from './CwReview';

import {PROFILE,QUICK_COUNTS,TINY as TINY_NAMES} from '../../../lib/examProfile';
const QUICK=[10,...QUICK_COUNTS],TINY=TINY_NAMES;

function Zyada({mine}){
 if(mine.length<2)return null;
 return <section className="ch-card" data-testid="hc-cw-more"><p className="ch-muted ch-sh-hint"><Flame size={15} aria-hidden="true"/>Kisi chapter par zyada practice chahiye? Uske naam par tap karo: "Zyada ×2" us chapter ka hissa doguna kar deta hai (kam se kam 1 sawaal).</p>
  <div className="ch-more">{mine.map(c=>{const on=hasMore(c.id);return <button type="button" key={c.id} role="switch" aria-checked={on} className={'ch-more-chip'+(on?' is-on':'')} onClick={()=>toggleMore(c.id)} data-testid={'hc-cw-more-'+c.n}>
   <Flame size={14} aria-hidden="true"/><span>{c.name}</span>{on&&<b>Zyada ×2</b>}</button>;})}</div></section>;
}

/** The subjects' share before the review (for the bar's time only; the review box gives the exact parts). */
function guess(total,mine){
 const w=Object.fromEntries(SUBJECTS.map(s=>[s,mine.filter(c=>c.subject===s).reduce((n,c)=>n+c.total*(hasMore(c.id)?2:1),0)])),all=totalOf(w)||1;
 return Object.fromEntries(SUBJECTS.map(s=>[s,Math.round(total*w[s]/all)]));
}

export function CwCount({data,go,onMade,onStale}){
 const mine=allChapters(data).map((c,n)=>({...c,n})).filter(c=>hasTick(c.id));
 const [review,setReview]=useState(false);
 useEffect(()=>{if(!mine.length)go('chapters');},[mine.length,go]);
 if(!mine.length)return null;
 const a=askOf(),per=data.minutes_per_question,top=Math.min(PROFILE.paper,data.max_questions||PROFILE.paper),zy=mine.filter(c=>hasMore(c.id));
 const has=Object.fromEntries(SUBJECTS.map(s=>[s,mine.filter(c=>c.subject===s).reduce((n,c)=>n+c.total,0)])),subs=SUBJECTS.filter(s=>has[s]);
 const least=Math.max(1,zy.length),most=Math.max(least,Math.min(top,totalOf(has)));
 const total=Math.min(most,Math.max(least,a.total));
 const counts=Object.fromEntries(SUBJECTS.map(s=>[s,Math.min(a.counts[s]||0,has[s])])),asked=a.split?totalOf(counts):total;
 const shown=a.split?counts:guess(total,mine),minutes=hcMinutes(shown,per);
 const body={mode:'weightage',chapters:mine.map(c=>({subject:c.subject,key:c.key})),...(a.split?{counts}:{total}),...(zy.length?{more:zy.map(c=>({subject:c.subject,key:c.key}))}:{})};
 return <div className="ch-step" data-testid="hc-cw-count">
  <div className="ch-step-head"><span className="ch-kicker dark">Weightage mock · Step 2 of 2</span><h1 data-testid="hc-cw-count-title">Kitne sawaal?</h1>
   <p className="ch-step-sub">Aapke {mine.length} chune chapters se. Jis chapter mein zyada sawaal hain, usse zyada aayenge.</p></div>
  <div className="ch-quick" role="group" aria-label="Ginti kaise">{[[false,'Poora paper'],[true,'Subject-wise']].map(([v,l])=><button type="button" key={l} className={'ch-chip'+(a.split===v?' is-on':'')} aria-pressed={a.split===v}
   onClick={()=>setAsk({split:v})} data-testid={'hc-cw-split-'+(v?'subject':'all')}>{l}</button>)}</div>
  {!a.split?<section className="ch-card ch-sh-total" data-testid="hc-cw-total"><div className="ch-sh-head"><div className="ch-sh-name"><strong>Poora paper · kitne sawaal</strong>
    <small data-testid="hc-cw-total-note">lagbhag {timeLabel(minutes)} · {total*MARKS.correct} marks · {least} se {most} tak</small></div>
    <Stepper testId="hc-cw-total" label="Poore mock ke sawaal" value={total} least={least} most={most} onChange={n=>setAsk({total:n})}/></div>
   <div className="ch-quick">{QUICK.filter(q=>q>=least&&q<=most).map(q=><button type="button" key={q} className={'ch-chip'+(total===q?' is-on':'')} aria-pressed={total===q} onClick={()=>setAsk({total:q})} data-testid={'hc-cw-quick-'+q}>{q}</button>)}</div></section>
   :subs.map(s=><section key={s} className={'ch-card ch-sh-subject is-'+subjectKey(s)} data-testid={'hc-cw-subject-count-'+subjectKey(s)}><div className="ch-sh-head"><div className="ch-sh-name"><strong>{SHORT[s]}</strong>
    <small>{mine.filter(c=>c.subject===s).length} chapters · {has[s]} sawaal</small></div>
    <Stepper testId={'hc-cw-count-'+subjectKey(s)} label={SHORT[s]+' ke sawaal'} value={counts[s]} least={0} most={Math.min(has[s],counts[s]+top-asked)} onChange={n=>setAsk({counts:{...counts,[s]:n}})}/></div></section>)}
  <Zyada mine={mine}/>
  <StepBar testId="hc-cw-count-bar" big={asked?`${asked} sawaal · ${a.split?'':'lagbhag '}${timeLabel(minutes)}`:'Ginti batao'} small={asked?(a.split?subs.map(s=>`${TINY[s]} ${counts[s]}`).join(' · '):'Har chapter ka hissa review mein'):'Kam se kam ek sawaal maango'}
   label="Review dekho" disabled={!asked} onGo={()=>setReview(true)}/>
  <CwReview open={review} setOpen={setReview} body={body} per={per} stamp={data} onMade={onMade} onStale={onStale}/>
 </div>;
}
