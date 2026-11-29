// Student Choice, "Random sawaal": the student ticks chapters and only says how many questions (a total, or so many of each
// subject). jeelive.ai draws them at random from those chapters, new questions first; a chapter marked "zyada" gives more.
import React,{useEffect,useRef,useState} from 'react';
import {Check,Flame,Loader2} from 'lucide-react';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../ui/dialog';
import {MARKS,SHORT,SUBJECTS,chosenChapters,hasMore,makePaper,minutesFor,shareTotal,splitMinutes,timeLabel,toggleMore,totalOf,uuid} from '../../lib/choice';
import {Makeup,StepBar,subjectKey} from './ChoiceParts';

const QUICK=[15,30,45,60,75],TINY={Physics:'Phy',Chemistry:'Chem',Mathematics:'Maths'};

function Stepper({value,least,most,onChange,testId,label}){
 const btn=d=><button type="button" key={d} disabled={d<0?value<=least:value>=most} onClick={()=>onChange(Math.max(least,Math.min(most,value+d)))}
  aria-label={`${label}: ${Math.abs(d)} ${d<0?'kam':'aur'}`} data-testid={`${testId}-${d<0?'minus':'plus'}-${Math.abs(d)}`}>{d<0?'−':'+'}{Math.abs(d)}</button>;
 return <div className="ch-stepper" role="group" aria-label={label}>{btn(-5)}{btn(-1)}<output data-testid={testId+'-value'}>{value}</output>{btn(1)}{btn(5)}</div>;
}

function SubjectCard({s,count,most,minutes,weigh,onChange}){
 const key=subjectKey(s.name);
 return <section className={'ch-card ch-sh-subject is-'+key} data-testid={'choice-shuffle-'+key}>
  <div className="ch-sh-head"><div className="ch-sh-name"><strong>{SHORT[s.name]}</strong>
    <small data-testid={`choice-shuffle-${key}-has`}>{s.chapters.length} chapter{s.chapters.length===1?'':'s'} · {s.has} sawaal{count?` · ${timeLabel(minutes)}`:''}</small></div>
   <Stepper testId={'choice-shuffle-'+key} label={SHORT[s.name]+' ke sawaal'} value={count} least={0} most={most} onChange={onChange}/></div>
  {weigh&&s.chapters.length>1&&<div className="ch-more" data-testid={`choice-shuffle-${key}-more`}>{s.chapters.map(c=>{const on=hasMore(c.id);
   return <button type="button" key={c.id} role="switch" aria-checked={on} className={'ch-more-chip'+(on?' is-on':'')} onClick={()=>toggleMore(c.id)} data-testid={'choice-more-'+c.id}>
    <Flame size={14} aria-hidden="true"/><span>{c.title}</span>{on&&<b>zyada</b>}</button>;})}</div>}
 </section>;
}

function Review({open,setOpen,bank,body,marked,onMade}){
 const [busy,setBusy]=useState(false),[error,setError]=useState('');const asked=useRef({body:'',key:''});
 async function make(){
  const text=JSON.stringify(body);if(busy)return;
  if(asked.current.body!==text)asked.current={body:text,key:uuid()};
  setBusy(true);setError('');
  try{onMade(await makePaper(body,asked.current.key));}
  catch(e){setError(e.message||'Paper ban nahi paaya. Dobara try karo.');setBusy(false);}
 }
 return <Dialog open={open} onOpenChange={v=>{if(!busy)setOpen(v);}}><DialogContent className="ch-dialog" data-testid="choice-shuffle-sheet">
  <DialogHeader><DialogTitle>Aapka paper</DialogTitle><DialogDescription>Sawaal aapke chune chapters se random aayenge. Paper Physics, Chemistry, Maths ke order mein banega.</DialogDescription></DialogHeader>
  <Makeup testId="choice-shuffle-makeup" counts={body.counts} bank={bank}/>
  <p className="ch-muted" data-testid="choice-shuffle-rule">Poore {totalOf(body.counts)*MARKS.correct} marks. Sahi jawab +{MARKS.correct}, galat {MARKS.wrong}, chhoda hua 0.{marked?` ${marked} chapter${marked===1?'':'s'} "zyada": unse zyada sawaal aayenge.`:''}</p>
  {error&&<p className="ch-error" role="alert" data-testid="choice-shuffle-error">{error}</p>}
  <button type="button" className="ch-btn ch-btn-lg" disabled={busy} onClick={make} data-testid="choice-shuffle-make">{busy?<Loader2 size={18} className="spin"/>:<Check size={18}/>}Haan, paper banao</button>
  <button type="button" className="ch-btn ghost" disabled={busy} onClick={()=>setOpen(false)} data-testid="choice-shuffle-back">Ginti badlo</button>
 </DialogContent></Dialog>;
}

export function ShuffleCounts({bank,go,onMade}){
 const ticked=new Set(chosenChapters());
 const mine=bank.subjects.map(s=>{const chapters=s.chapters.filter(c=>ticked.has(c.id));return {name:s.name,chapters,has:chapters.reduce((n,c)=>n+c.count,0)};}).filter(s=>s.chapters.length);
 const [asked,setAsked]=useState(null),[review,setReview]=useState(false);
 useEffect(()=>{if(!mine.length)go('chapters');},[mine.length,go]);
 if(!mine.length)return null;
 const room=Object.fromEntries(SUBJECTS.map(s=>[s,Math.min(mine.find(x=>x.name===s)?.has||0,bank.max_per_subject??Infinity)]));
 const most=Math.min(bank.max_questions,totalOf(room)),base=asked||shareTotal(Math.min(30,most),room);
 const counts=Object.fromEntries(SUBJECTS.map(s=>[s,Math.min(base[s]||0,room[s])]));
 const total=totalOf(counts),per=bank.minutes_per_question,share=splitMinutes(counts,per),weigh=bank.shuffle_more===true;
 const live=mine.filter(s=>counts[s.name]);
 const more=weigh?Object.fromEntries(live.map(s=>[s.name,s.chapters.filter(c=>hasMore(c.id)).map(c=>c.id)]).filter(([,ids])=>ids.length)):{};
 const marked=Object.values(more).reduce((n,ids)=>n+ids.length,0);
 const body={mode:'shuffle',counts,chapters:Object.fromEntries(live.map(s=>[s.name,s.chapters.map(c=>c.id)])),...(marked?{more}:{})};
 const none=SUBJECTS.filter(s=>!mine.some(x=>x.name===s));
 return <div className="ch-step" data-testid="choice-shuffle-screen">
  <div className="ch-step-head"><span className="ch-kicker dark">Student Choice · Step 2 of 2</span><h1 data-testid="choice-shuffle-title">Random sawaal</h1>
   <p className="ch-step-sub" data-testid="choice-shuffle-intro">Bas ginti batao. Aapke {mine.reduce((n,s)=>n+s.chapters.length,0)} chune chapters se random sawaal aa jayenge.</p></div>
  <section className="ch-card ch-sh-total" data-testid="choice-shuffle-total">
   <div className="ch-sh-head"><div className="ch-sh-name"><strong>Poora paper · kitne sawaal</strong>
     <small data-testid="choice-shuffle-total-note">{timeLabel(minutesFor(counts,per))} · {total*MARKS.correct} marks · {most} tak</small></div>
    <Stepper testId="choice-shuffle-all" label="Poore paper ke sawaal" value={total} least={1} most={most} onChange={n=>setAsked(shareTotal(n,room))}/></div>
   <div className="ch-quick">{QUICK.filter(q=>q<=most).map(q=><button type="button" key={q} className={'ch-chip'+(total===q?' is-on':'')} aria-pressed={total===q}
    onClick={()=>setAsked(shareTotal(q,room))} data-testid={'choice-shuffle-quick-'+q}>{q}</button>)}</div>
  </section>
  {weigh&&mine.some(s=>s.chapters.length>1)&&<p className="ch-muted ch-sh-hint" data-testid="choice-shuffle-more-hint"><Flame size={15} aria-hidden="true"/>Kisi chapter par zyada practice chahiye? Uske naam par tap karo: us subject ke kam se kam aadhe sawaal "zyada" wale chapters se aayenge.</p>}
  {mine.map(s=><SubjectCard key={s.name} s={s} count={counts[s.name]} minutes={share[s.name]} weigh={weigh}
   most={Math.min(room[s.name],counts[s.name]+bank.max_questions-total)} onChange={n=>setAsked({...counts,[s.name]:n})}/>)}
  {none.length>0&&<p className="ch-muted" data-testid="choice-shuffle-none">{none.map(s=>SHORT[s]).join(' aur ')} ka koi chapter nahi chuna hai, isliye wahan se sawaal nahi aayenge.</p>}
  <p className="ch-muted" data-testid="choice-shuffle-new">Jo sawaal aap pehle kisi Student Choice paper mein kar chuke ho, woh tabhi aate hain jab naye kam padein.</p>
  <StepBar testId="choice-shuffle-bar" big={total?`${total} sawaal · ${timeLabel(minutesFor(counts,per))}`:'Ginti batao'}
   small={total?live.map(s=>`${TINY[s.name]} ${counts[s.name]}`).join(' · '):'Kam se kam ek sawaal maango'} label="Paper banao" disabled={!total} onGo={()=>setReview(true)}/>
  <Review open={review} setOpen={setReview} bank={bank} body={body} marked={marked} onMade={onMade}/>
 </div>;
}
