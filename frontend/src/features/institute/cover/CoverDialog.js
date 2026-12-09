import React,{useEffect,useState} from 'react';
import {ArrowLeftRight,Ban,CalendarClock,UserCheck} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {ClassCard,dayLabel,span,time12} from '../timetable/ttParts';

export const FIXES=[['sub','Substitute',UserCheck],['swap','Swap',ArrowLeftRight],['move','Reschedule',CalendarClock],['cancel','Cancel',Ban]];

async function act(call,done){
 try{const r=await call();toast.success(r.message);done();return true;}
 catch(e){toast.error(e.code==='timetable_clash'?e.message+' Someone changed the timetable just now; pick again.':e.message);return false;}
}

function useLoad(path){
 const [data,setData]=useState(null),[error,setError]=useState('');
 useEffect(()=>{setData(null);api(path).then(setData).catch(e=>setError(e.message));},[path]);
 return {data,error};
}

function Substitute({base,done}){
 const {data,error}=useLoad(base+'/substitutes');
 if(error)return <p className="inst-problem">{error}</p>;
 if(!data)return <Loading/>;
 if(!data.items.length)return <p className="inst-muted" data-testid="cover-sub-none">No teacher is free at this time. Try a swap or reschedule.</p>;
 return <ul className="cv-list" data-testid="cover-sub-list">{data.items.map(t=><li key={t.id} className="cv-row" data-testid={'cover-sub-'+t.id}>
  <span className="cv-row-main"><strong>{t.name}</strong>
   <small>{t.teaches_batch?'Teaches this batch':t.teaches_subject?'Teaches this subject':'Free at this time'} · {t.classes_that_day} other class{t.classes_that_day===1?'':'es'} that day</small></span>
  <Button size="sm" className="btn btn-primary" onClick={()=>act(()=>post(base+'/substitute',{teacher_id:t.id}),done)} data-testid={'cover-sub-pick-'+t.id}>Give class</Button>
 </li>)}</ul>;
}

function SwapList({items,kind,base,done,title,hint}){
 return <section className="cv-block"><h4>{title}</h4><p className="inst-muted inst-small">{hint}</p>
  {items.length?<ul className="cv-list">{items.map(o=><li key={o.id} className="cv-row" data-testid={`cover-swap-${kind}-${o.id}`}>
   <span className="cv-row-main"><ClassCard c={o} showDate/></span>
   <Button size="sm" className="btn btn-primary" onClick={()=>act(()=>post(base+'/swap',{other_id:o.id,kind}),done)} data-testid={`cover-swap-${kind}-pick-${o.id}`}>Swap</Button>
  </li>)}</ul>:<p className="inst-muted inst-small" data-testid={`cover-swap-${kind}-none`}>Nothing fits in the next week.</p>}
 </section>;
}

function Swap({base,done}){
 const {data,error}=useLoad(base+'/swaps');
 if(error)return <p className="inst-problem">{error}</p>;
 if(!data)return <Loading/>;
 return <div className="cv-swaps" data-testid="cover-swap">
  <SwapList items={data.time} kind="time" base={base} done={done} title="Swap times with another class of this batch" hint="The two classes trade their day and time; each keeps its teacher."/>
  <SwapList items={data.teacher} kind="teacher" base={base} done={done} title="Swap teachers with the same subject" hint="That class's teacher takes this one, and this class's teacher takes theirs."/>
 </div>;
}

const PER_DAY=6;

function Move({base,done}){
 const [start,setStart]=useState(''),[all,setAll]=useState({}),{data,error}=useLoad(base+'/slots'+(start?'?start='+start:''));
 if(error)return <p className="inst-problem">{error}</p>;
 if(!data)return <Loading/>;
 const days=[...new Set(data.items.map(s=>s.date))];
 return <div className="cv-slots" data-testid="cover-slots">
  <p className="inst-muted inst-small">Times when the batch, the teacher and a room are all free.</p>
  {days.map(d=>{const list=data.items.filter(s=>s.date===d),shown=all[d]?list:list.slice(0,PER_DAY);return <div key={d} className="cv-slot-day"><strong>{dayLabel(d)}</strong><div className="inst-chips">
   {shown.map(s=><button type="button" key={s.start} className="inst-chip" onClick={()=>act(()=>post(base+'/reschedule',{date:s.date,start:s.start,room_id:s.room?.id||null}),done)}
    data-testid={`cover-slot-${s.date}-${s.start}`}>{time12(s.start)}{s.room?' · '+s.room.name:''}</button>)}
   {list.length>shown.length&&<button type="button" className="inst-chip cv-more" onClick={()=>setAll(o=>({...o,[d]:true}))} data-testid={'cover-slots-more-'+d}>+{list.length-shown.length} more</button>}</div></div>;})}
  {!days.length&&<p className="inst-muted" data-testid="cover-slots-none">No free time in these days.</p>}
  <Button variant="outline" size="sm" onClick={()=>setStart(data.next_start)} data-testid="cover-slots-later">Later days</Button>
 </div>;
}

function Cancel({iid,c,done}){
 const [reason,setReason]=useState('');
 return <form className="tt-form" onSubmit={e=>{e.preventDefault();act(()=>post(`/institutes/${iid}/timetable/classes/${c.id}/cancel`,{reason}),done);}} data-testid="cover-cancel">
  <div className="inst-field"><Label htmlFor="cover-cancel-reason">Reason (the batch sees it)</Label><Input id="cover-cancel-reason" value={reason} maxLength={200} placeholder="e.g. Teacher on leave" onChange={e=>setReason(e.target.value)} data-testid="cover-cancel-reason"/></div>
  <Button type="submit" className="btn btn-primary" disabled={reason.trim().length<3} data-testid="cover-cancel-save">Cancel this class</Button>
 </form>;
}

export function CoverDialog({iid,c,mode,onClose,onDone}){
 const [m,setM]=useState(mode);
 const base=`/institutes/${iid}/cover/classes/${c.id}`;
 const done=()=>{onDone();onClose();};
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="tt-dialog" data-testid="cover-dialog">
  <DialogHeader><DialogTitle>{c.subject.name} · {c.batch.name}</DialogTitle>
   <DialogDescription>{dayLabel(c.date)}, {span(c.start,c.end)}{c.uncovered?` · ${c.teacher.name} is on leave`:` · ${c.teacher.name}`}</DialogDescription></DialogHeader>
  <div className="inst-subnav" role="tablist" aria-label="Fix">{FIXES.map(([k,l,I])=><button key={k} type="button" role="tab" aria-selected={m===k} className={m===k?'is-on':''} onClick={()=>setM(k)} data-testid={'cover-mode-'+k}><I size={15}/>{l}</button>)}</div>
  {m==='sub'&&<Substitute base={base} done={done}/>}
  {m==='swap'&&<Swap base={base} done={done}/>}
  {m==='move'&&<Move base={base} done={done}/>}
  {m==='cancel'&&<Cancel iid={iid} c={c} done={done}/>}
 </DialogContent></Dialog>;
}
