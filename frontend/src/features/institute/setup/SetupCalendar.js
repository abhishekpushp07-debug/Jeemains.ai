import React,{useState} from 'react';
import {Trash2} from 'lucide-react';
import {del,post,put} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {act} from './setupParts';

const show=d=>new Date(d+'T00:00:00+05:30').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Kolkata'});

function YearForm({iid,year,manage,reload}){
 const [start,setStart]=useState(year?.start||''),[end,setEnd]=useState(year?.end||'');
 const changed=start&&end&&(start!==year?.start||end!==year?.end);
 return <div className="inst-card inst-form-card" data-testid="setup-year">
  <h3>Academic year</h3>
  {year&&<p className="inst-muted" data-testid="setup-year-now">{show(year.start)} to {show(year.end)}</p>}
  {manage&&<div className="inst-date-row">
   <div className="inst-field"><Label htmlFor="year-start">Starts</Label><Input id="year-start" type="date" value={start} onChange={e=>setStart(e.target.value)} data-testid="setup-year-start"/></div>
   <div className="inst-field"><Label htmlFor="year-end">Ends</Label><Input id="year-end" type="date" value={end} onChange={e=>setEnd(e.target.value)} data-testid="setup-year-end"/></div>
   <Button className="btn btn-primary" disabled={!changed} onClick={()=>act(()=>put(`/institutes/${iid}/setup/year`,{start,end}),reload)} data-testid="setup-year-save">Save year</Button>
  </div>}
 </div>;
}

function HolidayForm({iid,reload}){
 const [name,setName]=useState(''),[start,setStart]=useState(''),[end,setEnd]=useState(''),[busy,setBusy]=useState(false);
 async function add(e){e.preventDefault();setBusy(true);const ok=await act(()=>post(`/institutes/${iid}/setup/holidays`,{name:name.trim(),start,...(end?{end}:{})}),reload);setBusy(false);if(ok){setName('');setStart('');setEnd('');}}
 return <form className="inst-date-row" onSubmit={add} data-testid="holiday-add">
  <div className="inst-field inst-grow"><Label htmlFor="hol-name">Holiday</Label><Input id="hol-name" value={name} maxLength={60} placeholder="e.g. Diwali" onChange={e=>setName(e.target.value)} data-testid="holiday-add-name"/></div>
  <div className="inst-field"><Label htmlFor="hol-start">From</Label><Input id="hol-start" type="date" value={start} onChange={e=>setStart(e.target.value)} data-testid="holiday-add-start"/></div>
  <div className="inst-field"><Label htmlFor="hol-end">To (optional)</Label><Input id="hol-end" type="date" value={end} min={start||undefined} onChange={e=>setEnd(e.target.value)} data-testid="holiday-add-end"/></div>
  <Button type="submit" className="btn btn-primary" disabled={busy||!name.trim()||!start} data-testid="holiday-add-submit">Add holiday</Button>
 </form>;
}

export default function SetupCalendar({iid,data,reload}){
 const manage=data.can_manage;
 return <div className="inst-setup-pane" data-testid="setup-calendar">
  <YearForm key={JSON.stringify(data.year)} iid={iid} year={data.year} manage={manage} reload={reload}/>
  <div className="inst-card inst-form-card" data-testid="setup-holidays">
   <h3>Holidays</h3>
   <p className="inst-muted">Classes on a holiday are left out of the timetable.</p>
   <ul className="inst-items">{data.holidays.map(h=><li key={h.id} className="inst-item" data-testid={'holiday-'+h.id}>
    <strong className="inst-item-name">{h.name}</strong>
    <span className="inst-item-extra inst-muted-chip">{h.start===h.end?show(h.start):`${show(h.start)} to ${show(h.end)}`}</span>
    {manage&&<span className="inst-item-actions"><Button size="icon" variant="ghost" onClick={()=>act(()=>del(`/institutes/${iid}/setup/holidays/${h.id}`),reload)} aria-label={'Remove '+h.name} data-testid={'holiday-remove-'+h.id}><Trash2 size={15}/></Button></span>}
   </li>)}</ul>
   {!data.holidays.length&&<p className="inst-empty" data-testid="setup-holidays-empty">No holidays yet.</p>}
   {manage&&<HolidayForm iid={iid} reload={reload}/>}
  </div>
 </div>;
}
