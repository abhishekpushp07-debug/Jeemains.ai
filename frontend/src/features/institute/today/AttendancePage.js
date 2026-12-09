import React,{useEffect,useState} from 'react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {useInstitute} from '../instituteContext';
import {Pick} from '../timetable/ttParts';

export default function AttendancePage(){
 const {inst}=useInstitute();
 const [batches,setBatches]=useState(null),[batch,setBatch]=useState(''),[data,setData]=useState(null),[error,setError]=useState('');
 useEffect(()=>{api('/institutes/'+inst.id+'/setup').then(s=>setBatches(s.batches.filter(b=>b.status==='active').map(b=>({id:b.id,label:b.name})))).catch(e=>setError(e.message));},[inst.id]);
 useEffect(()=>{if(!batch)return;setData(null);setError('');api(`/institutes/${inst.id}/attendance/batches/${batch}`).then(setData).catch(e=>setError(e.message));},[inst.id,batch]);
 if(!batches)return error?<ErrorBox error={error}/>:<Loading/>;
 return <div className="nt-page" data-testid="attendance-page">
  <div className="tt-filters is-open"><Pick label="Batch" value={batch} onChange={setBatch} items={batches} testId="att-batch"/></div>
  {!batch&&<p className="inst-muted" data-testid="att-pick-batch">Pick a batch to see each student's attendance. Lowest comes first.</p>}
  <ErrorBox error={error}/>
  {batch&&!data&&!error&&<Loading/>}
  {data&&<>
   <p className="inst-muted" data-testid="att-classes-marked">{data.classes_marked} class{data.classes_marked===1?'':'es'} marked so far. Present and late count as attended; excused is left out.</p>
   {data.items.length?<div className="inst-preview-table at-table-wrap"><table className="at-table" data-testid="att-table">
    <thead><tr><th>Student</th><th>Overall</th>{data.subjects.map(s=><th key={s}>{s}</th>)}</tr></thead>
    <tbody>{data.items.map(r=><tr key={r.id} data-testid={'att-student-'+r.id}><td>{r.name}</td>
     <td className={r.percent!=null&&r.percent<75?'is-low':''} data-testid={'att-student-pct-'+r.id}>{r.percent==null?'—':r.percent+'%'}</td>
     {data.subjects.map(s=><td key={s} className={r.subjects[s]!=null&&r.subjects[s]<75?'is-low':''}>{r.subjects[s]==null?'—':r.subjects[s]+'%'}</td>)}</tr>)}</tbody>
   </table></div>:<p className="inst-muted" data-testid="att-none">No students in this batch yet.</p>}
  </>}
 </div>;
}
