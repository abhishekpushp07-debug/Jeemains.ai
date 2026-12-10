import React,{useEffect,useMemo,useRef,useState} from 'react';
import {Check,RotateCcw} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {dayLabel,span} from '../timetable/ttParts';
import {ClassFiles} from '../drive/ClassFiles';

export const MARKS=[['present','P','Present'],['absent','A','Absent'],['late','L','Late'],['excused','E','Excused']];

function Row({s,mark,set,disabled}){
 return <li className={'at-row is-'+mark} data-testid={'att-row-'+s.id}>
  <span className="at-name">{s.name}{!s.in_batch&&<small> (no longer in this batch)</small>}</span>
  <span className="at-marks" role="radiogroup" aria-label={'Mark '+s.name}>{MARKS.map(([k,short,long])=><button type="button" key={k} role="radio" aria-checked={mark===k} aria-label={long}
   className={'at-mark is-'+k+(mark===k?' is-on':'')} disabled={disabled} onClick={()=>set(s.id,k)} data-testid={`att-${k}-${s.id}`}>{short}</button>)}</span>
 </li>;
}

// prefill (optional, e.g. from online Join): marks for students not marked yet; a saved mark always wins.
export function AttendanceSheet({iid,classId,onClose,onSaved,prefill,hint}){
 const [data,setData]=useState(null),[error,setError]=useState(''),[marks,setMarks]=useState({}),[start,setStart]=useState({}),[topic,setTopic]=useState(''),[busy,setBusy]=useState(false);
 const pre=useRef(prefill);
 useEffect(()=>{api(`/institutes/${iid}/attendance/classes/${classId}`).then(v=>{
  const m=Object.fromEntries(v.students.map(s=>[s.id,s.mark||pre.current?.[s.id]||'present']));setData(v);setMarks(m);
  setStart(Object.fromEntries(v.students.map(s=>[s.id,s.mark||'present'])));setTopic(v.topic||'');}).catch(e=>setError(e.message));},[iid,classId]);
 const count=useMemo(()=>Object.fromEntries(MARKS.map(([k])=>[k,Object.values(marks).filter(v=>v===k).length])),[marks]);
 const changed=JSON.stringify(marks)!==JSON.stringify(start)||topic!==(data?.topic||'');
 const set=(id,k)=>setMarks(o=>({...o,[id]:k}));
 async function save(){setBusy(true);
  try{const r=await put(`/institutes/${iid}/attendance/classes/${classId}`,{marks,topic});toast.success(r.message);onSaved?.();onClose();}catch(e){toast.error(e.message);}setBusy(false);}
 const c=data?.class;
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="tt-dialog at-dialog" data-testid="att-sheet">
  <DialogHeader><DialogTitle>{c?`${c.subject.name} · ${c.batch.name}`:'Attendance'}</DialogTitle>
   <DialogDescription>{c?`${dayLabel(c.date)}, ${span(c.start,c.end)} · ${c.teacher.name}`:''}</DialogDescription></DialogHeader>
  {error&&<p className="inst-problem" data-testid="att-error">{error}</p>}
  {!data&&!error&&<Loading/>}
  {data&&<>
   {!data.can_mark&&<p className="inst-muted" data-testid="att-why-not">{data.why_not}</p>}
   {data.can_mark&&hint&&<p className="inst-muted inst-small" data-testid="att-prefill-note">{hint}</p>}
   {!data.students.length?<p className="inst-muted" data-testid="att-empty">No students in this batch yet.</p>:<>
    <div className="at-bar">
     <span className="at-counts" data-testid="att-counts">{MARKS.map(([k,,long])=><span key={k} className={'is-'+k}>{count[k]} {long.toLowerCase()}</span>)}</span>
     {data.can_mark&&<span className="at-tools">
      <Button size="sm" variant="outline" onClick={()=>setMarks(Object.fromEntries(Object.keys(marks).map(k=>[k,'present'])))} data-testid="att-all-present"><Check size={14}/>All present</Button>
      <Button size="sm" variant="ghost" disabled={!changed} onClick={()=>{setMarks(start);setTopic(data.topic||'');}} data-testid="att-undo"><RotateCcw size={14}/>Undo</Button></span>}
    </div>
    <ul className="at-list">{data.students.map(s=><Row key={s.id} s={s} mark={marks[s.id]} set={set} disabled={!data.can_mark}/>)}</ul>
    <div className="inst-field"><Label htmlFor="att-topic">Topic taught (optional)</Label><Input id="att-topic" value={topic} maxLength={200} disabled={!data.can_mark} placeholder="e.g. Projectile motion" onChange={e=>setTopic(e.target.value)} data-testid="att-topic"/></div>
    {data.can_mark&&<Button className="btn btn-primary at-save" disabled={busy||(data.saved&&!changed)} onClick={save} data-testid="att-save">{data.saved?'Save changes':'Save attendance'}</Button>}
   </>}
   <ClassFiles iid={iid} classId={classId} files={c.files}/>
  </>}
 </DialogContent></Dialog>;
}
