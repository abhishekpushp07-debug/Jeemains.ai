// High chance: the count sheet ("Mock banao") for the big button and a subject's Random tab, and the subject's question list.
import React,{useEffect,useRef,useState} from 'react';
import {Check,Loader2,Target} from 'lucide-react';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../ui/dialog';
import {MARKS,NONE,SHORT,SUBJECTS,splitOf,timeLabel,totalOf,uuid} from '../../lib/choice';
import {hcMinutes,makeMock} from '../../lib/highChance';
import {Makeup} from '../choice/ChoiceParts';

import {PROFILE,SUBJECT_WORDS,QUICK_COUNTS} from '../../lib/examProfile';
const QUICK=[10,...QUICK_COUNTS];

export function Stepper({value,least,most,onChange,testId,label}){
 const btn=d=><button type="button" key={d} disabled={d<0?value<=least:value>=most} onClick={()=>onChange(Math.max(least,Math.min(most,value+d)))}
  aria-label={`${label}: ${Math.abs(d)} ${d<0?'kam':'aur'}`} data-testid={`${testId}-${d<0?'minus':'plus'}-${Math.abs(d)}`}>{d<0?'−':'+'}{Math.abs(d)}</button>;
 return <div className="ch-stepper" role="group" aria-label={label}>{btn(-5)}{btn(-1)}<output data-testid={testId+'-value'}>{value}</output>{btn(1)}{btn(5)}</div>;
}

/** The sheet before a mock is made: the share of each subject, the time and the marks; one key for every retry of this ask. */
export function MockSheet({open,setOpen,bank,body,counts,onMade,onStale,testId}){
 const [busy,setBusy]=useState(false),[error,setError]=useState('');const asked=useRef({body:'',key:''});
 useEffect(()=>{if(open)setError('');},[open]);
 async function make(){
  const text=JSON.stringify(body);if(busy)return;
  if(asked.current.body!==text)asked.current={body:text,key:uuid()};
  setBusy(true);setError('');
  try{onMade(await makeMock(body,asked.current.key));}
  catch(e){setBusy(false);if(onStale&&e.status===422&&/List dobara kholo/.test(e.message||'')){onStale();return;}
   setError(e.status===404||e.status===405?'High chance mock abhi neetlive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapki ginti yahin rahegi.':e.message||'Mock ban nahi paaya. Dobara try karo.');}
 }
 const per=bank.minutes_per_question,total=totalOf(counts),cut=hcMinutes(counts,per);
 return <Dialog open={open} onOpenChange={v=>{if(!busy)setOpen(v);}}><DialogContent className="ch-dialog" data-testid={testId}>
  <DialogHeader><DialogTitle>High chance mock</DialogTitle><DialogDescription>Sabse zyada repeat hone wale concepts ke {PROFILE.key} sawaal. Naye sawaal pehle aate hain.</DialogDescription></DialogHeader>
  <Makeup testId={testId+'-makeup'} counts={counts} bank={{minutes_per_question:per}}/>
  <p className="ch-muted" data-testid={testId+'-rule'}>Poore {total*MARKS.correct} marks · {timeLabel(cut)}{cut===180&&cut<Math.ceil(SUBJECTS.reduce((n,s)=>n+(counts[s]||0)*per[s],0))?' (3 ghante se zyada nahi)':''}. Sahi +{MARKS.correct}, galat {MARKS.wrong}, chhoda 0. Is mock par Rank nahi banta.</p>
  {error&&<p className="ch-error" role="alert" data-testid={testId+'-error'}>{error}</p>}
  <button type="button" className="ch-btn ch-btn-lg" disabled={busy} onClick={make} data-testid={testId+'-make'}>{busy?<Loader2 size={18} className="spin"/>:<Check size={18}/>}Haan, mock banao</button>
  <button type="button" className="ch-btn ghost" disabled={busy} onClick={()=>setOpen(false)} data-testid={testId+'-back'}>Ginti badlo</button>
 </DialogContent></Dialog>;
}

/** A count from least to most with quick numbers; subject = one subject's Random, else the three shared equally (10 = 4 + 3 + 3).
    Drawn like the app's "High chance mock" sheet (5 Dec shot). */
export function CountCard({bank,subject,least,most,onMade,testId}){
 const [n,setN]=useState(Math.min(most,Math.max(least,subject?10:30))),[sheet,setSheet]=useState(false);
 const counts=subject?{...NONE,[subject]:n}:splitOf(n);
 const per=bank.minutes_per_question,quick=QUICK.filter(q=>q>=least&&q<=most);
 return <section className="ch-card hc-count" data-testid={testId}>
  <div className="hc-count-head"><strong>{subject?`${SHORT[subject]} · High chance mock`:'High chance mock'}</strong>
   <small>{subject?`Kitne sawaal? Sab ${SHORT[subject]} se aayenge.`:`Kitne sawaal? ${SUBJECT_WORDS} se barabar aayenge.`} {least} se {most} tak.</small></div>
  {quick.length>0&&<div className="hc-quick" role="group" aria-label="Jaldi chuno">{quick.map(q=><button type="button" key={q} className={'hc-q'+(n===q?' is-on':'')} aria-pressed={n===q} onClick={()=>setN(q)} data-testid={`${testId}-quick-${q}`}>{q}</button>)}</div>}
  <Stepper testId={testId+'-count'} label="Mock ke sawaal" value={n} least={least} most={most} onChange={setN}/>
  <div className="hc-split" data-testid={testId+'-share'}>
   {(subject?[subject]:SUBJECTS).map(s=><div key={s} className={'hc-split-row is-'+s.toLowerCase()} data-testid={`${testId}-share-${s.toLowerCase()}`}><span><i aria-hidden="true"/>{SHORT[s]}</span><span><b>{counts[s]}</b> sawaal</span></div>)}
   <div className="hc-split-row is-total"><span>Poora mock</span><span><b>{n}</b> sawaal</span></div>
   <div className="hc-split-row is-time"><span>Time · marks</span><b data-testid={testId+'-note'}>{timeLabel(hcMinutes(counts,per))} · {n*MARKS.correct} marks</b></div>
  </div>
  <p className="hc-rules" data-testid={testId+'-rules'}>Poore {n*MARKS.correct} marks. Sahi jawab +{MARKS.correct}, galat {MARKS.wrong}, chhoda hua 0. Result, analysis aur solutions har paper ki tarah milenge. Pehle woh sawaal aate hain jo aapne kisi High chance mock mein abhi tak nahi kiye. Is mock par Rank nahi banta.</p>
  <button type="button" className="hc-make" onClick={()=>setSheet(true)} data-testid={testId+'-go'}><Target size={18} aria-hidden="true"/>Mock banao</button>
  <MockSheet open={sheet} setOpen={setSheet} bank={bank} body={{mode:'random',counts}} counts={counts} onMade={onMade} testId={testId+'-sheet'}/>
 </section>;
}
