import React,{useState} from 'react';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Checkbox} from '../../../components/ui/checkbox';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';
import {addDays,istToday} from '../timetable/ttParts';
import {Box} from './giveFields';
import {fromInput,toInput} from './workParts';

// A makeup: students who have not started get their own start (timed test, same duration) or a later due time (DPP).
export function MakeupDialog({iid,r,students,onClose,onSaved}){
 const can=students.filter(s=>s.status==='not_started'&&s.in_batch);
 const [ids,setIds]=useState(can.filter(s=>!s.makeup).map(s=>s.id)),[busy,setBusy]=useState(false);
 const soon=toInput(Math.max(Math.ceil(Date.now()/1800000)*1800+1800,(r.last_start_at||0)+60));
 const [when,setWhen]=useState(r.kind==='test'?soon:addDays(istToday(),2)+'T21:00'),[win,setWin]=useState(15);
 const flip=id=>setIds(v=>v.includes(id)?v.filter(x=>x!==id):[...v,id]);
 async function go(){setBusy(true);const at=fromInput(when);
  const ok=await run(()=>post(`/institutes/${iid}/releases/${r.id}/makeup`,r.kind==='test'?{student_ids:ids,start_at:at,start_window:Number(win)||15}:{student_ids:ids,due_at:at}),onSaved);
  setBusy(false);if(ok)onClose();}
 const had=ids.filter(id=>can.find(s=>s.id===id)?.makeup);
 async function undo(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/releases/${r.id}/makeup/cancel`,{student_ids:had}),onSaved);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="mk-dialog">
  <DialogHeader><DialogTitle>Makeup for {r.title}</DialogTitle><DialogDescription>{r.kind==='test'?`The same paper, the same ${r.minutes} minutes, at a new start time.`:'The same DPP with a later due time.'} Their scores join the same results and ranks.</DialogDescription></DialogHeader>
  {can.length?<ul className="mk-list" data-testid="mk-students">{can.map(s=><li key={s.id}><label className="hw-late-row" data-testid={'mk-pick-'+s.id}><Checkbox checked={ids.includes(s.id)} onCheckedChange={()=>flip(s.id)} aria-label={s.name}/>
   {s.name}<small className="inst-muted">{s.batch}{s.makeup?' · has a makeup':''}</small></label></li>)}</ul>
   :<p className="inst-muted" data-testid="mk-none">Every student has started it already.</p>}
  <div className="wk-grid">
   <Box label={r.kind==='test'?'New start (IST)':'New due time (IST)'} id="mk-when"><Input id="mk-when" type="datetime-local" value={when} onChange={e=>setWhen(e.target.value)} data-testid="mk-when"/></Box>
   {r.kind==='test'&&<Box label="Start within (minutes)" id="mk-win"><Input id="mk-win" type="number" min="1" max="720" value={win} onChange={e=>setWin(e.target.value)} data-testid="mk-window"/></Box>}
  </div>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="mk-cancel">Cancel</Button>
   {had.length>0&&<Button variant="ghost" onClick={undo} disabled={busy} data-testid="mk-undo">Remove makeup for {had.length}</Button>}
   <Button className="btn btn-primary" onClick={go} disabled={busy||!ids.length||!when} data-testid="mk-save">Give makeup to {ids.length}</Button></DialogFooter>
 </DialogContent></Dialog>;
}
