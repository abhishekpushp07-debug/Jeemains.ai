import React,{useCallback,useEffect,useState} from 'react';
import {CalendarPlus,ChevronLeft,ChevronRight,PartyPopper,SlidersHorizontal} from 'lucide-react';
import {api} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {ClassCard,Pick,addDays,dayLabel,istToday,live,mondayOf} from './ttParts';
import {AddClassDialog} from './AddClassDialog';
import {ClassDialog} from './ClassDialog';
import {CalendarButton} from '../workload/CalendarButton';

function useWeek(iid,start,filter){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const reload=useCallback(()=>{
  const q=new URLSearchParams({start});
  for(const k of ['batch','teacher','room'])if(filter[k]&&filter[k]!=='none')q.set(k,filter[k]);
  return api(`/institutes/${iid}/timetable/week?${q}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message));
 },[iid,start,filter]);
 useEffect(()=>{reload();},[reload]);
 return {data,error,reload};
}

function useSetupFor(iid,staff){
 const [setup,setSetup]=useState(null);
 useEffect(()=>{if(staff)api('/institutes/'+iid+'/setup').then(setSetup).catch(()=>setSetup(null));},[iid,staff]);
 return setup;
}

function WeekBar({start,setStart,today}){
 const end=addDays(start,6);
 return <div className="tt-weekbar" data-testid="tt-weekbar">
  <Button size="icon" variant="outline" onClick={()=>setStart(addDays(start,-7))} aria-label="Previous week" data-testid="tt-week-prev"><ChevronLeft size={17}/></Button>
  <strong className="tt-week-label" data-testid="tt-week-label">{dayLabel(start)} – {dayLabel(end)}</strong>
  <Button size="icon" variant="outline" onClick={()=>setStart(addDays(start,7))} aria-label="Next week" data-testid="tt-week-next"><ChevronRight size={17}/></Button>
  {start!==mondayOf(today)&&<Button variant="ghost" size="sm" onClick={()=>setStart(mondayOf(today))} data-testid="tt-week-this">This week</Button>}
 </div>;
}

function Filters({setup,filter,setFilter,role,uid}){
 const [open,setOpen]=useState(false);
 const f=(k,v)=>setFilter(o=>({...o,[k]:v}));
 const staff=setup.staff.map(s=>({id:s.user_id,label:s.name}));
 const on=Object.values(filter).filter(v=>v!=='none').length;
 return <>
  <button type="button" className="tt-filters-toggle" aria-expanded={open} onClick={()=>setOpen(v=>!v)} data-testid="tt-filters-toggle"><SlidersHorizontal size={15}/>Filter{on?` (${on})`:''}</button>
  <div className={'tt-filters'+(open?' is-open':'')} data-testid="tt-filters">
  <Pick label="Batch" value={filter.batch} onChange={v=>f('batch',v)} items={live(setup.batches)} none="All batches" testId="tt-filter-batch"/>
  <Pick label="Teacher" value={filter.teacher} onChange={v=>f('teacher',v)} items={role==='teacher'?staff.map(s=>s.id===uid?{...s,label:'Only my classes'}:s):staff} none="All teachers" testId="tt-filter-teacher"/>
  <Pick label="Room" value={filter.room} onChange={v=>f('room',v)} items={live(setup.rooms)} none="All rooms" testId="tt-filter-room"/>
 </div></>;
}

function Day({day,today,classes,holiday,onOpen,onAdd}){
 return <section className={'tt-day'+(day===today?' is-today':'')} data-testid={'tt-day-'+day}>
  <header className="tt-day-head"><strong>{dayLabel(day)}</strong>{day===today&&<span className="inst-chip">Today</span>}
   {onAdd&&day>=today&&<button type="button" className="tt-day-add" onClick={()=>onAdd(day)} aria-label={'Add a class on '+dayLabel(day)} data-testid={'tt-day-add-'+day}><CalendarPlus size={15}/></button>}</header>
  {holiday&&<p className="tt-holiday" data-testid={'tt-day-holiday-'+day}><PartyPopper size={14}/>{holiday}</p>}
  {classes.length?classes.map(c=><ClassCard key={c.id} c={c} onOpen={onOpen}/>):<p className="inst-muted inst-small" data-testid={'tt-day-empty-'+day}>No classes</p>}
 </section>;
}

export default function TimetablePage(){
 const {inst}=useInstitute();const {user}=useAuth();const staff=inst.role!=='student';
 const today=istToday();
 const [start,setStart]=useState(()=>mondayOf(today));
 const [filter,setFilter]=useState({batch:'none',teacher:'none',room:'none'});
 const {data,error,reload}=useWeek(inst.id,start,filter);
 const setup=useSetupFor(inst.id,staff);
 const [adding,setAdding]=useState(null),[open,setOpen]=useState(null);
 const manage=data?.can_manage&&setup;
 const holidayOn=d=>(data?.holidays||[]).find(h=>h.start<=d&&h.end>=d)?.name;
 return <div className="tt-page" data-testid="timetable-page">
  <div className="tt-top">
   <WeekBar start={start} setStart={setStart} today={today}/>
   {inst.parts?.workload&&<CalendarButton inst={inst}/>}
   {manage&&<Button className="btn btn-primary" onClick={()=>setAdding(today)} data-testid="tt-add-open"><CalendarPlus size={16}/>Add class</Button>}
  </div>
  {staff&&setup&&<Filters setup={setup} filter={filter} setFilter={setFilter} role={inst.role} uid={user?.id}/>}
  <ErrorBox error={error} retry={reload}/>
  {!data&&!error&&<Loading/>}
  {data&&<div className="tt-week" data-testid="tt-week">{data.days.map(d=><Day key={d} day={d} today={data.today} holiday={holidayOn(d)}
   classes={data.classes.filter(c=>c.date===d)} onOpen={manage?setOpen:null} onAdd={manage?setAdding:null}/>)}</div>}
  {data&&!data.classes.length&&<p className="inst-muted tt-none" data-testid="tt-week-none">{manage?'No classes this week yet. Add your first weekly class.':'No classes this week.'}</p>}
  {adding&&<AddClassDialog iid={inst.id} setup={setup} day={adding} onClose={()=>setAdding(null)} onSaved={reload}/>}
  {open&&<ClassDialog iid={inst.id} c={open} setup={setup} onClose={()=>setOpen(null)} onChanged={reload}/>}
 </div>;
}
