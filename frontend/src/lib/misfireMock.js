// Misfire Mock (JEE Main): the website's Mock tab. The website makes the mock (POST /api/choice/papers, mode "misfire");
// these helpers read the tab's data and the student's own mock list.
import {useCallback,useEffect,useState} from 'react';
import {api,post} from './api';
import {HOME_EXAM} from './exams';

export const TOP=25;

function useRead(path){
 const [d,setD]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 useEffect(()=>{
  const c=new AbortController();setError('');
  api(path,{signal:c.signal}).then(x=>{if(!c.signal.aborted)setD(x);}).catch(e=>{if(!c.signal.aborted&&e.name!=='AbortError')setError(e.message);});
  return()=>c.abort();
 },[path,tick]);
 return {d,error,reload:useCallback(()=>setTick(v=>v+1),[])};
}

/** {on:false} while the owner's switch is Off; else his open questions per subject and chapter, today's count. */
export const useMockHome=()=>useRead('/my/misfire/mock-home');

export function useMockList(){
 const [page,setPage]=useState(1),[items,setItems]=useState([]);
 const r=useRead('/my/misfire/mocks?page='+page);
 useEffect(()=>{if(r.d)setItems(x=>page===1?r.d.items:[...x.filter(i=>!r.d.items.some(n=>n.set_id===i.set_id)),...r.d.items]);},[r.d,page]);
 return {...r,items,more:()=>setPage(p=>p+1),hasMore:!!r.d&&r.d.page<r.d.pages};
}

/** One mock, one request_key: a retry of the same choice sends the same key, so it is never made (or counted) twice. */
export const makeMock=(body,key)=>post('/choice/papers',{exam:HOME_EXAM,request_key:key,mode:'misfire',...body});

export const sumOf=c=>Object.values(c||{}).reduce((n,v)=>n+(v||0),0);
