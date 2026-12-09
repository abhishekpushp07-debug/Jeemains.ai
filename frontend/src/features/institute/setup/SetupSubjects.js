import React,{useState} from 'react';
import {patch,post,put} from '../../../lib/api';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';
import {AddRow,Archived,ItemRow,act} from './setupParts';

function Teachers({iid,data,reload}){
 const batches=data.batches.filter(b=>b.status==='active');
 const subjects=data.subjects.filter(s=>s.status==='active');
 const [bid,setBid]=useState(batches[0]?.id||'');
 const batch=batches.find(b=>b.id===bid)||batches[0];
 if(!batches.length||!subjects.length)return <p className="inst-muted" data-testid="setup-teachers-empty">Add at least one batch and one subject to choose who teaches what.</p>;
 const course=Object.fromEntries(data.courses.map(c=>[c.id,c.name]));
 const now=s=>(data.assignments.find(a=>a.batch_id===batch.id&&a.subject_id===s)?.teacher_ids)||[];
 const toggle=(s,t)=>{const cur=now(s);const next=cur.includes(t)?cur.filter(x=>x!==t):[...cur,t].slice(0,5);return act(()=>put(`/institutes/${iid}/setup/assignments`,{batch_id:batch.id,subject_id:s,teacher_ids:next}),reload);};
 return <div className="inst-teachers" data-testid="setup-teachers">
  <h3>Who teaches what</h3>
  <Select value={batch.id} onValueChange={setBid}>
   <SelectTrigger className="inst-select" aria-label="Batch" data-testid="setup-teachers-batch"><SelectValue/></SelectTrigger>
   <SelectContent>{batches.map(b=><SelectItem key={b.id} value={b.id} data-testid={'setup-teachers-batch-'+b.id}>{b.name} · {course[b.course_id]}</SelectItem>)}</SelectContent>
  </Select>
  <ul className="inst-assign">{subjects.map(s=><li key={s.id} data-testid={'assign-'+s.id}>
   <strong>{s.name}</strong>
   <span className="inst-chips">{data.staff.map(t=>{const on=now(s.id).includes(t.user_id);return <button key={t.user_id} type="button" className={'inst-chip'+(on?' is-on':'')} aria-pressed={on} disabled={!data.can_manage} onClick={()=>toggle(s.id,t.user_id)} data-testid={`assign-${s.id}-${t.user_id}`}>{t.name}</button>;})}</span>
  </li>)}</ul>
  {data.staff.length<2&&<p className="inst-note">Teachers you add in People will show here.</p>}
 </div>;
}

export default function SetupSubjects({iid,data,reload}){
 const [showArchived,setShowArchived]=useState(false);
 const base=`/institutes/${iid}/setup/subjects`;
 const list=data.subjects.filter(s=>showArchived||s.status==='active');
 return <div className="inst-setup-pane" data-testid="setup-subjects">
  <ul className="inst-items">{list.map(s=><ItemRow key={s.id} item={s} manage={data.can_manage} testId={'subject-row-'+s.id}
   onRename={name=>act(()=>patch(base+'/'+s.id,{name}),reload)} onArchive={archived=>act(()=>patch(base+'/'+s.id,{archived}),reload)}/>)}</ul>
  {!list.length&&<p className="inst-empty" data-testid="setup-subjects-empty">No subjects yet.</p>}
  {data.can_manage&&<AddRow placeholder="New subject, e.g. Physics" testId="subject-add" onAdd={name=>act(()=>post(base,{name}),reload)}/>}
  <Archived count={data.subjects.filter(s=>s.status==='archived').length} open={showArchived} onToggle={()=>setShowArchived(v=>!v)} testId="setup-subjects-archived-toggle"/>
  <Teachers iid={iid} data={data} reload={reload}/>
 </div>;
}
