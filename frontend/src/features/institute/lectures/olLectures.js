import React,{useCallback,useEffect,useState} from 'react';
import {CheckCircle2,ChevronLeft,ChevronRight,PlayCircle} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {dateOf} from './olDialogs';
import {clockOf} from './olYT';

export function useDebounced(value,ms){
 const [v,setV]=useState(value);
 useEffect(()=>{const t=setTimeout(()=>setV(value),ms);return ()=>clearTimeout(t);},[value,ms]);
 return v;
}

export function Thumb({v}){
 const [bad,setBad]=useState(false);
 return v.thumb&&!bad?<img className="ol-thumb" src={v.thumb} alt="" loading="lazy" width="320" height="180" onError={()=>setBad(true)}/>
  :<span className={'ol-thumb is-'+v.kind} aria-hidden="true"><PlayCircle size={34}/></span>;
}

export function Bar({n,of}){
 const p=of?Math.min(100,Math.round(100*n/of)):0;
 return <span className="oc-bar" role="progressbar" aria-valuenow={p} aria-valuemin={0} aria-valuemax={100} aria-label={p+'% watched'}><span style={{width:p+'%'}}/></span>;
}

export function Mine({r}){
 const m=r.mine;
 if(m.watched_at)return <span className="wk-state is-done" data-testid={'ol-watched-'+r.id}><CheckCircle2 size={13}/>Watched</span>;
 if(m.at>=30)return <span className="wk-state" data-testid={'ol-resume-'+r.id}>Resume at {clockOf(m.at)}</span>;
 return m.opened_at?<span className="wk-state" data-testid={'ol-opened-'+r.id}>Opened</span>:<span className="wk-state is-open" data-testid={'ol-new-'+r.id}>New</span>;
}

function Card({r,staff,onOpen}){
 const about=[r.subject?.name,r.chapter].filter(Boolean).join(' · ');
 return <li><button type="button" className="ol-card" onClick={()=>onOpen(r.id)} data-testid={'ol-lecture-'+r.id}>
  <span className="ol-thumb-wrap"><Thumb v={r.video}/><span className="ol-source">{r.video.label}</span></span>
  <span className="ol-card-body">
   <strong className="ol-card-title" data-testid={'ol-lecture-title-'+r.id}>{r.title}</strong>
   {about&&<small>{about}</small>}
   <small className="inst-muted">{r.by.name} · {dateOf(r.created_at)}{staff?' · '+r.batches.join(', '):''}</small>
   {staff?<span className="ol-stats" data-testid={'ol-stats-'+r.id}><b>{r.stats.watched}/{r.stats.students}</b> watched · {r.stats.opened} opened</span>:<Mine r={r}/>}
  </span></button></li>;
}

function Pager({data,setPage}){
 if(data.pages<2)return null;
 return <div className="ol-pager"><Button size="sm" variant="outline" disabled={data.page<2} onClick={()=>setPage(data.page-1)} data-testid="ol-page-prev"><ChevronLeft size={15}/>Newer</Button>
  <span data-testid="ol-page">Page {data.page} of {data.pages}</span>
  <Button size="sm" variant="outline" disabled={data.page>=data.pages} onClick={()=>setPage(data.page+1)} data-testid="ol-page-next">Older<ChevronRight size={15}/></Button></div>;
}

// Search across every chapter: a flat list of matching lectures, newest first.
export function SearchResults({inst,q,tick,onOpen}){
 const [page,setPage]=useState(1),[data,setData]=useState(null),[error,setError]=useState('');
 useEffect(()=>{setPage(1);},[q]);
 const load=useCallback(()=>api(`/institutes/${inst.id}/online/lectures?${new URLSearchParams({q,page:String(page)})}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id,q,page]);
 useEffect(()=>{load();},[load,tick]);
 const staff=inst.role!=='student';
 return <>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="ol-lectures-empty">No lectures match.</p>}
  {data?.items.length>0&&<ul className="ol-cards" data-testid="ol-lectures">{data.items.map(r=><Card key={r.id} r={r} staff={staff} onOpen={onOpen}/>)}</ul>}
  {data&&<Pager data={data} setPage={setPage}/>}
 </>;
}
