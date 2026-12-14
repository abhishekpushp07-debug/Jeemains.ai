import React,{useEffect,useState} from 'react';
import {Plus,Minus,History} from 'lucide-react';
import {api,put} from '../../lib/api';
import {Button} from '../ui/button';
import {Input} from '../ui/input';
import {Dialog,DialogContent,DialogTitle,DialogDescription} from '../ui/dialog';
import {Field,dayIST} from './MasterShared';
import {toast} from 'sonner';

// Phase 55: the home series' ONE date source. Opened days are locked; the first save clears TBC; every save is audited (who, when, old → new).
const nextDay=d=>{const x=new Date(d+'T00:00:00Z');x.setUTCDate(x.getUTCDate()+1);return x.toISOString().slice(0,10);};

function Audit({rows}){
 if(!rows?.length)return <p className="master-hint" data-testid="series-dates-audit-empty">No date edits yet.</p>;
 return <ul className="admin-list" data-testid="series-dates-audit">{rows.slice(0,10).map((r,i)=><li key={i} className="admin-row" data-testid={'series-dates-audit-'+i}><div className="admin-row-main">
  <strong>{new Date(r.at*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})} IST · {r.by_email||r.by}</strong>
  <small>{r.changes.map(c=>`Day ${c.day}: ${c.old||'—'} → ${c.new||'removed'}`).join(' · ')||'Times only'}{r.placeholder_cleared?' · TBC cleared':''} · last start {r.last_start}</small></div></li>)}</ul>;
}

export function SeriesDateEditor({open,onClose,seriesId,onSaved}){
 const [d,setD]=useState(null),[days,setDays]=useState([]),[last,setLast]=useState(''),[busy,setBusy]=useState(false);
 useEffect(()=>{if(!open)return;api(`/admin/master/series/${seriesId}/dates`).then(x=>{setD(x);setDays(x.days.map(y=>y.date));setLast(x.last_start);}).catch(e=>toast.error(e.message));},[open,seriesId]);
 async function save(){setBusy(true);try{const r=await put(`/admin/master/series/${seriesId}/dates`,{dates:days,last_start:last,version:d.version});toast.success(r.message);onSaved?.();onClose();}catch(e){toast.error(e.message,{duration:12000});}finally{setBusy(false);}}
 const locked=i=>d?.days[i]?.locked;
 return <Dialog open={open} onOpenChange={x=>!x&&onClose()}><DialogContent className="tejas-dialog admin-dialog" data-testid="series-dates-dialog">
  <DialogTitle>Series dates</DialogTitle>
  <DialogDescription>One place for every page: hub, streak, My days, insights, Home and the leaderboard read these dates. Days that have opened are locked.{d?.placeholder?' These are placeholder dates (TBC) until you save.':''}</DialogDescription>
  {!d?<p className="master-hint">Loading…</p>:<form className="admin-form" onSubmit={e=>{e.preventDefault();save();}}>
   <div className="master-field-row">
    <Field label={`Opens ${d.open_time} · closes ${d.close_time} IST · last start (IST)`} id="sd-last"><Input id="sd-last" type="time" value={last} onChange={e=>setLast(e.target.value)} data-testid="series-dates-last-start"/></Field>
   </div>
   <p className="master-hint" data-testid="series-dates-last-hint">Every starter keeps the full {d.minutes} minutes, so the last start is close − {d.minutes} min ({d.latest_start}) at the latest.</p>
   <ol className="master-days" data-testid="series-dates-list">{days.map((x,i)=><li key={i} className="master-day" data-testid={'series-dates-day-'+(i+1)}>
    <span className="master-day-num">Day {i+1}</span>
    <Input type="date" value={x} disabled={locked(i)} aria-label={'Day '+(i+1)+' date'} onChange={e=>setDays(days.map((y,j)=>j===i?e.target.value:y))} data-testid={'series-dates-input-'+(i+1)}/>
    <span className="master-day-date">{dayIST(x)}</span>
    {locked(i)&&<small className="admin-reason" data-testid={'series-dates-locked-'+(i+1)}>{d.days[i].reason}</small>}
   </li>)}</ol>
   <div className="button-row">
    <Button type="button" variant="outline" disabled={busy||days.length>=120} onClick={()=>setDays([...days,nextDay(days[days.length-1])])} data-testid="series-dates-add"><Plus size={15}/>Add a day</Button>
    <Button type="button" variant="outline" disabled={busy||days.length<=1||locked(days.length-1)} onClick={()=>setDays(days.slice(0,-1))} data-testid="series-dates-remove"><Minus size={15}/>Remove the last day</Button>
   </div>
   <h3 className="master-hint"><History size={15}/> Edits</h3><Audit rows={d.audit}/>
   <div className="button-row"><Button type="button" variant="outline" onClick={onClose} data-testid="series-dates-cancel">Cancel</Button><Button type="submit" disabled={busy} data-testid="series-dates-save">Save dates</Button></div>
  </form>}
 </DialogContent></Dialog>;
}
