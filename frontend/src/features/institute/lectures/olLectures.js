import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {CheckCircle2,ChevronLeft,ChevronRight,PlayCircle,Plus} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Pick} from '../timetable/ttParts';
import {LectureDetail,LectureForm,Player,dateOf} from './olDialogs';

function useDebounced(value,ms){
 const [v,setV]=useState(value);
 useEffect(()=>{const t=setTimeout(()=>setV(value),ms);return ()=>clearTimeout(t);},[value,ms]);
 return v;
}

export function Thumb({v}){
 const [bad,setBad]=useState(false);
 return v.thumb&&!bad?<img className="ol-thumb" src={v.thumb} alt="" loading="lazy" width="320" height="180" onError={()=>setBad(true)}/>
  :<span className={'ol-thumb is-'+v.kind} aria-hidden="true"><PlayCircle size={34}/></span>;
}

function Mine({r}){
 if(r.mine.watched_at)return <span className="wk-state is-done" data-testid={'ol-watched-'+r.id}><CheckCircle2 size={13}/>Watched</span>;
 return r.mine.opened_at?<span className="wk-state" data-testid={'ol-opened-'+r.id}>Opened</span>:<span className="wk-state is-open" data-testid={'ol-new-'+r.id}>New</span>;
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

function Empty({staff,filtered}){
 return <p className="inst-muted dv-empty" data-testid="ol-lectures-empty">{filtered?'No lectures match.':staff?'No recorded lectures yet. Add a YouTube, Vimeo, Google Drive or Zoom recording link.':'No recorded lectures for your batch yet.'}</p>;
}

export function Recordings({inst}){
 const [params,setParams]=useSearchParams();const open=params.get('lecture');
 const [q,setQ]=useState(''),[subject,setSubject]=useState('none'),[page,setPage]=useState(1);
 const [data,setData]=useState(null),[error,setError]=useState(''),[adding,setAdding]=useState(false);
 const text=useDebounced(q.trim(),300);
 const load=useCallback(()=>{
  const s=new URLSearchParams({page:String(page)});if(text)s.set('q',text);if(subject!=='none')s.set('subject',subject);
  return api(`/institutes/${inst.id}/online/lectures?${s}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message));
 },[inst.id,text,subject,page]);
 useEffect(()=>{load();},[load]);
 const staff=inst.role!=='student';
 const show=id=>setParams({view:'recordings',lecture:id});
 const close=()=>setParams({view:'recordings'});
 const subjects=data?.subjects||[];
 return <>
  <div className="ol-tools">
   <Input type="search" value={q} maxLength={60} onChange={e=>{setQ(e.target.value);setPage(1);}} placeholder="Search a title or chapter" aria-label="Search lectures" data-testid="ol-search"/>
   {subjects.length>0&&<Pick label="Subject" value={subject} onChange={v=>{setSubject(v);setPage(1);}} items={subjects.map(s=>({id:s.id,label:s.name}))} none="All subjects" testId="ol-subject"/>}
   {staff&&<Button className="btn btn-primary" onClick={()=>setAdding(true)} data-testid="ol-add"><Plus size={16}/>Add lecture</Button>}
  </div>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<Empty staff={staff} filtered={!!text||subject!=='none'}/>}
  {data?.items.length>0&&<ul className="ol-cards" data-testid="ol-lectures">{data.items.map(r=><Card key={r.id} r={r} staff={staff} onOpen={show}/>)}</ul>}
  {data&&<Pager data={data} setPage={setPage}/>}
  {adding&&<LectureForm iid={inst.id} role={inst.role} subjects={subjects} onClose={()=>setAdding(false)} onSaved={load}/>}
  {open&&(staff?<LectureDetail iid={inst.id} id={open} role={inst.role} subjects={subjects} onClose={close} onChanged={load}/>
   :<Player iid={inst.id} id={open} onClose={close} onChanged={load}/>)}
 </>;
}
