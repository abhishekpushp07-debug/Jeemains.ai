import React,{useCallback,useEffect,useState} from 'react';
import {RefreshCw} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {run} from '../people/peopleParts';
import {FollowupDialog,AT,DAY} from './followupDialog';

function Row({it,onOpen}){
 const bits=[it.batch,it.mine?'Yours':'Owner: '+it.owner,it.review_on?'Review '+DAY(it.review_on):'',it.status!=='open'?(it.status==='done'?'Done':'Dismissed'):''];
 return <li><button type="button" className="wk-row fu-row" onClick={()=>onOpen(it.id)} data-testid={'fu-item-'+it.id}>
  <span className="wk-row-main"><strong>{it.student.name} · {it.title}</strong><small>{bits.filter(Boolean).join(' · ')}</small></span>
  <span className={'fu-kind is-'+it.kind} data-testid={'fu-item-kind-'+it.id}>{it.kind_name}</span>
  {it.due&&<span className="wk-state is-missed" data-testid={'fu-item-due-'+it.id}>Due</span>}
 </button></li>;
}

function Head({d,show,setShow,onRefresh,busy}){
 return <>
  <div className="fu-head"><div><h2>Follow-ups</h2><p className="inst-muted inst-small" data-testid="fu-rules">Made every night at 10 pm from attendance, work and scores: {d.rules}</p>
   <p className="inst-muted inst-small" data-testid="fu-last-run">{d.last_run?'Last checked '+AT(d.last_run)+'.':'Not checked yet. The first check runs tonight at 10 pm.'}</p></div>
   {d.can_refresh&&<Button variant="outline" onClick={onRefresh} disabled={busy} data-testid="fu-refresh"><RefreshCw size={15}/>Check now</Button>}</div>
  <div className="inst-subnav" role="group" aria-label="Show">
   <button type="button" className={show==='open'?'is-on':''} aria-pressed={show==='open'} onClick={()=>setShow('open')} data-testid="fu-show-open">Open{show==='open'&&d.due?` · ${d.due} due`:''}</button>
   <button type="button" className={show==='closed'?'is-on':''} aria-pressed={show==='closed'} onClick={()=>setShow('closed')} data-testid="fu-show-closed">Done and dismissed</button>
  </div></>;
}

export default function FollowupPage(){
 const {inst}=useInstitute();const iid=inst.id;
 const [show,setShow]=useState('open'),[d,setD]=useState(null),[error,setError]=useState(null),[open,setOpen]=useState(null),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/followups?show=${show}`).then(v=>{setD(v);setError(null);}).catch(setError),[iid,show]);
 useEffect(()=>{setD(null);load();},[load]);
 async function refresh(){setBusy(true);await run(()=>post(`/institutes/${iid}/followups/refresh`),load);setBusy(false);}
 if(error)return <ErrorBox error={error.message} retry={load}/>;
 if(!d)return <Loading/>;
 const item=open&&d.items.find(x=>x.id===open);
 return <div className="fu-page" data-testid="fu-page">
  <Head d={d} show={show} setShow={setShow} onRefresh={refresh} busy={busy}/>
  {d.items.length?<ul className="wk-list" data-testid="fu-list">{d.items.map(it=><Row key={it.id} it={it} onOpen={setOpen}/>)}</ul>
   :<p className="inst-muted inst-card fu-none" data-testid="fu-none">{show==='open'?'Nothing to follow up right now.':'No closed follow-ups yet.'}</p>}
  {item&&<FollowupDialog iid={iid} it={item} actions={d.actions} onClose={()=>setOpen(null)} onSaved={load}/>}
 </div>;
}
