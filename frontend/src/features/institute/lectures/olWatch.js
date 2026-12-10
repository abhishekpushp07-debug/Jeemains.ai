import React,{useCallback,useEffect,useState} from 'react';
import {BellRing,Users} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {run} from '../people/peopleParts';

const STATE={done:'Done',partial:'Part way',not_started:'Not started'};
const clock=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`;

function Student({s}){
 return <li className="oc-w-row" data-testid={'oc-watch-row-'+s.id}>
  <span className="oc-w-who"><strong data-testid={'oc-watch-name-'+s.id}>{s.name}</strong><small className="inst-muted">{s.batches.join(', ')}</small></span>
  <span className="oc-w-count"><b data-testid={'oc-watch-count-'+s.id}>{s.watched}/{s.total}</b><small className={'oc-w-state is-'+s.state} data-testid={'oc-watch-state-'+s.id}>{STATE[s.state]}</small></span>
  {s.paused&&<small className="oc-w-paused inst-muted" data-testid={'oc-watch-paused-'+s.id}>Paused at {clock(s.paused.at)} in “{s.paused.title}”</small>}
 </li>;
}

// A chapter's students for its teacher (his own batches) or a manager: watched / total, least watched first, and one reminder a day.
export function WatchList({inst,subject,chapter,tick}){
 const [only,setOnly]=useState('all'),[d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/online/course/chapter/students?${new URLSearchParams({subject:subject||'none',chapter,only})}`)
  .then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[inst.id,subject,chapter,only]);
 useEffect(()=>{load();},[load,tick]);
 async function remind(){setBusy(true);await run(()=>post(`/institutes/${inst.id}/online/course/chapter/remind`,{subject:subject||'none',chapter}),load);setBusy(false);}
 const c=d?.counts,behind=c?c.partial+c.not_started:0;
 return <section className="oc-watch" data-testid="oc-watch">
  <header className="oc-watch-head"><div><h4><Users size={16} aria-hidden="true"/>Students</h4>
   {c&&<p className="inst-muted inst-small" data-testid="oc-watch-counts">{c.done} done · {c.partial} part way · {c.not_started} not started</p>}</div>
   <div className="oc-watch-tools"><div className="ol-switch" role="group" aria-label="Show">
    {['all','incomplete'].map(k=><button key={k} type="button" className={'ol-switch-btn'+(only===k?' is-on':'')} aria-pressed={only===k} onClick={()=>setOnly(k)}
     data-testid={'oc-watch-only-'+k}>{k==='all'?'Everyone':'Not finished'}</button>)}</div>
    <Button variant="outline" disabled={busy||!d?.can_remind} onClick={remind} data-testid="oc-watch-remind"><BellRing size={16}/>
     {d?.can_remind?`Remind ${d.can_remind}`:behind?'Reminded today':'Nobody behind'}</Button></div></header>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&(d.students.length?<ul className="oc-w-list" data-testid="oc-watch-list">{d.students.map(s=><Student key={s.id} s={s}/>)}</ul>
   :<p className="inst-muted" data-testid="oc-watch-empty">{c.students?'Everyone has finished this chapter.':'No students in these batches yet.'}</p>)}
 </section>;
}
