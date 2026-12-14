import {useEffect,useState} from 'react';
import {HAS_SHIFTS,PROFILE} from './examProfile';
import {api} from './api';

const MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
// "2027-01-22-s1" → "22 Jan 2027 · Shift 1" (short: "22 Jan S1")
export function shiftName(id,short=false){
 const m=/^(\d{4})-(\d{2})-(\d{2})-s(\d)$/.exec(id||'');
 if(!m)return id||'';
 const d=`${+m[3]} ${MONTHS[+m[2]-1]}`;
 if(!HAS_SHIFTS)return short?d:`${d} ${m[1]} · ${PROFILE.key} paper`;   // NeetLive: one paper, no shift
 return short?`${d} S${m[4]}`:`${d} ${m[1]} · Shift ${m[4]}`;
}

const shifts=new Map();
// One published shift's document (public), kept for this page visit; null when it is not published.
export function loadShift(id){
 if(!shifts.has(id))shifts.set(id,api('/matched/'+encodeURIComponent(id)).catch(()=>{shifts.delete(id);return null;}));
 return shifts.get(id);
}

export function useMatchedList(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 useEffect(()=>{let live=true;api('/matched').then(x=>{if(live){setD(x);setError('');}}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[tick]);
 return {data:d,error,reload:()=>setTick(t=>t+1)};
}

export function useShift(id){
 const [d,setD]=useState(undefined);
 useEffect(()=>{let live=true;setD(undefined);loadShift(id).then(x=>{if(live)setD(x);});return()=>{live=false;};},[id]);
 return d;
}

export const SUBJECT_SHORT={Physics:'P',Chemistry:'C',Mathematics:'M'};
