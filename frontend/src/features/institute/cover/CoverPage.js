import React,{useEffect,useState} from 'react';
import {CalendarOff,Undo2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {toast} from 'sonner';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {useInstitute} from '../instituteContext';
import {ClassCard,Pick,addDays,dayLabel,istToday,mondayOf,span} from '../timetable/ttParts';
import {CoverDialog,FIXES} from './CoverDialog';

function useGet(path,bump){
 const [data,setData]=useState(null),[error,setError]=useState('');
 useEffect(()=>{api(path).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message));},[path,bump]);
 return {data,error};
}

function Uncovered({iid,bump,onChanged}){
 const {data,error}=useGet(`/institutes/${iid}/cover/uncovered`,bump);
 const [open,setOpen]=useState(null);
 return <section className="inst-card cv-card" data-testid="cover-uncovered">
  <h3>Uncovered classes{data?` (${data.items.length})`:''}</h3>
  <ErrorBox error={error}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted" data-testid="cover-uncovered-none">Every class has a teacher.</p>}
  {data&&data.items.length>0&&<ul className="cv-list">{data.items.map(c=><li key={c.id} className="cv-row cv-uncovered" data-testid={'cover-uncovered-'+c.id}>
   <span className="cv-row-main"><ClassCard c={c} showDate/></span>
   <span className="cv-fixes">{FIXES.map(([k,l,I])=><Button key={k} size="sm" variant={k==='sub'?'default':'outline'} className={k==='sub'?'btn btn-primary':''} onClick={()=>setOpen({c,mode:k})} data-testid={`cover-fix-${k}-${c.id}`}><I size={14}/>{l}</Button>)}</span>
  </li>)}</ul>}
  {open&&<CoverDialog iid={iid} c={open.c} mode={open.mode} onClose={()=>setOpen(null)} onDone={onChanged}/>}
 </section>;
}

// A teacher's classes in this week and the next two, for a one-class leave.
function useUpcoming(iid,teacher,on){
 const [items,setItems]=useState([]);
 useEffect(()=>{
  if(!on||!teacher)return;
  const m=mondayOf(istToday());
  Promise.all([0,7,14].map(n=>api(`/institutes/${iid}/timetable/week?start=${addDays(m,n)}&teacher=${teacher}`)))
   .then(ws=>setItems(ws.flatMap(w=>w.classes).filter(c=>c.state==='scheduled'&&!c.begun&&!c.uncovered))).catch(()=>setItems([]));
 },[iid,teacher,on]);
 return items;
}

function LeaveForm({iid,manage,staff,me,onSaved}){
 const [f,setF]=useState({teacher:manage?'':me,kind:'days',from:istToday(),to:'',cls:'',reason:''}),[busy,setBusy]=useState(false),[result,setResult]=useState(null);
 const set=v=>setF(o=>({...o,...v}));
 const upcoming=useUpcoming(iid,f.teacher,f.kind==='one');
 const ready=f.teacher&&(f.kind==='one'?f.cls:f.from);
 async function save(e){e.preventDefault();setBusy(true);
  const body={teacher_id:f.teacher,reason:f.reason,...(f.kind==='one'?{class_id:f.cls}:{from_date:f.from,to_date:f.to||null})};
  try{const r=await post(`/institutes/${iid}/cover/leaves`,body);toast.success(r.message);setResult(r);onSaved();set({cls:'',reason:''});}catch(err){toast.error(err.message);}
  setBusy(false);}
 return <section className="inst-card cv-card" data-testid="cover-leave-form">
  <h3><CalendarOff size={18}/>Mark leave</h3>
  <form className="tt-form" onSubmit={save}>
   {manage&&<Pick label="Teacher" value={f.teacher} onChange={v=>set({teacher:v,cls:''})} items={staff} testId="cover-leave-teacher"/>}
   <div className="inst-subnav" role="group" aria-label="Leave for">{[['days','A day or a few days'],['one','One class']].map(([k,l])=><button type="button" key={k} className={f.kind===k?'is-on':''} aria-pressed={f.kind===k} onClick={()=>set({kind:k})} data-testid={'cover-leave-kind-'+k}>{l}</button>)}</div>
   {f.kind==='days'?<div className="inst-date-row">
    <div className="inst-field"><Label htmlFor="cover-leave-from">From</Label><Input id="cover-leave-from" type="date" min={istToday()} value={f.from} onChange={e=>set({from:e.target.value})} data-testid="cover-leave-from"/></div>
    <div className="inst-field"><Label htmlFor="cover-leave-to">To (optional)</Label><Input id="cover-leave-to" type="date" min={f.from} value={f.to} onChange={e=>set({to:e.target.value})} data-testid="cover-leave-to"/></div>
   </div>:upcoming.length?<Pick label="Class" value={f.cls} onChange={v=>set({cls:v})} items={upcoming.map(c=>({id:c.id,label:`${dayLabel(c.date)}, ${span(c.start,c.end)} · ${c.subject.name} · ${c.batch.name}`}))} testId="cover-leave-class"/>
    :<p className="inst-muted inst-small" data-testid="cover-leave-class-none">{f.teacher?'No classes in the next three weeks.':'Pick the teacher first.'}</p>}
   <div className="inst-field"><Label htmlFor="cover-leave-reason">Reason (optional, staff only)</Label><Input id="cover-leave-reason" value={f.reason} maxLength={200} onChange={e=>set({reason:e.target.value})} data-testid="cover-leave-reason"/></div>
   <Button type="submit" className="btn btn-primary" disabled={!ready||busy} data-testid="cover-leave-save">Save leave</Button>
  </form>
  {result&&<div className="cv-result" data-testid="cover-leave-result"><strong>{result.message}</strong>
   {result.affected.map(c=><ClassCard key={c.id} c={c} showDate/>)}
   {result.affected.length>0&&!manage&&<p className="inst-muted inst-small">Your manager can now give these classes to someone else.</p>}</div>}
 </section>;
}

function Leaves({iid,bump,onChanged}){
 const {data,error}=useGet(`/institutes/${iid}/cover/leaves`,bump);
 async function withdraw(l){if(!window.confirm('Withdraw this leave? Classes still waiting for cover go back to the teacher.'))return;
  try{const r=await post(`/institutes/${iid}/cover/leaves/${l.id}/withdraw`);toast.success(r.message);onChanged();}catch(e){toast.error(e.message);}}
 return <section className="inst-card cv-card" data-testid="cover-leaves">
  <h3>Leave</h3>
  <ErrorBox error={error}/>
  {data&&!data.items.length&&<p className="inst-muted" data-testid="cover-leaves-none">No leave marked.</p>}
  {data&&data.items.length>0&&<ul className="cv-list">{data.items.map(l=><li key={l.id} className="cv-row" data-testid={'cover-leave-'+l.id}>
   <span className="cv-row-main"><strong>{l.teacher.name}</strong>
    <small>{l.from_date===l.to_date?dayLabel(l.from_date):`${dayLabel(l.from_date)} to ${dayLabel(l.to_date)}`}{l.one_class?' · one class':''}{l.reason?' · '+l.reason:''}</small>
    <small className={l.uncovered?'cv-open':''} data-testid={'cover-leave-open-'+l.id}>{l.uncovered?`${l.uncovered} class${l.uncovered===1?' still needs':'es still need'} cover`:'All classes covered'}</small></span>
   {l.can_withdraw&&<Button size="sm" variant="ghost" onClick={()=>withdraw(l)} data-testid={'cover-leave-withdraw-'+l.id}><Undo2 size={14}/>Withdraw</Button>}
  </li>)}</ul>}
 </section>;
}

export default function CoverPage(){
 const {inst}=useInstitute();const {user}=useAuth();const manage=['owner','manager'].includes(inst.role);
 const [bump,setBump]=useState(0);const reload=()=>setBump(v=>v+1);
 const [setup,setSetup]=useState(null);
 useEffect(()=>{api('/institutes/'+inst.id+'/setup').then(setSetup).catch(()=>setSetup({staff:[]}));},[inst.id]);
 const me=user?.id;
 if(!setup)return <Loading/>;
 return <div className="cv-page" data-testid="cover-page">
  {manage&&<Uncovered iid={inst.id} bump={bump} onChanged={reload}/>}
  <div className="cv-two">
   <LeaveForm iid={inst.id} manage={manage} me={me} staff={setup.staff.map(s=>({id:s.user_id,label:s.name}))} onSaved={reload}/>
   <Leaves iid={inst.id} bump={bump} onChanged={reload}/>
  </div>
 </div>;
}
