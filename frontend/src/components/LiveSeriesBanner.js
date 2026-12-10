import React, {useEffect, useState} from 'react';
import {Sparkles} from 'lucide-react';
import {api} from '../lib/api';
import {SERIES_PATH} from '../lib/exams';
export {SERIES_PATH};   // the home exam's series address (lib/exams SERIES, one place)
export const SeriesIdentity = ({context}) => <div className={'series-astra-identity astra-on-'+context} data-testid={'series-astra-identity-'+context}><Sparkles size={18} aria-hidden="true"/><span>Created by <strong>Astra</strong></span></div>;

export function useSeriesSchedule() {
  const [data,setData]=useState(null), [error,setError]=useState(''), [refresh,setRefresh]=useState(0);
  useEffect(()=>{
    const controller=new AbortController();
    const load=()=>api(SERIES_PATH,{signal:controller.signal}).then(d=>{setData(d);setError('');}).catch(e=>{if(!controller.signal.aborted)setError(e.message);});
    load();
    const onFocus=()=>{if(!document.hidden)load();};
    document.addEventListener('visibilitychange',onFocus);
    return()=>{controller.abort();document.removeEventListener('visibilitychange',onFocus);};
  },[refresh]);
  useEffect(()=>{
    if(!data)return;
    const next=data.slots.flatMap(s=>[s.opens_at,s.last_start_at+1,s.closes_at,s.archive_at]).filter(t=>t>data.server_now).sort((a,b)=>a-b)[0];
    if(!next)return;
    const timer=setTimeout(()=>setRefresh(v=>v+1),Math.min(2147483647,Math.max(1000,(next-data.server_now)*1000)));
    return()=>clearTimeout(timer);
  },[data]);
  return {data,error,reload:()=>setRefresh(v=>v+1)};
}
// SeriesExplainer lives in ./SeriesExplainer.js; the old LiveSeriesBanner card here was used nowhere and was removed (speed plan, 5 Dec).
