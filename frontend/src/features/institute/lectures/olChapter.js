import React,{useCallback,useEffect,useState} from 'react';
import {ArrowDown,ArrowUp,CheckCircle2,ChevronLeft,PlayCircle,Plus} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {run} from '../people/peopleParts';
import {dateOf} from './olDialogs';
import {Bar,Mine,Thumb} from './olLectures';
import {WatchList} from './olWatch';

function Row({x,n,first,last,staff,busy,onOpen,onMove}){
 const m=x.mine;
 return <li className={'oc-lecture'+(!staff&&m.watched_at?' is-done':'')} data-testid={'oc-lecture-'+x.id}>
  <button type="button" className="oc-lec-main" onClick={()=>onOpen(x.id)} data-testid={'oc-lecture-open-'+x.id}>
   <span className="oc-lec-n" aria-hidden="true">{!staff&&m.watched_at?<CheckCircle2 size={16}/>:n+1}</span>
   <span className="oc-lec-thumb"><Thumb v={x.video}/>{!staff&&!m.watched_at&&m.at>=30&&m.length?<Bar n={m.at} of={m.length}/>:null}</span>
   <span className="oc-lec-body"><strong data-testid={'oc-lecture-title-'+x.id}>{x.title}</strong>
    <small className="inst-muted oc-lec-meta">{x.video.label} · {x.by.name} · {dateOf(x.created_at)}</small>
    {staff?<small data-testid={'oc-lecture-stat-'+x.id}><b>{x.stats.watched}/{x.stats.students}</b> watched</small>:<Mine r={x}/>}</span></button>
  {staff&&x.can_edit&&<span className="oc-move">
   <Button size="icon" variant="ghost" disabled={busy||first} onClick={()=>onMove(x.id,'up')} aria-label={'Move "'+x.title+'" up'} data-testid={'oc-move-up-'+x.id}><ArrowUp size={16}/></Button>
   <Button size="icon" variant="ghost" disabled={busy||last} onClick={()=>onMove(x.id,'down')} aria-label={'Move "'+x.title+'" down'} data-testid={'oc-move-down-'+x.id}><ArrowDown size={16}/></Button></span>}
 </li>;
}

function Head({d,staff,onAdd,onOpen}){
 const items=d.items,watched=items.filter(x=>x.mine?.watched_at).length;
 const up=items.find(x=>!x.mine?.watched_at)||items[0];
 return <header className="oc-head">
  <div className="oc-head-text"><h3 data-testid="oc-chapter-name">{d.chapter.name}</h3>
   <p className="inst-muted inst-small" data-testid="oc-chapter-count">{items.length} lecture{items.length===1?'':'s'}{staff?'':` · ${watched} watched`}</p>
   {!staff&&<Bar n={watched} of={items.length}/>}</div>
  {staff?<Button className="btn btn-primary" onClick={()=>onAdd({subject:d.subject.id,chapter:d.chapter.key?d.chapter.name:''})} data-testid="oc-chapter-add"><Plus size={16}/>Add lecture here</Button>
   :<Button className="btn btn-primary" onClick={()=>onOpen(up.id)} data-testid="oc-chapter-start"><PlayCircle size={16}/>{watched===items.length?'Watch again':watched?'Continue':'Start chapter'}</Button>}
 </header>;
}

// One chapter, in teaching order: students see what is watched and where to resume; the lecture's teacher (or a manager) moves it up or down.
export function ChapterView({inst,subject,chapter,tick,onBack,onOpen,onAdd}){
 const staff=inst.role!=='student';
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/online/course/chapter?${new URLSearchParams({subject:subject||'none',chapter})}`)
  .then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[inst.id,subject,chapter]);
 useEffect(()=>{load();},[load,tick]);
 async function move(id,dir){setBusy(true);await run(()=>post(`/institutes/${inst.id}/online/lectures/${id}/move`,{dir}),load);setBusy(false);}
 return <section className="oc-chapter-view" data-testid="oc-chapter-view">
  <Button variant="ghost" className="oc-back" onClick={onBack} data-testid="oc-back"><ChevronLeft size={16}/>{d?.subject.name||'All chapters'}</Button>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&<><Head d={d} staff={staff} onAdd={onAdd} onOpen={onOpen}/>
   <ol className="oc-lectures" data-testid="oc-lectures">{d.items.map((x,n)=><Row key={x.id} x={x} n={n} first={n===0} last={n===d.items.length-1} staff={staff} busy={busy}
    onOpen={onOpen} onMove={move}/>)}</ol>
   {staff&&<WatchList inst={inst} subject={subject} chapter={chapter} tick={tick}/>}</>}
 </section>;
}
