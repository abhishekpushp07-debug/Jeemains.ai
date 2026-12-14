// Student Choice, "Random sawaal": the student ticks chapters and only says how many questions (a total, or so many of each
// subject). jeelive.ai draws them at random from those chapters, new questions first; a chapter marked "Zyada ×2" has twice the chance;
// with "pakki ginti" On a chapter can give exactly so many questions (it then gives none of the random ones).
import React,{useEffect,useRef,useState} from 'react';
import {Check,Flame,Loader2} from 'lucide-react';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../ui/dialog';
import {MARKS,NONE,SHORT,SUBJECTS,chosenChapters,fixedOf,hasMore,makePaper,minutesFor,setFixed,shareTotal,splitMinutes,timeLabel,toggleMore,totalOf,uuid} from '../../lib/choice';
import {Makeup,StepBar,subjectKey} from './ChoiceParts';

import {SUBJECT_ORDER,QUICK_COUNTS,TINY as TINY_NAMES} from '../../lib/examProfile';
const QUICK=QUICK_COUNTS,TINY=TINY_NAMES;

function Stepper({value,least,most,onChange,testId,label}){
 const btn=d=><button type="button" key={d} disabled={d<0?value<=least:value>=most} onClick={()=>onChange(Math.max(least,Math.min(most,value+d)))}
  aria-label={`${label}: ${Math.abs(d)} ${d<0?'kam':'aur'}`} data-testid={`${testId}-${d<0?'minus':'plus'}-${Math.abs(d)}`}>{d<0?'−':'+'}{Math.abs(d)}</button>;
 return <div className="ch-stepper" role="group" aria-label={label}>{btn(-5)}{btn(-1)}<output data-testid={testId+'-value'}>{value}</output>{btn(1)}{btn(5)}</div>;
}

function MoreChip({c}){
 const on=hasMore(c.id);
 return <button type="button" role="switch" aria-checked={on} className={'ch-more-chip'+(on?' is-on':'')} onClick={()=>toggleMore(c.id)} data-testid={'choice-more-'+c.id}>
  <Flame size={14} aria-hidden="true"/><span>{c.title}</span>{on&&<b>Zyada ×2</b>}</button>;
}

function ChapterRow({c,chip,most}){
 const n=fixedOf(c.id);
 return <div className={'ch-fixed-row'+(n?' is-fixed':'')} data-testid={'choice-exact-row-'+c.id}>
  <div className="ch-fixed-name"><span>{c.title}</span>
   <small data-testid={`choice-exact-${c.id}-state`}>{n?`Pakki ginti: theek ${n} sawaal`:`Random se · ${c.count} sawaal`}</small></div>
  {chip&&!n?<MoreChip c={c}/>:null}
  <Stepper testId={'choice-exact-'+c.id} label={c.title+' ki pakki ginti'} value={n} least={0} most={most(c)} onChange={v=>setFixed(c.id,v)}/>
 </div>;
}

function SubjectCard({s,count,least,most,minutes,weigh,exact,fixedMost,onChange}){
 const key=subjectKey(s.name),free=s.chapters.filter(c=>!exact||!fixedOf(c.id)),chip=weigh&&free.length>1;
 return <section className={'ch-card ch-sh-subject is-'+key} data-testid={'choice-shuffle-'+key}>
  <div className="ch-sh-head"><div className="ch-sh-name"><strong>{SHORT[s.name]}</strong>
    <small data-testid={`choice-shuffle-${key}-has`}>{s.chapters.length} chapter{s.chapters.length===1?'':'s'} · {s.has} sawaal{count?` · ${timeLabel(minutes)}`:''}</small></div>
   <Stepper testId={'choice-shuffle-'+key} label={SHORT[s.name]+' ke sawaal'} value={count} least={least} most={most} onChange={onChange}/></div>
  {exact?<div className="ch-fixed" data-testid={`choice-shuffle-${key}-exact`}>{s.chapters.map(c=><ChapterRow key={c.id} c={c} chip={chip} most={fixedMost}/>)}</div>
   :chip&&<div className="ch-more" data-testid={`choice-shuffle-${key}-more`}>{s.chapters.map(c=><MoreChip key={c.id} c={c}/>)}</div>}
 </section>;
}

function Review({open,setOpen,bank,body,marked,pinned,onMade}){
 const [busy,setBusy]=useState(false),[error,setError]=useState('');const asked=useRef({body:'',key:''});
 async function make(){
  const text=JSON.stringify(body);if(busy)return;
  if(asked.current.body!==text)asked.current={body:text,key:uuid()};
  setBusy(true);setError('');
  try{onMade(await makePaper(body,asked.current.key));}
  catch(e){setError(e.message||'Paper ban nahi paaya. Dobara try karo.');setBusy(false);}
 }
 return <Dialog open={open} onOpenChange={v=>{if(!busy)setOpen(v);}}><DialogContent className="ch-dialog" data-testid="choice-shuffle-sheet">
  <DialogHeader><DialogTitle>Aapka paper</DialogTitle><DialogDescription>Sawaal aapke chune chapters se random aayenge. Paper {SUBJECT_ORDER} ke order mein banega.</DialogDescription></DialogHeader>
  <Makeup testId="choice-shuffle-makeup" counts={body.counts} bank={bank}/>
  <p className="ch-muted" data-testid="choice-shuffle-rule">Poore {totalOf(body.counts)*MARKS.correct} marks. Sahi jawab +{MARKS.correct}, galat {MARKS.wrong}, chhoda hua 0.{pinned?` ${pinned} chapter${pinned===1?'':'s'} ki pakki ginti: unse theek utne hi sawaal.`:''}{marked?` ${marked} chapter${marked===1?'':'s'} "Zyada ×2": unke har sawaal ka chance doguna. Ginti pakki nahi hoti.`:''}</p>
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
 const exact=bank.shuffle_exact===true,weigh=bank.shuffle_more===true,cap=bank.max_per_subject??Infinity;
 const pin=c=>(exact?Math.min(fixedOf(c.id),c.count):0),of=s=>mine.find(x=>x.name===s)?.chapters||[];
 const floor=Object.fromEntries(SUBJECTS.map(s=>[s,of(s).reduce((n,c)=>n+pin(c),0)]));
 const room=Object.fromEntries(SUBJECTS.map(s=>[s,Math.min(of(s).reduce((n,c)=>n+(pin(c)||c.count),0),cap)]));
 const most=Math.min(bank.max_questions,totalOf(room)),least=Math.max(1,totalOf(floor)),base=asked||shareTotal(Math.min(30,most),room,floor);
 const counts=Object.fromEntries(SUBJECTS.map(s=>[s,Math.max(floor[s],Math.min(base[s]||0,room[s]))]));
 const total=totalOf(counts),per=bank.minutes_per_question,share=splitMinutes(counts,per);
 const subjectOf=c=>mine.find(x=>x.chapters.includes(c)).name;
 const fixedMost=c=>{const s=subjectOf(c),v=pin(c);return Math.min(c.count,v+Math.max(0,Math.min(counts[s]-floor[s]+bank.max_questions-total,cap-floor[s])));};
 const live=mine.filter(s=>counts[s.name]);
 const free=s=>s.chapters.filter(c=>!pin(c));
 const more=weigh?Object.fromEntries(live.filter(s=>free(s).length>1).map(s=>[s.name,free(s).filter(c=>hasMore(c.id)).map(c=>c.id)]).filter(([,ids])=>ids.length)):{};
 const fixed=Object.fromEntries(live.map(s=>[s.name,Object.fromEntries(s.chapters.filter(c=>pin(c)).map(c=>[c.id,pin(c)]))]).filter(([,m])=>Object.keys(m).length));
 const marked=Object.values(more).reduce((n,ids)=>n+ids.length,0),pinned=Object.values(fixed).reduce((n,m)=>n+Object.keys(m).length,0);
 const body={mode:'shuffle',counts,chapters:Object.fromEntries(live.map(s=>[s.name,s.chapters.map(c=>c.id)])),...(marked?{more}:{}),...(pinned?{exact:fixed}:{})};
 const none=SUBJECTS.filter(s=>!mine.some(x=>x.name===s));
 return <div className="ch-step" data-testid="choice-shuffle-screen">
  <div className="ch-step-head"><span className="ch-kicker dark">Student Choice · Step 2 of 2</span><h1 data-testid="choice-shuffle-title">Random sawaal</h1>
   <p className="ch-step-sub" data-testid="choice-shuffle-intro">Bas ginti batao. Aapke {mine.reduce((n,s)=>n+s.chapters.length,0)} chune chapters se random sawaal aa jayenge.</p></div>
  <section className="ch-card ch-sh-total" data-testid="choice-shuffle-total">
   <div className="ch-sh-head"><div className="ch-sh-name"><strong>Poora paper · kitne sawaal</strong>
     <small data-testid="choice-shuffle-total-note">{timeLabel(minutesFor(counts,per))} · {total*MARKS.correct} marks · {most} tak</small></div>
    <Stepper testId="choice-shuffle-all" label="Poore paper ke sawaal" value={total} least={least} most={most} onChange={n=>setAsked(shareTotal(n,room,floor))}/></div>
   <div className="ch-quick">{QUICK.filter(q=>q<=most&&q>=least).map(q=><button type="button" key={q} className={'ch-chip'+(total===q?' is-on':'')} aria-pressed={total===q}
    onClick={()=>setAsked(shareTotal(q,room,floor))} data-testid={'choice-shuffle-quick-'+q}>{q}</button>)}</div>
  </section>
  {exact&&<p className="ch-muted ch-sh-hint" data-testid="choice-shuffle-exact-hint"><Check size={15} aria-hidden="true"/>Kisi chapter se theek itne sawaal chahiye? Uske naam ke saath + dabao: us chapter se pakki ginti aayegi, random mein woh nahi aayega. Subject ki ginti in sab ke jod se kam nahi hoti.</p>}
  {weigh&&mine.some(s=>free(s).length>1)&&<p className="ch-muted ch-sh-hint" data-testid="choice-shuffle-more-hint"><Flame size={15} aria-hidden="true"/>Kisi chapter par zyada practice chahiye? Uske naam par tap karo: "Zyada ×2" chapter ke har sawaal ka chance doguna ho jata hai. Ginti pakki nahi hoti; naye sawaal pehle aate hain.</p>}
  {mine.map(s=><SubjectCard key={s.name} s={s} count={counts[s.name]} least={floor[s.name]} minutes={share[s.name]} weigh={weigh} exact={exact} fixedMost={fixedMost}
   most={Math.min(room[s.name],counts[s.name]+bank.max_questions-total)} onChange={n=>setAsked({...NONE,...counts,[s.name]:n})}/>)}
  {none.length>0&&<p className="ch-muted" data-testid="choice-shuffle-none">{none.map(s=>SHORT[s]).join(' aur ')} ka koi chapter nahi chuna hai, isliye wahan se sawaal nahi aayenge.</p>}
  <p className="ch-muted" data-testid="choice-shuffle-new">Jo sawaal aap pehle kisi Student Choice paper mein kar chuke ho, woh tabhi aate hain jab naye kam padein.</p>
  <StepBar testId="choice-shuffle-bar" big={total?`${total} sawaal · ${timeLabel(minutesFor(counts,per))}`:'Ginti batao'}
   small={total?live.map(s=>`${TINY[s.name]} ${counts[s.name]}`).join(' · '):'Kam se kam ek sawaal maango'} label="Paper banao" disabled={!total} onGo={()=>setReview(true)}/>
  <Review open={review} setOpen={setReview} bank={bank} body={body} marked={marked} pinned={pinned} onMade={onMade}/>
 </div>;
}
