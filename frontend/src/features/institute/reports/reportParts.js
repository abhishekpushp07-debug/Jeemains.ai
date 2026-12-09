import React,{useEffect,useState} from 'react';
import {Download,FileText} from 'lucide-react';
import {toast} from 'sonner';
import {downloadFile} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {addDays,istToday} from '../timetable/ttParts';

const yearStart=d=>{const [y,m]=d.split('-').map(Number);return `${m>=4?y:y-1}-04-01`;};
export const PRESETS={d30:['Last 30 days',d=>[addDays(d,-29),d]],month:['This month',d=>[d.slice(0,8)+'01',d]],m3:['Last 3 months',d=>[addDays(d,-90),d]],
 year:['This year (from April)',d=>[yearStart(d),d]]};
export const pct=v=>v==null?'–':`${v}%`;
export const query=r=>`start=${r[0]}&end=${r[1]}`;

// The period of a report: a preset, or two dates of your own (India time; never after today).
export function Period({value,onChange,initial='d30',testId,presets=PRESETS,future=false}){
 const [k,setK]=useState(initial),[own,setOwn]=useState(value);
 useEffect(()=>{if(k!=='own')onChange(presets[k][1](istToday()));},[k]);// eslint-disable-line react-hooks/exhaustive-deps
 const max=future?undefined:istToday();
 return <div className="rp-period" data-testid={testId}>
  <div className="inst-subnav" role="group" aria-label="Period">{[...Object.entries(presets).map(([x,[l]])=>[x,l]),['own','Dates']].map(([x,l])=>
   <button type="button" key={x} className={k===x?'is-on':''} aria-pressed={k===x} onClick={()=>{setK(x);if(x==='own')setOwn(value);}} data-testid={`${testId}-${x}`}>{l}</button>)}</div>
  {k==='own'&&<div className="rp-dates"><Input type="date" max={max} value={own[0]} onChange={ev=>setOwn([ev.target.value,own[1]])} aria-label="From" data-testid={testId+'-from'}/>
   <Input type="date" max={max} value={own[1]} onChange={ev=>setOwn([own[0],ev.target.value])} aria-label="To" data-testid={testId+'-to'}/>
   <Button size="sm" variant="outline" disabled={!own[0]||!own[1]} onClick={()=>onChange(own)} data-testid={testId+'-apply'}>Show</Button></div>}
 </div>;
}

export function CardButton({iid,sid,name,range,batch,label='Report card',testId,variant='ghost'}){
 const [busy,setBusy]=useState(false);
 async function go(){setBusy(true);try{await downloadFile(`/institutes/${iid}/reports/students/${sid}/card?${query(range)}${batch?'&batch='+batch:''}`,`${name} report card.pdf`);}catch(err){toast.error(err.message);}setBusy(false);}
 return <Button size="sm" variant={variant} disabled={busy||!range} onClick={go} data-testid={testId}>{busy?<Download size={15} className="animate-pulse"/>:<FileText size={15}/>}{busy?'Making…':label}</Button>;
}
