// High chance chapter-wise (JEE Main, Phase 4): the website's doors and this student's own choice. Ticked chapters, "Zyada ×2" and
// the count stay on this browser for this account; chosen questions stay for this tab. Kept apart from Student Choice (jl-hc-cw-*).
import {useCallback,useEffect,useState,useSyncExternalStore} from 'react';
import {api,post} from './api';
import {NONE,SUBJECTS,uuid} from './choice';
import {PROFILE} from './examProfile';
import {HOME_EXAM} from './exams';

export const WAYS=['weightage','pick'];
export const chapterId=(subject,key)=>subject+'|'+key;
export const closedOf=e=>!!e&&(e.status===403||e.status===404||e.status===405);

/** The chapter door: null while loading; error.status 403 = chapter-wise not open for this student. */
export function useHcChapters(enabled=true){
 const [data,setData]=useState(null),[error,setError]=useState(null),[tick,setTick]=useState(0);
 useEffect(()=>{
  if(!enabled)return undefined;const c=new AbortController();setError(null);
  api('/high-chance/chapters?exam='+HOME_EXAM,{signal:c.signal}).then(d=>{if(!c.signal.aborted)setData(d);})
   .catch(e=>{if(!c.signal.aborted&&e.name!=='AbortError')setError(e);});
  return()=>c.abort();
 },[enabled,tick]);
 return {data,error,reload:useCallback(()=>setTick(v=>v+1),[])};
}

/** Whether chapter-wise is open for this student (always answered; null while loading or offline). */
export function useCwOpen(enabled=true){
 const [open,setOpen]=useState(null);
 useEffect(()=>{
  if(!enabled)return undefined;const c=new AbortController();
  api('/high-chance/chapterwise/open?exam='+HOME_EXAM,{signal:c.signal}).then(d=>{if(!c.signal.aborted)setOpen(d.open===true);}).catch(()=>{/* offline: nothing new is shown */});
  return()=>c.abort();
 },[enabled]);
 return open;
}

/** "48% list dekh li": each open subject's coverage, or null (chapter-wise not open for this student: nothing is shown). */
export function useHcCoverage(enabled=true){
 const [data,setData]=useState(null);
 useEffect(()=>{
  if(!enabled)return undefined;const c=new AbortController();
  api('/high-chance/coverage?exam='+HOME_EXAM,{signal:c.signal}).then(d=>{if(!c.signal.aborted)setData(Object.fromEntries(Object.entries(d.subjects||{}).map(([k,v])=>[k,{...v,units:(d.units||{})[k]||[]}])));}).catch(()=>{/* closed or offline: no badge */});
  return()=>c.abort();
 },[enabled]);
 return data;
}

/** Every chapter as {id, subject, ...} in the page's order (the home exam's subjects in order; the list's chapter order). */
export const allChapters=data=>(data?.subjects||[]).flatMap(s=>s.chapters.map(c=>({...c,id:chapterId(s.name,c.key),subject:s.name})));

export const review=body=>post('/high-chance/chapterwise/review',{exam:HOME_EXAM,...body});
/** One ask, one key: a retry of the same ask sends the same key and gets the same mock. */
export async function makeCw(body,key){return (await post('/high-chance/chapterwise/papers',{exam:HOME_EXAM,request_key:key,...body})).set_id;}
export const newKey=uuid;

// ---- this student's choice
let owner='',ticks=[],more=[],picked=[],ask={split:false,total:30,counts:{...NONE}},gone=0,version=0;
const listeners=new Set();
const changed=()=>{version+=1;listeners.forEach(f=>f());};
const K=t=>`jl-hc-cw-${t}-${owner}`;
function keep(){
 if(!owner)return;
 try{localStorage.setItem(K('chapters'),JSON.stringify(ticks));localStorage.setItem(K('more'),JSON.stringify(more));localStorage.setItem(K('ask'),JSON.stringify(ask));
  sessionStorage.setItem(K('picked'),JSON.stringify(picked));}catch{/* private mode */}
}
const strings=(v,n)=>Array.isArray(v)?v.filter(x=>typeof x==='string'&&x.length<=200).slice(0,n):[];
const count=v=>Number.isInteger(v)&&v>=0&&v<=PROFILE.paper?v:0;
function open(uid){
 if(owner===uid)return;
 owner=uid;ticks=[];more=[];picked=[];ask={split:false,total:30,counts:{...NONE}};gone=0;
 try{
  ticks=strings(JSON.parse(localStorage.getItem(K('chapters'))||'[]'),300);
  more=strings(JSON.parse(localStorage.getItem(K('more'))||'[]'),300).filter(x=>ticks.includes(x));
  picked=strings(JSON.parse(sessionStorage.getItem(K('picked'))||'[]'),PROFILE.paper);
  const a=JSON.parse(localStorage.getItem(K('ask'))||'{}')||{};
  ask={split:a.split===true,total:count(a.total)||30,counts:Object.fromEntries(SUBJECTS.map(s=>[s,count(a.counts?.[s])]))};
 }catch{/* a broken copy starts empty */}
 changed();
}
export function useCwStore(uid){
 useEffect(()=>{if(uid)open(uid);},[uid]);
 return useSyncExternalStore(f=>{listeners.add(f);return()=>listeners.delete(f);},()=>version);
}
export const ticked=()=>ticks;
export const hasTick=id=>ticks.includes(id);
export const hasMore=id=>more.includes(id);
export const pickedIds=()=>picked;
export const hasPick=id=>picked.includes(id);
export const askOf=()=>ask;
export const goneCount=()=>gone;
export function setAsk(next){ask={...ask,...next};keep();changed();}
/** Ticks or unticks these chapters; an unticked chapter loses its "Zyada" and its chosen questions. */
export function setTicks(chapters,on){
 const ids=chapters.map(c=>c.id),drop=new Set(on?[]:chapters.flatMap(c=>c.ids));
 ticks=on?[...ticks,...ids.filter(id=>!ticks.includes(id))]:ticks.filter(id=>!ids.includes(id));
 if(!on){more=more.filter(id=>!ids.includes(id));picked=picked.filter(id=>!drop.has(id));}
 keep();changed();
}
export function toggleMore(id){more=more.includes(id)?more.filter(x=>x!==id):ticks.includes(id)?[...more,id]:more;keep();changed();}
/** 'full' = not ticked: a mock has the home exam's paper size at most (JEE 75, NEET 180). */
export function togglePick(id,most){
 if(picked.includes(id))picked=picked.filter(x=>x!==id);
 else if(picked.length>=most)return 'full';
 else picked=[...picked,id];
 keep();changed();return 'ok';
}
/** A chapter that left the list loses its tick quietly (the page says so once); a question that left loses its pick. */
export function dropGone(data){
 const live=allChapters(data),ids=new Set(live.map(c=>c.id)),qs=new Set(live.filter(c=>ticks.includes(c.id)).flatMap(c=>c.ids));
 const t=ticks.filter(id=>ids.has(id)),p=picked.filter(id=>qs.has(id));
 if(t.length===ticks.length&&p.length===picked.length)return;
 gone+=ticks.length-t.length;ticks=t;more=more.filter(id=>t.includes(id));picked=p;keep();changed();
}
export function seenGone(){if(gone){gone=0;changed();}}
