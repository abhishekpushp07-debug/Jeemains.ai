// High chance chapter-wise: the review box before a mock is made. jeelive.ai says chapter by chapter how many, how many new and how
// many again, the marks and the time; nothing is made until "Haan, mock banao". If the list changed meanwhile, fresh counts are shown.
import React,{useEffect,useRef,useState} from 'react';
import {Check,Flame,Loader2} from 'lucide-react';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../ui/dialog';
import {MARKS,SHORT,timeLabel} from '../../../lib/choice';
import {makeCw,newKey,review} from '../../../lib/hcChapterwise';
import {Makeup,subjectKey} from '../../choice/ChoiceParts';

function Rows({view}){
 return <ul className="hc-cw-rows" data-testid="hc-cw-review-rows">{view.rows.filter(r=>r.n).map((r,i)=><li key={r.subject+r.key} data-testid={'hc-cw-review-row-'+i}>
  <i className={'ch-dot is-'+subjectKey(r.subject)}/><span><b>{r.name}</b><small>{SHORT[r.subject]}{r.more?' · Zyada ×2':''}</small></span>
  <em><span className="hc-cw-n"><b data-testid={`hc-cw-review-row-${i}-n`}>{r.n}</b> sawaal</span><small>{r.new} naye · {r.again} dobara</small></em></li>)}</ul>;
}

export function CwReview({open,setOpen,body,per,stamp,onMade,onStale}){
 const [view,setView]=useState(null),[error,setError]=useState(''),[note,setNote]=useState(''),[busy,setBusy]=useState(false),[tick,setTick]=useState(0);
 const asked=useRef({body:'',key:''}),wait=useRef(false),tries=useRef(0),ran=useRef(''),text=JSON.stringify(body);
 // after "ginti badli": ask again only once the fresh chapter list is here (a changed ask re-runs by itself)
 useEffect(()=>{if(wait.current){wait.current=false;if(ran.current===text)setTick(v=>v+1);}},[stamp]);// eslint-disable-line react-hooks/exhaustive-deps
 useEffect(()=>{
  if(!open)return undefined;let live=true;setView(null);setError('');ran.current=text;
  review(JSON.parse(text)).then(v=>{if(live){tries.current=0;setView(v);}}).catch(e=>{if(!live)return;const m=e.message||'Ginti nahi aa payi. Dobara try karo.';
   if(e.status===409&&onStale&&tries.current<1){tries.current+=1;wait.current=true;setNote(m);onStale();}else setError(m);});
  return()=>{live=false;};
 },[open,text,tick,onStale]);
 useEffect(()=>{if(open){setError('');setNote('');}},[open]);
 async function make(){
  if(busy||!view)return;
  if(asked.current.body!==text)asked.current={body:text,key:newKey()};
  setBusy(true);setError('');setNote('');
  try{onMade(await makeCw({...body,expected:view.rows.filter(r=>r.n).map(r=>({subject:r.subject,key:r.key,n:r.n}))},asked.current.key));}
  catch(e){setBusy(false);const m=e.message||'Mock ban nahi paaya. Dobara try karo.';
   if(e.status===409&&onStale){setNote(m);setView(null);wait.current=true;onStale();}else setError(m);}
 }
 const zy=view?view.rows.filter(r=>r.n&&r.more).length:0;
 return <Dialog open={open} onOpenChange={v=>{if(!busy)setOpen(v);}}><DialogContent className="ch-dialog" data-testid="hc-cw-review">
  <DialogHeader><DialogTitle>Aapka chapter-wise mock</DialogTitle><DialogDescription>Har chapter se itne sawaal aayenge. Naye sawaal pehle, phir jo sabse pehle mile the.</DialogDescription></DialogHeader>
  {note&&<p className="hc-cw-changed" role="status" data-testid="hc-cw-review-changed">{note}</p>}
  {!view&&!error&&<p className="ch-muted" data-testid="hc-cw-review-loading"><Loader2 size={15} className="spin"/>Ginti ban rahi hai…</p>}
  {view&&<>
   <Rows view={view}/>
   <Makeup testId="hc-cw-review-makeup" counts={view.counts} bank={{minutes_per_question:per}}/>
   <p className="ch-muted" data-testid="hc-cw-review-rule">Poore {view.maximum} marks · {timeLabel(view.minutes)}. Sahi +{MARKS.correct}, galat {MARKS.wrong}, chhoda 0. Is mock par Rank nahi banta.
    {zy?<> <Flame size={13} aria-hidden="true"/> {zy} chapter{zy===1?'':'s'} "Zyada ×2": unka hissa doguna.</>:null}</p>
  </>}
  {error&&<p className="ch-error" role="alert" data-testid="hc-cw-review-error">{error}</p>}
  <button type="button" className="ch-btn ch-btn-lg" disabled={busy||!view} onClick={make} data-testid="hc-cw-review-make">{busy?<Loader2 size={18} className="spin"/>:<Check size={18}/>}Haan, mock banao</button>
  <button type="button" className="ch-btn ghost" disabled={busy} onClick={()=>setOpen(false)} data-testid="hc-cw-review-back">Badlo</button>
 </DialogContent></Dialog>;
}
