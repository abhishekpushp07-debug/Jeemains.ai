import React,{useState} from 'react';
import {Link} from 'react-router-dom';
import {Ban,CalendarX2,Pencil,RotateCcw} from 'lucide-react';
import {patch,post} from '../../../lib/api';
import {toast} from 'sonner';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {ClashPanel,Pick,dayLabel,istToday,live,span,teacherItems} from './ttParts';
import {Times} from './AddClassDialog';

const SCOPES=[['one','Only this class'],['future','This and later classes'],['series','The whole weekly class']];

function Change({iid,c,setup,onDone}){
 const [f,setF]=useState({scope:'one',teacher_id:c.teacher.id,room_id:c.room?.id||'none',subject_id:c.subject.id,start:c.start,end:c.end,date:c.date});
 const [clash,setClash]=useState(null),[busy,setBusy]=useState(false);
 const set=v=>{setF(o=>({...o,...v}));setClash(null);};
 async function go(){
  const body={scope:f.scope};
  if(f.teacher_id!==c.teacher.id)body.teacher_id=f.teacher_id;
  if(f.subject_id!==c.subject.id)body.subject_id=f.subject_id;
  if((f.room_id==='none'?null:f.room_id)!==(c.room?.id||null)){if(f.room_id==='none')body.no_room=true;else body.room_id=f.room_id;}
  if(f.start!==c.start||f.end!==c.end){body.start=f.start;body.end=f.end;}
  if(f.scope==='one'&&f.date!==c.date)body.date=f.date;
  setBusy(true);
  try{const r=await patch(`/institutes/${iid}/timetable/classes/${c.id}`,body);toast.success(r.message);onDone();}
  catch(e){if(e.code==='timetable_clash')setClash(e.info);else toast.error(e.message);}
  setBusy(false);
 }
 return <div className="tt-form" data-testid="tt-change">
  {c.series_id&&<div className="tt-scopes" role="radiogroup" aria-label="Change which classes">{SCOPES.map(([k,l])=><label key={k} className={'tt-scope'+(f.scope===k?' is-on':'')}>
   <input type="radio" name="tt-scope" value={k} checked={f.scope===k} onChange={()=>set({scope:k})} data-testid={'tt-change-scope-'+k}/>{l}</label>)}</div>}
  <div className="inst-date-row">
   <Pick label="Teacher" value={f.teacher_id} onChange={v=>set({teacher_id:v})} items={teacherItems(setup,c.batch.id,f.subject_id)} testId="tt-change-teacher"/>
   <Pick label="Room" value={f.room_id} onChange={v=>set({room_id:v})} items={live(setup.rooms)} none="No room" testId="tt-change-room"/>
  </div>
  <Pick label="Subject" value={f.subject_id} onChange={v=>set({subject_id:v})} items={live(setup.subjects)} testId="tt-change-subject"/>
  <Times f={f} set={set} idp="tt-change"/>
  {f.scope==='one'&&<div className="inst-field"><Label htmlFor="tt-change-date">Day</Label><Input id="tt-change-date" type="date" min={istToday()} value={f.date} onChange={e=>set({date:e.target.value})} data-testid="tt-change-date"/></div>}
  {f.scope!=='one'&&<p className="inst-muted inst-small">Classes that have already happened stay as they were.</p>}
  <ClashPanel info={clash} setup={setup} onFix={set}/>
  <Button className="btn btn-primary" disabled={busy} onClick={go} data-testid="tt-change-save">Save change</Button>
 </div>;
}

function CancelForm({iid,c,onDone}){
 const [reason,setReason]=useState(''),[busy,setBusy]=useState(false);
 async function go(e){e.preventDefault();setBusy(true);
  try{const r=await post(`/institutes/${iid}/timetable/classes/${c.id}/cancel`,{reason});toast.success(r.message);onDone();}catch(err){toast.error(err.message);}setBusy(false);}
 return <form className="tt-form" onSubmit={go} data-testid="tt-cancel-form">
  <div className="inst-field"><Label htmlFor="tt-cancel-reason">Reason (the batch sees it)</Label><Input id="tt-cancel-reason" value={reason} maxLength={200} placeholder="e.g. Teacher unwell" onChange={e=>setReason(e.target.value)} data-testid="tt-cancel-reason"/></div>
  <Button type="submit" className="btn btn-primary" disabled={reason.trim().length<3||busy} data-testid="tt-cancel-save">Cancel this class</Button>
 </form>;
}

export function ClassDialog({iid,c,setup,onClose,onChanged}){
 const [mode,setMode]=useState('view');
 const done=()=>{onChanged();onClose();};
 async function quick(path,ask){if(ask&&!window.confirm(ask))return;try{const r=await post(path);toast.success(r.message);done();}catch(e){toast.error(e.message);}}
 const open=!c.begun&&c.state!=='holiday';
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="tt-dialog" data-testid="tt-class-dialog">
  <DialogHeader><DialogTitle data-testid="tt-class-dialog-title">{c.subject.name} · {c.batch.name}</DialogTitle>
   <DialogDescription>{dayLabel(c.date)}, {span(c.start,c.end)} · {c.teacher.name}{c.room?' · '+c.room.name:''}</DialogDescription></DialogHeader>
  {c.begun&&<p className="inst-muted" data-testid="tt-class-begun">This class has begun, so it stays as it was.</p>}
  {c.state==='holiday'&&<p className="inst-muted" data-testid="tt-class-on-holiday">This day is a holiday, so this class is off.</p>}
  {c.state==='cancelled'&&<p className="inst-muted" data-testid="tt-class-cancel-reason">Cancelled: {c.cancel_reason}</p>}
  {c.uncovered&&c.state==='scheduled'&&!c.begun&&<p className="inst-muted" data-testid="tt-class-uncovered-note">{c.teacher.name} is on leave. <Link to="../cover" onClick={onClose} data-testid="tt-class-find-cover">Find cover</Link></p>}
  {mode==='change'&&<Change iid={iid} c={c} setup={setup} onDone={done}/>}
  {mode==='cancel'&&<CancelForm iid={iid} c={c} onDone={done}/>}
  {mode==='view'&&open&&<DialogFooter className="tt-foot tt-actions">
   {c.state==='scheduled'&&<><Button variant="outline" onClick={()=>setMode('change')} data-testid="tt-class-change"><Pencil size={15}/>Change</Button>
    <Button variant="outline" onClick={()=>setMode('cancel')} data-testid="tt-class-cancel"><Ban size={15}/>Cancel class</Button></>}
   {c.state==='cancelled'&&<Button variant="outline" onClick={()=>quick(`/institutes/${iid}/timetable/classes/${c.id}/restore`)} data-testid="tt-class-restore"><RotateCcw size={15}/>Bring it back</Button>}
   {c.series_id&&<Button variant="ghost" onClick={()=>quick(`/institutes/${iid}/timetable/series/${c.series_id}/end`,'End this weekly class? Classes still to come are taken off; past classes stay.')} data-testid="tt-class-end-series"><CalendarX2 size={15}/>End weekly class</Button>}
  </DialogFooter>}
 </DialogContent></Dialog>;
}
