import {useEffect,useState} from 'react';
import {api} from './api';

const memo=new Map();
// The tags door (public): {question id: {tags, notes}} for one paper, or null while it has none to show (404).
export function useQuestionTags(setId){
 const [d,setD]=useState(()=>memo.get(setId)||null);
 useEffect(()=>{
  if(!setId)return undefined;
  if(memo.has(setId)){setD(memo.get(setId));return undefined;}
  let live=true;
  api('/question-tags/'+encodeURIComponent(setId)).then(x=>{const m=Object.fromEntries((x?.questions||[]).map(q=>[q.question_id,q]));memo.set(setId,m);if(live)setD(m);})
   .catch(()=>{memo.set(setId,null);if(live)setD(null);});
  return()=>{live=false;};
 },[setId]);
 return d;
}

export const CHIP_ORDER=['topic','subtopic','concept','type','skill','source'];
export const chipsOf=(t,max)=>CHIP_ORDER.flatMap(k=>{const v=t?.tags?.[k];return v?[].concat(v).map(x=>[k,x]):[];}).slice(0,max);
