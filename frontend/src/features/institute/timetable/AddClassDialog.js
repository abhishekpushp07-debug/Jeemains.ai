import React,{useState} from 'react';
import {post} from '../../../lib/api';
import {toast} from 'sonner';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {ClashPanel,DAYS,Pick,istToday,live,teacherItems,weekdayOf} from './ttParts';

// Saves (or only checks) a timetable change; a clash comes back as info for ClashPanel instead of an error toast.
export async function save(path,body,{onClash,onDone}){
 try{const r=await post(path,body);if(r.saved===false&&!r.clashes?.length&&body.dry_run){toast.success(r.message);onClash(null);return false;}
  toast.success(r.message);onDone?.();return true;}
 catch(e){if(e.code==='timetable_clash'){onClash(e.info);return false;}toast.error(e.message);return false;}
}

export function Times({f,set,idp}){
 return <div className="inst-date-row">
  <div className="inst-field"><Label htmlFor={idp+'-start'}>Starts</Label><Input id={idp+'-start'} type="time" value={f.start} onChange={e=>set({start:e.target.value})} data-testid={idp+'-start'}/></div>
  <div className="inst-field"><Label htmlFor={idp+'-end'}>Ends</Label><Input id={idp+'-end'} type="time" value={f.end} onChange={e=>set({end:e.target.value})} data-testid={idp+'-end'}/></div>
 </div>;
}

function Repeat({f,set}){
 const toggle=d=>set({weekdays:f.weekdays.includes(d)?f.weekdays.filter(x=>x!==d):[...f.weekdays,d]});
 return <>
  <div className="inst-subnav tt-repeat" role="group" aria-label="Repeat" data-testid="tt-add-repeat">
   {[['weekly','Every week'],['once','Just once']].map(([k,l])=><button type="button" key={k} className={f.repeat===k?'is-on':''} aria-pressed={f.repeat===k} onClick={()=>set({repeat:k})} data-testid={'tt-add-repeat-'+k}>{l}</button>)}
  </div>
  {f.repeat==='weekly'?<>
   <div className="tt-daypicks" role="group" aria-label="Days">{DAYS.map((d,i)=><button type="button" key={d} className={'tt-daypick'+(f.weekdays.includes(i)?' is-on':'')} aria-pressed={f.weekdays.includes(i)} onClick={()=>toggle(i)} data-testid={'tt-add-day-'+i}>{d}</button>)}</div>
   <div className="inst-date-row">
    <div className="inst-field"><Label htmlFor="tt-add-from">First day</Label><Input id="tt-add-from" type="date" min={istToday()} value={f.from_date} onChange={e=>set({from_date:e.target.value})} data-testid="tt-add-from"/></div>
    <div className="inst-field"><Label htmlFor="tt-add-until">Last day</Label><Input id="tt-add-until" type="date" min={f.from_date} value={f.until} onChange={e=>set({until:e.target.value})} data-testid="tt-add-until"/></div>
   </div>
   <p className="inst-muted inst-small">Leave the last day empty to run till the academic year ends.</p>
  </>:<div className="inst-field"><Label htmlFor="tt-add-date">Day</Label><Input id="tt-add-date" type="date" min={istToday()} value={f.date} onChange={e=>set({date:e.target.value})} data-testid="tt-add-date"/></div>}
 </>;
}

export function AddClassDialog({iid,setup,day,onClose,onSaved}){
 const first=day||istToday();
 const [f,setF]=useState({batch_id:'',subject_id:'',teacher_id:'',room_id:'none',start:'09:00',end:'10:00',repeat:'weekly',weekdays:[weekdayOf(first)],from_date:first,until:'',date:first});
 const [clash,setClash]=useState(null),[busy,setBusy]=useState(false);
 const set=v=>{setF(o=>({...o,...v}));setClash(null);};
 const ready=f.batch_id&&f.subject_id&&f.teacher_id&&f.start&&f.end&&(f.repeat==='once'?f.date:f.weekdays.length&&f.from_date);
 async function go(dry){
  const base={batch_id:f.batch_id,subject_id:f.subject_id,teacher_id:f.teacher_id,room_id:f.room_id==='none'?null:f.room_id,start:f.start,end:f.end,dry_run:dry};
  const body=f.repeat==='once'?{...base,date:f.date}:{...base,weekdays:f.weekdays,from_date:f.from_date,until:f.until||null};
  setBusy(true);const ok=await save(`/institutes/${iid}/timetable/${f.repeat==='once'?'once':'series'}`,body,{onClash:setClash,onDone:onSaved});setBusy(false);
  if(ok&&!dry)onClose();
 }
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="tt-dialog" data-testid="tt-add-dialog">
  <DialogHeader><DialogTitle>Add a class</DialogTitle><DialogDescription>We check the teacher, batch and room for clashes before anything is saved.</DialogDescription></DialogHeader>
  <div className="tt-form">
   <div className="inst-date-row">
    <Pick label="Batch" value={f.batch_id} onChange={v=>set({batch_id:v})} items={live(setup.batches)} testId="tt-add-batch"/>
    <Pick label="Subject" value={f.subject_id} onChange={v=>set({subject_id:v})} items={live(setup.subjects)} testId="tt-add-subject"/>
   </div>
   <div className="inst-date-row">
    <Pick label="Teacher" value={f.teacher_id} onChange={v=>set({teacher_id:v})} items={teacherItems(setup,f.batch_id,f.subject_id)} testId="tt-add-teacher"/>
    <Pick label="Room" value={f.room_id} onChange={v=>set({room_id:v})} items={live(setup.rooms)} none="No room" testId="tt-add-room"/>
   </div>
   <p className="inst-muted inst-small" data-testid="tt-add-teacher-hint">Teachers you invited show here once they sign in to JeeLive with that phone number.</p>
   <Times f={f} set={set} idp="tt-add"/>
   <Repeat f={f} set={set}/>
   <ClashPanel info={clash} setup={setup} onFix={set}/>
  </div>
  <DialogFooter className="tt-foot">
   <Button variant="outline" disabled={!ready||busy} onClick={()=>go(true)} data-testid="tt-add-check">Check for clashes</Button>
   <Button className="btn btn-primary" disabled={!ready||busy} onClick={()=>go(false)} data-testid="tt-add-save">Save</Button>
  </DialogFooter>
 </DialogContent></Dialog>;
}
