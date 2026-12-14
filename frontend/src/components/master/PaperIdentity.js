import React,{useEffect,useState} from 'react';
import {CalendarDays,Loader2} from 'lucide-react';
import {Dialog,DialogContent,DialogTitle,DialogDescription} from '../ui/dialog';
import {Button} from '../ui/button';
import {Input} from '../ui/input';
import {post} from '../../lib/api';
import {invalidateCatalog} from '../../lib/catalog';
import {Field} from './MasterShared';
import {toast} from 'sonner';
import {EXAM_SHIFTS} from '../../lib/exams';

// An attempt's real paper (2027 Jan): its date, shift and kind give its name, e.g. "22 Jan 2027 · Shift 1 · Memory-based".
export const ORIGIN={memory:'Memory-based',nta:'NTA'};
const MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
export const paperName=p=>{if(!p?.date)return '';const [y,m,d]=p.date.split('-').map(Number);return `${d} ${MONTHS[m-1]} ${y} · ${EXAM_SHIFTS?`Shift ${p.shift} · `:''}${ORIGIN[p.origin]}`;};
export const paperOk=(p,year)=>/^\d{4}-\d{2}-\d{2}$/.test(p?.date||'')&&p.date.startsWith(String(year))&&[1,2].includes(p.shift)&&!!ORIGIN[p.origin];

function Choice({label,value,options,onPick,disabled,testId}){
 return <div className="master-field"><span className="paper-choice-label">{label}</span><div className="paper-choice" role="group" aria-label={label}>
  {options.map(([v,l])=><Button key={v} type="button" size="sm" variant={value===v?'default':'outline'} aria-pressed={value===v} disabled={disabled} onClick={()=>onPick(v)} data-testid={testId+'-'+v}>{l}</Button>)}
 </div></div>;
}

export function PaperFields({v,set,year,disabled,prefix='paper'}){
 useEffect(()=>{if(!EXAM_SHIFTS&&v.shift!==1)set({...v,shift:1});},[v,set]);   // one paper a year: stored as shift 1, never shown
 return <div className="paper-fields" data-testid={prefix+'-fields'}>
  <div className="master-field-row">
   <Field label="Paper ki tareekh" id={prefix+'-date'}><Input id={prefix+'-date'} type="date" min={`${year}-01-01`} max={`${year}-12-31`} value={v.date||''} disabled={disabled} onChange={e=>set({...v,date:e.target.value})} data-testid={prefix+'-date'}/></Field>
   {EXAM_SHIFTS&&<Choice label="Shift" value={v.shift} options={[[1,'Shift 1'],[2,'Shift 2']]} onPick={s=>set({...v,shift:s})} disabled={disabled} testId={prefix+'-shift'}/>}
   <Choice label="Kism" value={v.origin} options={[['memory','Memory-based'],['nta','NTA']]} onPick={o=>set({...v,origin:o})} disabled={disabled} testId={prefix+'-origin'}/>
  </div>
  <p className="master-hint" data-testid={prefix+'-name'}>{paperOk(v,year)?<>Naam: <strong>{paperName(v)}</strong></>:`${year} ki tareekh${EXAM_SHIFTS?', shift':''} aur kism chuniye. Naam apne aap banta hai.`}</p>
 </div>;
}

export function PaperEdit({m,onDone}){
 const year=Number(m.paper.date.slice(0,4));
 const [open,setOpen]=useState(false),[v,setV]=useState(m.paper),[busy,setBusy]=useState(false);
 useEffect(()=>{if(open)setV(m.paper);},[open,m.paper]);
 const same=v.date===m.paper.date&&v.shift===m.paper.shift&&v.origin===m.paper.origin;
 async function save(){setBusy(true);try{const r=await post('/admin/attempt-papers/identity',{kind:m.kind,id:m.id,date:v.date,shift:v.shift,origin:v.origin});invalidateCatalog();toast.success(r.message);setOpen(false);onDone();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <>
  <Button size="sm" variant="ghost" onClick={()=>setOpen(true)} aria-label={'Pehchaan badlo: '+m.title} data-testid={'mock-paper-edit-'+m.id}><CalendarDays size={15}/>Pehchaan</Button>
  <Dialog open={open} onOpenChange={x=>!x&&!busy&&setOpen(false)}><DialogContent className="tejas-dialog admin-dialog master-dialog" data-testid="paper-edit-dialog">
   <DialogTitle>Paper ki pehchaan</DialogTitle><DialogDescription>Tareekh{EXAM_SHIFTS?', shift':''} aur kism badalne se naam bhi badalta hai. Students ke attempt aur result waise hi rehte hain.</DialogDescription>
   <form className="admin-form" onSubmit={e=>{e.preventDefault();if(!busy&&!same&&paperOk(v,year))save();}}>
    <PaperFields v={v} set={setV} year={year} disabled={busy} prefix="paper-edit"/>
    <div className="button-row"><Button type="button" variant="outline" onClick={()=>setOpen(false)} disabled={busy} data-testid="paper-edit-cancel">Cancel</Button><Button type="submit" disabled={busy||same||!paperOk(v,year)} data-testid="paper-edit-save">{busy&&<Loader2 size={16} className="spin"/>}Save</Button></div>
   </form>
  </DialogContent></Dialog>
 </>;
}
