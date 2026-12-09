import React,{useState} from 'react';
import {Copy,RefreshCw} from 'lucide-react';
import {toast} from 'sonner';
import {patch,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {AddRow,Archived,ItemRow,act,slug} from './setupParts';

function Code({iid,batch,reload}){
 if(!batch.code)return null;
 async function copy(){try{await navigator.clipboard.writeText(batch.code);toast.success('Join code copied.');}catch{toast.message('Join code: '+batch.code);}}
 return <span className="inst-code" data-testid={'batch-code-'+batch.id}>
  <span className="inst-code-label">Join code</span><b data-testid={'batch-code-value-'+batch.id}>{batch.code}</b>
  <Button size="icon" variant="ghost" onClick={copy} aria-label={'Copy join code of '+batch.name} data-testid={'batch-code-copy-'+batch.id}><Copy size={15}/></Button>
  <Button size="icon" variant="ghost" onClick={()=>act(()=>post(`/institutes/${iid}/setup/batches/${batch.id}/code`),reload)} aria-label={'New join code for '+batch.name} title="New code (the old one stops working)" data-testid={'batch-code-new-'+batch.id}><RefreshCw size={15}/></Button>
 </span>;
}

function Course({iid,course,batches,manage,reload,showArchived}){
 const base=`/institutes/${iid}/setup/`;
 const mine=batches.filter(b=>b.course_id===course.id&&(showArchived||b.status==='active'));
 return <section className="inst-course" data-testid={'course-'+course.id}>
  <ul className="inst-items"><ItemRow item={course} manage={manage} testId={'course-row-'+course.id}
   onRename={name=>act(()=>patch(base+'courses/'+course.id,{name}),reload)}
   onArchive={archived=>act(()=>patch(base+'courses/'+course.id,{archived}),reload)}>
   <span className="inst-muted-chip">{(n=>n===1?'1 batch':n+' batches')(mine.filter(b=>b.status==='active').length)}</span></ItemRow></ul>
  {course.status==='active'&&<div className="inst-course-batches">
   <ul className="inst-items">{mine.map(b=><ItemRow key={b.id} item={b} manage={manage} testId={'batch-row-'+b.id}
    onRename={name=>act(()=>patch(base+'batches/'+b.id,{name}),reload)}
    onArchive={archived=>act(()=>patch(base+'batches/'+b.id,{archived}),reload)}>
    {b.status==='active'&&<Code iid={iid} batch={b} reload={reload}/>}</ItemRow>)}</ul>
   {!mine.length&&<p className="inst-muted">No batches yet.</p>}
   {manage&&<AddRow placeholder={'New batch in '+course.name+', e.g. Morning A'} testId={'batch-add-'+slug(course.name)}
    onAdd={name=>act(()=>post(base+'batches',{name,course_id:course.id}),reload)}/>}
  </div>}
 </section>;
}

export default function SetupBatches({iid,data,reload}){
 const [showArchived,setShowArchived]=useState(false);
 const manage=data.can_manage;
 const courses=data.courses.filter(c=>showArchived||c.status==='active');
 const archivedCount=data.courses.filter(c=>c.status==='archived').length+data.batches.filter(b=>b.status==='archived').length;
 return <div className="inst-setup-pane" data-testid="setup-batches">
  <p className="inst-muted">A course is a programme (for example "JEE 2027 Two-Year"); its batches are the groups that sit together. Each batch has its own join code for students.</p>
  {courses.map(c=><Course key={c.id} iid={iid} course={c} batches={data.batches} manage={manage} reload={reload} showArchived={showArchived}/>)}
  {!courses.length&&<p className="inst-empty" data-testid="setup-courses-empty">No courses yet. Add your first course below.</p>}
  {manage&&<AddRow placeholder="New course, e.g. JEE 2027 Two-Year" testId="course-add" onAdd={name=>act(()=>post(`/institutes/${iid}/setup/courses`,{name}),reload)}/>}
  <Archived count={archivedCount} open={showArchived} onToggle={()=>setShowArchived(v=>!v)} testId="setup-batches-archived-toggle"/>
 </div>;
}
