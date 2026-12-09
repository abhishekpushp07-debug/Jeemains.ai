import React,{useCallback,useEffect,useState} from 'react';
import {ArrowLeft,CalendarClock,Download,Eye,Undo2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {run} from '../people/peopleParts';
import {useInstitute} from '../instituteContext';
import {MakeupDialog} from './makeupDialog';
import {KindTag,PAPER,STATUS,istAt,opensText,whenText} from './workParts';

function Students({rows,paper}){
 if(!rows.length)return <p className="inst-muted" data-testid="wk-no-students">No students in these batches yet.</p>;
 return <div className="at-table-wrap"><table className="at-table" data-testid="wk-students"><thead><tr>
  {paper&&<th>Rank</th>}<th>Name</th><th>Batch</th>{rows[0].status&&<th>Status</th>}{paper&&<><th>Score</th><th>Right</th><th>Wrong</th><th>Left</th><th>Submitted</th></>}</tr></thead>
  <tbody>{rows.map(s=><tr key={s.id} data-testid={'wk-student-'+s.id}>
   {paper&&<td>{s.rank?<>{s.rank}{s.batch_rank!==s.rank&&<small className="inst-muted"> ({s.batch_rank} in batch)</small>}</>:'–'}</td>}
   <td>{s.name}{!s.in_batch&&<small className="inst-muted"> (moved)</small>}{s.makeup&&<small className="wk-state is-open" data-testid={'wk-student-makeup-'+s.id}> makeup {istAt(s.makeup.start_at||s.makeup.due_at)}</small>}</td><td>{s.batch}</td>
   {s.status&&<td data-testid={'wk-student-status-'+s.id}>{STATUS[s.status]}{s.late?' · late':''}</td>}
   {paper&&<><td data-testid={'wk-student-score-'+s.id}>{s.score!=null?`${s.score} / ${s.maximum}`:'–'}</td><td>{s.correct??'–'}</td><td>{s.incorrect??'–'}</td><td>{s.skipped??'–'}</td><td>{istAt(s.submitted_at)||'–'}</td></>}
  </tr>)}</tbody></table></div>;
}

function Questions({qs}){
 return <div className="at-table-wrap"><table className="at-table" data-testid="wk-questions"><thead><tr><th>Q</th><th>Subject</th><th>Answer</th><th>Right</th><th>Wrong</th><th>Left</th></tr></thead>
  <tbody>{qs.map(q=><tr key={q.number} data-testid={'wk-q-'+q.number}><td>{q.number}</td><td>{q.subject}</td><td>{q.answer}</td>
   <td>{q.correct}{q.correct_pct!=null&&<small className="inst-muted"> ({q.correct_pct}%)</small>}</td><td>{q.incorrect}</td><td>{q.skipped}</td></tr>)}</tbody></table></div>;
}

export function GivenDetail({iid,id,onBack}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[ask,setAsk]=useState(''),[busy,setBusy]=useState(false),[mk,setMk]=useState(false);
 const {inst}=useInstitute();
 const load=useCallback(()=>api(`/institutes/${iid}/releases/${id}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,id]);
 useEffect(()=>{load();},[load]);
 if(!d)return <div className="wk-page"><Button variant="ghost" onClick={onBack} data-testid="wk-back"><ArrowLeft size={16}/>All work</Button><ErrorBox error={error} retry={load}/>{!error&&<Loading/>}</div>;
 const r=d.item,paper=PAPER(r.kind),sealed=paper&&r.opens_at>d.server_now;
 const canShow=sealed&&d.can_change&&!(r.kind==='test'&&d.server_now<r.end_at);
 async function act(){setBusy(true);const back=ask==='back';const ok=await run(()=>post(`/institutes/${iid}/releases/${id}/${back?'take-back':'solutions-now'}`),back?null:load);setBusy(false);setAsk('');if(ok&&back)onBack();}
 const save=()=>downloadFile(`/institutes/${iid}/releases/${id}/export`,`${r.title} results.xlsx`).catch(e=>toast.error(e.message));
 return <div className="wk-page" data-testid="wk-detail">
  <Button variant="ghost" className="wk-back" onClick={onBack} data-testid="wk-back"><ArrowLeft size={16}/>All work</Button>
  <div className="wk-head"><KindTag kind={r.kind}/><h2 data-testid="wk-detail-title">{r.title}</h2>
   <p className="wk-sub">{[r.batches.join(', '),whenText(r),paper?`${r.count} questions · +${r.rules.correct} / ${r.rules.wrong}`:''].filter(Boolean).join(' · ')}</p>
   {paper&&<p className="wk-sub" data-testid="wk-detail-opens">{sealed?opensText(r):'Answers, solutions and ranks are open to students.'}</p>}</div>
  <div className="wk-actions">
   <Button variant="outline" onClick={save} data-testid="wk-export"><Download size={15}/>Excel</Button>
   {canShow&&<Button variant="outline" onClick={()=>setAsk('show')} data-testid="wk-solutions-now"><Eye size={15}/>Show solutions now</Button>}
   {d.can_change&&<Button variant="ghost" onClick={()=>setAsk('back')} data-testid="wk-take-back"><Undo2 size={15}/>Take back</Button>}
   {paper&&d.can_change&&inst.parts?.omr&&<Button variant="outline" onClick={()=>setMk(true)} data-testid="wk-makeup"><CalendarClock size={15}/>Makeup</Button>}
  </div>
  {d.stats&&<div className="wk-stats" data-testid="wk-stats"><span><b>{d.stats.submitted}</b> submitted</span><span><b>{d.stats.average??'–'}</b> average</span><span><b>{d.stats.top??'–'}</b> top</span></div>}
  <h3 className="dv-h">Students</h3><Students rows={d.students} paper={paper}/>
  {d.questions&&<><h3 className="dv-h">Question by question</h3><Questions qs={d.questions}/></>}
  {mk&&<MakeupDialog iid={iid} r={r} students={d.students} onClose={()=>setMk(false)} onSaved={load}/>}
  <Confirm open={!!ask} onClose={()=>setAsk('')} busy={busy} onConfirm={act} title={ask==='back'?`Take back "${r.title}"?`:'Show answers and ranks now?'} button={ask==='back'?'Take back':'Show now'}>
   {ask==='back'?(paper?'Students no longer see it. Once anyone has started, it stays with their results.':'Students no longer see it under Work.'):'Every student of these batches sees answers, solutions and ranks from now on.'}
  </Confirm>
 </div>;
}
