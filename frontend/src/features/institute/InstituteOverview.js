import React,{useCallback,useEffect,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {CheckCircle2,Circle,HardDrive,LogOut,Sparkles,UsersRound} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {forgetInstituteState} from '../../lib/institute';
import {ErrorBox,Loading} from '../../components/Shared';
import {Button} from '../../components/ui/button';
import {useInstitute} from './instituteContext';
import {OfficeDay,StaffDesk,StudentDay,TeacherDay} from './today/TodayParts';

const OFFICE=['counsellor','front_desk','accounts'];

const gb=b=>(b/1024**3).toFixed(b>=1024**3*10?0:1)+' GB';
const NEXT=[['Add your teachers and students','people',s=>s.students>0&&s.staff>1],['Set up courses, batches, subjects and rooms','setup',s=>s.batches>0],
 ['Build the weekly timetable','timetable',s=>s.classes>0],['Mark attendance in class','',()=>false],['Make DPPs and tests from your PDFs',null,()=>false]];

function Steps({inst,setup}){
 if(NEXT.slice(0,3).every(([,,done])=>done(setup)))return null;
 return <div className="inst-card" data-testid="institute-getting-started">
  <h2>Getting started</h2>
  <p className="inst-muted">A few steps and your institute runs here. Each one opens as soon as it is available.</p>
  <ol className="inst-steps" data-testid="institute-next-steps">
   <li className="is-done"><CheckCircle2 size={18} aria-hidden="true"/>Institute started</li>
   {NEXT.map(([t,to,done],i)=><li key={t} className={done(setup)?'is-done':''} data-testid={'institute-next-step-'+(i+1)}>{done(setup)?<CheckCircle2 size={18} aria-hidden="true"/>:<Circle size={18} aria-hidden="true"/>}{t}
    {to===null?<em>Coming soon</em>:to&&!done(setup)?<Link to={`/institute/${inst.id}/${to}`} className="inst-step-open" data-testid={'institute-next-step-open-'+(i+1)}>Open</Link>:null}</li>)}
  </ol>
 </div>;
}

function useToday(iid){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const reload=useCallback(()=>api(`/institutes/${iid}/today`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{reload();},[reload]);
 return {d,error,reload};
}

function MyBatches({iid}){
 const [me,setMe]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/people/me`).then(setMe).catch(()=>{});},[iid]);
 if(!me)return null;
 return <div className="inst-card" data-testid="institute-my-batches"><h2>Your batches</h2>
  {me.batches.length?<ul className="inst-chips">{me.batches.map(b=><li key={b.id} className="inst-muted-chip" data-testid={'my-batch-'+b.id}>{b.name}{b.course?` · ${b.course}`:''}</li>)}</ul>
   :<p className="inst-muted">You are not in a batch right now. Ask your institute, or join with a batch code.</p>}
 </div>;
}

function Leave({inst}){
 const nav=useNavigate();const [sure,setSure]=useState(false);
 async function go(){try{const r=await post(`/institutes/${inst.id}/leave`);toast.success(r.message);forgetInstituteState();nav('/institute',{replace:true});}catch(e){toast.error(e.message);}}
 return <div className="inst-leave">{sure?<><span>Leave {inst.name}? You lose access at once.</span><Button size="sm" className="inst-danger-solid" onClick={go} data-testid="institute-leave-confirm">Leave</Button><Button size="sm" variant="ghost" onClick={()=>setSure(false)} data-testid="institute-leave-cancel">Stay</Button></>
  :<Button size="sm" variant="ghost" onClick={()=>setSure(true)} data-testid="institute-leave"><LogOut size={15}/>Leave this institute</Button>}</div>;
}

function Usage({inst}){
 if(!inst.limits)return null;
 const ai=inst.limits.ai_pages_month;
 return <div className="inst-usage" data-testid="institute-usage">
  <div><HardDrive size={18} aria-hidden="true"/><span>Drive</span><strong data-testid="institute-usage-drive">{gb(inst.usage.drive_bytes)} of {gb(inst.limits.drive_bytes)}</strong></div>
  <div><Sparkles size={18} aria-hidden="true"/><span>AI reading this month</span><strong data-testid="institute-usage-ai">{ai?`${inst.usage.ai_pages_month} of ${ai} pages`:'Not available yet (free machine cutting always works)'}</strong></div>
  <div><UsersRound size={18} aria-hidden="true"/><span>People</span><strong data-testid="institute-usage-people">{inst.counts.staff||0} staff · {inst.counts.students||0} students{inst.limits.students_max?` (up to ${inst.limits.students_max})`:''}</strong></div>
 </div>;
}

export default function InstituteOverview(){
 const {inst}=useInstitute();
 const {d,error,reload}=useToday(inst.id);
 const base='/institute/'+inst.id;
 return <div className="inst-overview" data-testid="institute-overview">
  <ErrorBox error={error} retry={reload}/>
  {!d&&!error&&<Loading/>}
  {d?.setup&&<Steps inst={inst} setup={d.setup}/>}
  {d&&(d.role==='student'?<StudentDay iid={inst.id} base={base} d={d}/>:d.role==='teacher'?<TeacherDay iid={inst.id} base={base} d={d} reload={reload}/>
   :OFFICE.includes(d.role)?<OfficeDay base={base} d={d} parts={inst.parts}/>:<StaffDesk iid={inst.id} base={base} d={d} reload={reload}/>)}
  <Usage inst={inst}/>
  {inst.role==='student'&&<MyBatches iid={inst.id}/>}
  <p className="inst-muted inst-exams" data-testid="institute-overview-exams">Exams: {inst.exams.join(', ')}</p>
  {inst.role!=='owner'&&<Leave inst={inst}/>}
 </div>;
}
