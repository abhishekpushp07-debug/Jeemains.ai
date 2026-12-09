import React,{useCallback,useEffect,useState} from 'react';
import {ArrowLeft,RotateCcw,Undo2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {openFile} from '../drive/driveParts';
import {run} from '../people/peopleParts';
import {Box} from '../work/giveFields';
import {istAt} from '../work/workParts';
import {HwFiles,StateTag} from './hwFiles';

const outText=h=>h.out_of?`Marks out of ${h.out_of}`:'Checked, no marks';

function Earlier({iid,list}){
 if(!list.length)return null;
 return <details className="hw-earlier" data-testid="hw-check-history"><summary>Earlier hand-ins ({list.length})</summary>
  {list.map((v,i)=><div key={i} className="hw-earlier-one"><p className="wk-sub">{istAt(v.handed_at)}{v.late?' · late':''} · {v.status==='replaced'?'replaced by the student':v.status==='redo'?'sent back: '+v.comment:v.status}</p>
   <HwFiles iid={iid} items={v.files} testId={'hw-check-old-'+i}/></div>)}</details>;
}

function CheckForm({iid,h,d,onDone}){
 const s=d.hand_in;const [marks,setMarks]=useState(s.marks??''),[comment,setComment]=useState(s.comment||''),[busy,setBusy]=useState(false);
 const url=`/institutes/${iid}/homework/${h.id}/students/${d.student.id}/check`;
 const m=Number(marks),okMarks=!h.out_of||(marks!==''&&m>=0&&m<=h.out_of);
 async function save(redo){setBusy(true);const ok=await run(()=>post(url,{marks:h.out_of&&!redo?m:null,comment,redo,revision:s.revision}),onDone);setBusy(false);return ok;}
 return <div className="hw-check-form" data-testid="hw-check-form">
  {h.out_of>0&&<Box label={`Marks (out of ${h.out_of})`} id="hw-marks"><Input id="hw-marks" type="number" min="0" max={h.out_of} step="0.5" value={marks} onChange={e=>setMarks(e.target.value)} data-testid="hw-marks"/></Box>}
  <Box label="Comment for the student" id="hw-comment" hint="Needed when you ask for a redo."><Textarea id="hw-comment" rows={2} maxLength={1000} value={comment} onChange={e=>setComment(e.target.value)} data-testid="hw-comment"/></Box>
  <div className="wk-actions">
   <Button className="btn btn-primary" disabled={busy||!okMarks} onClick={()=>save(false)} data-testid="hw-check-save">{h.out_of?'Save marks':'Mark checked'}</Button>
   <Button variant="outline" disabled={busy||comment.trim().length<3} onClick={()=>save(true)} data-testid="hw-check-redo"><RotateCcw size={15}/>Ask to redo</Button>
  </div>
 </div>;
}

function CheckDialog({iid,h,sid,onClose,onSaved}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/homework/${h.id}/students/${sid}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,h.id,sid]);
 useEffect(()=>{load();},[load]);
 const s=d?.hand_in;
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="wk-dialog hw-check-box" data-testid="hw-check-dialog">
  <DialogHeader><DialogTitle data-testid="hw-check-name">{d?.student.name||'Hand-in'}</DialogTitle><DialogDescription>{h.title} · {outText(h)}</DialogDescription></DialogHeader>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {s&&<>
   <p className="wk-sub" data-testid="hw-check-when"><StateTag s={s.status} late={s.late} testId="hw-check-state"/> Handed in {istAt(s.handed_at)}{s.version>1?` · try ${s.version}`:''}</p>
   {s.note&&<p className="wk-note" data-testid="hw-check-note">{s.note}</p>}
   <HwFiles iid={iid} items={s.files} testId="hw-check-files"/>
   {s.status==='redo'?<p className="inst-muted" data-testid="hw-check-waiting">Waiting for the student to redo it: {s.comment}</p>
    :d.can_check?<CheckForm key={s.revision} iid={iid} h={h} d={d} onDone={()=>{onSaved();onClose();}}/>
    :<p className="inst-muted inst-small">Only the teacher who gave it (or a manager) checks it.</p>}
   <Earlier iid={iid} list={s.history}/>
  </>}
 </DialogContent></Dialog>;
}

function Students({rows,h,onOpen}){
 if(!rows.length)return <p className="inst-muted" data-testid="hw-no-students">No students in these batches yet.</p>;
 return <div className="at-table-wrap"><table className="at-table" data-testid="hw-students"><thead><tr><th>Name</th><th>Batch</th><th>Status</th><th>{h.out_of?'Marks':'Files'}</th><th></th></tr></thead>
  <tbody>{rows.map(s=><tr key={s.id} data-testid={'hw-student-'+s.id}>
   <td>{s.name}{!s.in_batch&&<small className="inst-muted"> (moved)</small>}</td><td>{s.batch}</td>
   <td><StateTag s={s.status} late={s.late} testId={'hw-student-status-'+s.id}/></td>
   <td data-testid={'hw-student-marks-'+s.id}>{h.out_of?(s.marks!=null?`${s.marks} / ${h.out_of}`:'–'):(s.files||'–')}</td>
   <td>{s.status!=='not_handed'&&<Button size="sm" variant={s.status==='handed'?'default':'outline'} className={s.status==='handed'?'btn btn-primary':''} onClick={()=>onOpen(s.id)} data-testid={'hw-open-'+s.id}>{s.status==='handed'?'Check':'Open'}</Button>}</td>
  </tr>)}</tbody></table></div>;
}

export function HomeworkDetail({iid,id,onBack}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null),[ask,setAsk]=useState(false),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/homework/${id}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,id]);
 useEffect(()=>{load();},[load]);
 const back=<Button variant="ghost" className="wk-back" onClick={onBack} data-testid="hw-back"><ArrowLeft size={16}/>All homework</Button>;
 if(!d)return <div className="wk-page">{back}<ErrorBox error={error} retry={load}/>{!error&&<Loading/>}</div>;
 const h=d.item,n=d.students.filter(s=>s.status!=='not_handed').length,todo=d.students.filter(s=>s.status==='handed').length;
 async function takeBack(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/homework/${id}/take-back`));setBusy(false);setAsk(false);if(ok)onBack();}
 return <div className="wk-page" data-testid="hw-detail">
  {back}
  <div className="wk-head"><h2 data-testid="hw-detail-title">{h.title}</h2>
   <p className="wk-sub">{[h.batches.join(', '),'Due '+istAt(h.due_at),outText(h),h.late?'late hand-ins taken':'no late hand-ins'].join(' · ')}</p>
   {h.note&&<p className="wk-note">{h.note}</p>}</div>
  <div className="wk-actions">
   {h.file&&<Button variant="outline" onClick={()=>openFile(iid,h.file)} data-testid="hw-detail-file">Open {h.file.name}</Button>}
   {d.can_change&&<Button variant="ghost" onClick={()=>setAsk(true)} data-testid="hw-take-back"><Undo2 size={15}/>Take back</Button>}
  </div>
  <div className="wk-stats" data-testid="hw-stats"><span><b>{n}</b> handed in</span><span><b>{todo}</b> to check</span><span><b>{d.students.length-n}</b> not yet</span></div>
  <h3 className="dv-h">Students</h3><Students rows={d.students} h={h} onOpen={setOpen}/>
  {open&&<CheckDialog iid={iid} h={h} sid={open} onClose={()=>setOpen(null)} onSaved={load}/>}
  <Confirm open={ask} onClose={()=>setAsk(false)} busy={busy} onConfirm={takeBack} title={`Take back "${h.title}"?`} button="Take back">Students no longer see it. What they handed in stays saved.</Confirm>
 </div>;
}
