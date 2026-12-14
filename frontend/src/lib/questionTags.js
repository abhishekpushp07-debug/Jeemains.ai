import {useEffect,useState} from 'react';
import {api} from './api';

const memo=new Map(),asked=new Map();
// Phase 96: the door answers only ids of this shape (its own path rule); any other id has no tags, so it is not asked (no 422 in the console).
const DOOR_ID=/^[A-Za-z0-9_-]{3,80}$/;
// The tags door (public), one read a paper: {map: {question id: {tags, notes, matched}}, cards: [...]}, or null while it has none to show (404).
function load(setId){
 if(!asked.has(setId)&&!DOOR_ID.test(setId)){memo.set(setId,null);asked.set(setId,Promise.resolve(null));}
 if(!asked.has(setId))asked.set(setId,api('/question-tags/'+encodeURIComponent(setId)+'?soft=1')
  .then(x=>x?.none?null:({map:Object.fromEntries((x?.questions||[]).map(q=>[q.question_id,q])),cards:Array.isArray(x?.cards)?x.cards.slice(0,2):[]}))
  .catch(()=>null).then(v=>{memo.set(setId,v);return v;}));
 return asked.get(setId);
}

function useDoor(setId){
 const [d,setD]=useState(()=>memo.get(setId)||null);
 useEffect(()=>{
  if(!setId)return undefined;
  if(memo.has(setId)){setD(memo.get(setId));return undefined;}
  let live=true;
  load(setId).then(v=>{if(live)setD(v);});
  return()=>{live=false;};
 },[setId]);
 return d;
}

export const useQuestionTags=setId=>useDoor(setId)?.map||null;
// Up to 2 highlight cards: "Is test ke 3 sawaal JEE Main 2027 mein aaye", each with the questions it names.
export const usePaperCards=setId=>useDoor(setId)?.cards||[];

export const CHIP_ORDER=['topic','subtopic','concept','type','skill','source'];
export const chipsOf=(t,max)=>CHIP_ORDER.flatMap(k=>{const v=t?.tags?.[k];return v?[].concat(v).map(x=>[k,x]):[];}).slice(0,max);
