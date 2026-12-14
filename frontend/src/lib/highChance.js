// High chance questions (JEE Main): the three doors as the website's own pages use them (memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md).
import {useCallback,useEffect,useState} from 'react';
import {api,post} from './api';
import {minutesFor} from './choice';

import {PROFILE,subjectSlug} from './examProfile';
import {HOME_EXAM} from './exams';
export const BOX=Object.fromEntries(PROFILE.subjects.map(s=>[s,`${PROFILE.short[s]||s} 300`]));   // JEE: Physics / Chemistry / Math 300
export const SLUG=Object.fromEntries(PROFILE.subjects.map(s=>[subjectSlug(s),s]));
/** A High chance mock is never longer than 3 hours; the number of questions is never lowered for it. */
export const hcMinutes=(counts,per)=>Math.min(180,minutesFor(counts,per));

/** Door 1. null while loading; {closed:true} when nothing is ready (404). */
export function useHcBank(enabled=true){
 const [data,setData]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 useEffect(()=>{
  if(!enabled)return undefined;const c=new AbortController();setError('');
  api('/high-chance/bank?exam='+HOME_EXAM,{signal:c.signal}).then(d=>{if(!c.signal.aborted)setData(d);})
   .catch(e=>{if(c.signal.aborted||e.name==='AbortError')return;if(e.status===404||e.status===405)setData({closed:true,subjects:{}});else setError(e.message);});
  return()=>c.abort();
 },[enabled,tick]);
 return {data,error,reload:useCallback(()=>setTick(v=>v+1),[])};
}

export const isOpen=(bank,s)=>bank?.subjects?.[s]?.open===true&&(bank.subjects[s].count||0)>0;

/** Door 2: every page of a subject's list (400 at most). */
export async function subjectList(subject,signal){
 const first=await api(`/high-chance/subjects/${subject}/questions?page=1`,{signal});
 const rest=[];
 for(let p=2;p<=Math.min(first.pages||1,8);p++)rest.push(api(`/high-chance/subjects/${subject}/questions?page=${p}`,{signal}));
 return [first,...await Promise.all(rest)].flatMap(x=>x.items||[]);
}

/** Door 3. One ask, one key: a retry of the same ask sends the same key and gets the same mock. */
export async function makeMock(body,key){
 const d=await post('/high-chance/papers',{exam:HOME_EXAM,request_key:key,...body});
 return d.set_id;
}
