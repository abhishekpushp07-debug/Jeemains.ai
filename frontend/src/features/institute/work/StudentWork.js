import React,{useCallback,useEffect,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {ArrowRight,FileText,Trophy} from 'lucide-react';
import {api,post,postWhenFree} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {rememberStartedAttempt} from '../../../lib/privateResources';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {Checkbox} from '../../../components/ui/checkbox';
import {openFile} from '../drive/driveParts';
import {run} from '../people/peopleParts';
import {KindTag,PAPER,istAt,opensText,whenText} from './workParts';

const STATE={open:'To do',in_progress:'Started',upcoming:'Coming up',missed:'Missed',done:'Done'};

function Ranks({iid,id}){
 const [r,setR]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/work/${id}`).then(v=>setR(v.ranks||null)).catch(()=>{});},[iid,id]);
 if(!r)return null;
 return <p className="wk-ranks" data-testid={'wk-ranks-'+id}><Trophy size={15}/>Rank {r.institute.rank} of {r.institute.of} in the institute · {r.batch.rank} of {r.batch.of} in your batch</p>;
}

function startText(r){
 const rules=`${r.count} questions · +${r.rules.correct} / ${r.rules.wrong}`;
 if(r.kind==='test')return `${rules}. You get ${r.minutes} minutes from when you start, and the test closes at ${istAt(r.end_at)}. You can take it once.`;
 return `${rules} · ${r.minutes?r.minutes+' minutes':'no time limit'}. Due ${istAt(r.due_at)}. You can take it once.`;
}

function PaperActions({iid,r}){
 const nav=useNavigate();const {user}=useAuth();const [ask,setAsk]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const back={state:{returnTo:`/institute/${iid}/work`}};
 async function start(){setBusy(true);setError('');const k='tejas-start-'+r.id;const key=sessionStorage.getItem(k)||crypto.randomUUID();sessionStorage.setItem(k,key);
  try{const a=await postWhenFree('/sets/'+r.id+'/start',{start_key:key,get_ready:true});sessionStorage.removeItem(k);rememberStartedAttempt(user?.id,a);nav((a.status==='completed'?'/results/':'/attempts/')+a.id,back);}
  catch(e){setError(e.message);setBusy(false);setAsk(false);}}
 return <>
  {r.state==='open'&&<Button className="btn btn-primary" onClick={()=>setAsk(true)} data-testid={'wk-start-'+r.id}>Start<ArrowRight size={16}/></Button>}
  {r.state==='in_progress'&&<Button className="btn btn-primary" onClick={()=>nav('/attempts/'+r.attempt_id,back)} data-testid={'wk-continue-'+r.id}>Continue<ArrowRight size={16}/></Button>}
  {r.state==='done'&&r.attempt_id&&<Button variant="outline" onClick={()=>nav('/results/'+r.attempt_id,back)} data-testid={'wk-result-'+r.id}>{r.answers_open?'See result & solutions':'See score'}</Button>}
  {error&&<p className="inst-small is-low" role="alert" data-testid={'wk-start-error-'+r.id}>{error}</p>}
  <Confirm open={ask} onClose={()=>setAsk(false)} busy={busy} onConfirm={start} title={`Start ${r.title}?`} button="Start now">{startText(r)}</Confirm>
 </>;
}

function WorkCard({iid,r,onChanged}){
 const paper=PAPER(r.kind);
 return <li className="wk-card" data-testid={'wk-item-'+r.id}>
  <div className="wk-card-head"><KindTag kind={r.kind}/>{paper&&<span className={'wk-state is-'+r.state} data-testid={'wk-state-'+r.id}>{r.state==='upcoming'?'Opens '+istAt(r.start_at):STATE[r.state]}{r.late?' · late':''}</span>}
   {r.kind==='worksheet'&&r.done&&<span className="wk-state is-done" data-testid={'wk-state-'+r.id}>Done</span>}</div>
  <strong className="wk-title">{r.title}</strong>
  <span className="wk-sub">{whenText(r)}</span>
  {r.note&&<p className="wk-note">{r.note}</p>}
  {r.score&&<p className="wk-score" data-testid={'wk-score-'+r.id}>{r.score.score}<small> / {r.score.maximum}</small></p>}
  {r.state==='done'&&!r.answers_open&&<p className="wk-sub" data-testid={'wk-opens-'+r.id}>{opensText(r)}</p>}
  {r.state==='done'&&r.answers_open&&r.score&&<Ranks iid={iid} id={r.id}/>}
  <div className="wk-actions">
   {paper?<PaperActions iid={iid} r={r}/>:<Button variant="outline" onClick={()=>openFile(iid,r.file)} data-testid={'wk-open-'+r.id}><FileText size={15}/>Open {r.file.name}</Button>}
   {r.kind==='worksheet'&&<label className="wk-done" data-testid={'wk-done-'+r.id}><Checkbox checked={r.done} onCheckedChange={v=>run(()=>post(`/institutes/${iid}/work/${r.id}/done`,{done:!!v}),onChanged)} aria-label="I have done this worksheet"/>I have done it</label>}
  </div>
 </li>;
}

export function StudentWork({iid}){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/work`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{load();},[load]);
 return <div className="wk-page" data-testid="work-page">
  <h2 className="dv-h">Your work</h2>
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="wk-empty">Nothing given to your batch yet.</p>}
  {data?.items.length>0&&<ul className="wk-cards" data-testid="wk-list">{data.items.map(r=><WorkCard key={r.id} iid={iid} r={r} onChanged={load}/>)}</ul>}
 </div>;
}
