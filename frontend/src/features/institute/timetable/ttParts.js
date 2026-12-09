import React from 'react';
import {Ban,CalendarOff,DoorOpen,Paperclip,PencilLine,UserCheck,UserRound,UserX} from 'lucide-react';
import {Label} from '../../../components/ui/label';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';

export const DAYS=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
export const istToday=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata'}).format(new Date());
const at=iso=>new Date(iso+'T00:00:00Z');
export function addDays(iso,n){const d=at(iso);d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10);}
export const weekdayOf=iso=>(at(iso).getUTCDay()+6)%7;
export const mondayOf=iso=>addDays(iso,-weekdayOf(iso));
export const dayLabel=iso=>at(iso).toLocaleDateString('en-IN',{weekday:'short',day:'numeric',month:'short',timeZone:'UTC'});
export function time12(hm){const [h,m]=hm.split(':').map(Number);return `${(h%12)||12}:${String(m).padStart(2,'0')} ${h<12?'am':'pm'}`;}
export const span=(a,b)=>`${time12(a)} – ${time12(b)}`;

export function Pick({label,value,onChange,items,testId,none}){
 return <div className="inst-field"><Label>{label}</Label>
  <Select value={value||''} onValueChange={onChange}><SelectTrigger className="inst-select" aria-label={label} data-testid={testId}><SelectValue placeholder={'Choose '+label.toLowerCase()}/></SelectTrigger>
   <SelectContent>{none&&<SelectItem value="none" data-testid={testId+'-none'}>{none}</SelectItem>}
    {items.map(i=><SelectItem key={i.id} value={i.id} data-testid={testId+'-'+i.id}>{i.label}</SelectItem>)}</SelectContent></Select></div>;
}

// Teachers for a batch and subject: the ones assigned to teach it come first.
export function teacherItems(setup,batchId,subjectId){
 const a=(setup.assignments||[]).find(x=>x.batch_id===batchId&&x.subject_id===subjectId);
 const mine=new Set(a?.teacher_ids||[]);
 return [...setup.staff].sort((x,y)=>(mine.has(y.user_id)-mine.has(x.user_id))).map(s=>({id:s.user_id,label:s.name+(mine.has(s.user_id)?' · teaches this':'')}));
}

export const live=list=>(list||[]).filter(i=>i.status==='active').map(i=>({id:i.id,label:i.name}));

export function ClassCard({c,onOpen,showDate}){
 const off=c.state!=='scheduled';
 const body=<>
  <span className="tt-time" data-testid={'tt-class-time-'+c.id}>{showDate?dayLabel(c.date)+', ':''}{span(c.start,c.end)}</span>
  <strong className="tt-subject">{c.subject.name}</strong>
  <span className="tt-meta">{c.batch.name}</span>
  <span className="tt-meta"><span className="tt-who"><UserRound size={13}/>{c.teacher.name}{c.uncovered&&c.state==='scheduled'?' (on leave)':''}</span>{c.room&&<span className="tt-who"><DoorOpen size={13}/>{c.room.name}</span>}</span>
  {c.uncovered&&c.state==='scheduled'&&<span className="tt-flag is-cancelled" data-testid={'tt-class-uncovered-'+c.id}><UserX size={13}/>No teacher yet</span>}
  {c.substitute&&c.state==='scheduled'&&<span className="tt-flag" data-testid={'tt-class-substitute-'+c.id}><UserCheck size={13}/>Substitute{c.instead_of?' for '+c.instead_of:''}</span>}
  {c.state==='cancelled'&&<span className="tt-flag is-cancelled" data-testid={'tt-class-cancelled-'+c.id}><Ban size={13}/>Cancelled{c.cancel_reason?': '+c.cancel_reason:''}</span>}
  {c.state==='holiday'&&<span className="tt-flag is-holiday" data-testid={'tt-class-holiday-'+c.id}><CalendarOff size={13}/>Holiday</span>}
  {c.edited&&c.state==='scheduled'&&<span className="tt-flag" data-testid={'tt-class-changed-'+c.id}><PencilLine size={13}/>Changed</span>}
  {c.files?.length>0&&<span className="tt-flag" data-testid={'tt-class-files-'+c.id}><Paperclip size={13}/>{c.files.length} file{c.files.length===1?'':'s'}</span>}
 </>;
 const cls='tt-class'+(off?' is-off':'');
 return onOpen?<button type="button" className={cls+' is-button'} onClick={()=>onOpen(c)} data-testid={'tt-class-'+c.id}>{body}</button>
  :<div className={cls} data-testid={'tt-class-'+c.id}>{body}</div>;
}

const WHAT={teacher:'Teacher',batch:'Batch',room:'Room'};

// A clash refusal from the server, with one-tap fixes (a free room, a free teacher).
export function ClashPanel({info,setup,onFix}){
 if(!info)return null;
 const name=(list,id)=>(list||[]).find(i=>i.id===id)?.name||'';
 const fixes=info.fixes||{},kinds=new Set(info.clashes.flatMap(c=>c.what));
 const rooms=kinds.has('batch')?[]:(kinds.has('room')?fixes.rooms||[]:[]),teachers=kinds.has('batch')?[]:(kinds.has('teacher')?fixes.teachers||[]:[]);
 return <div className="tt-clash" role="alert" data-testid="tt-clash">
  <strong data-testid="tt-clash-message">{info.message}</strong>
  <ul>{info.clashes.slice(0,6).map((c,i)=><li key={i} data-testid={'tt-clash-'+i}>
   {dayLabel(c.date)}, {span(c.start,c.end)}: {c.what.map(w=>WHAT[w]).join(', ')} already busy with {name(setup.subjects,c.with.subject_id)} · {name(setup.batches,c.with.batch_id)} ({span(c.with.start,c.with.end)})</li>)}
   {info.clash_count>6&&<li>and {info.clash_count-6} more</li>}</ul>
  {kinds.has('batch')&&<p className="inst-muted inst-small" data-testid="tt-clash-batch">The batch itself has a class then, so pick another time.</p>}
  {(rooms.length>0||teachers.length>0)&&<div className="tt-fixes"><span>Free at all these times:</span>
   {rooms.slice(0,4).map(r=><button type="button" key={r.id} className="inst-chip is-button" onClick={()=>onFix({room_id:r.id})} data-testid={'tt-fix-room-'+r.id}>Use {r.name}</button>)}
   {teachers.slice(0,4).map(t=><button type="button" key={t.id} className="inst-chip is-button" onClick={()=>onFix({teacher_id:t.id})} data-testid={'tt-fix-teacher-'+t.id}>Give to {t.name}{t.teaches_subject?' (teaches this)':''}</button>)}
  </div>}
 </div>;
}
