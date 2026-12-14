import React,{useRef,useState} from 'react';
import {FileSpreadsheet,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api} from '../../lib/api';
import {Button} from '../ui/button';
import {Dialog,DialogContent,DialogTitle,DialogDescription} from '../ui/dialog';

const LV={easy:'Easy',medium:'Medium',hard:'Hard',extreme:'Extremely hard'};
export const levelLine=l=>Object.entries(LV).map(([k,n])=>`${l?.[k]||0} ${n}`).join(' · ');

function Dry({dry,busy,send,cancel}){
 return <div className="badle-dry" data-testid="shift-sheet-dry"><p data-testid="shift-sheet-dry-message">{dry.r.message}</p>
  <small data-testid="shift-sheet-dry-levels">{levelLine(dry.r.levels)}</small>
  <span><Button onClick={()=>send(dry.file,true)} disabled={busy} data-testid="shift-sheet-apply">Lagao</Button><Button variant="outline" onClick={cancel} disabled={busy} data-testid="shift-sheet-cancel">Chhodo</Button></span></div>;
}

// 2027 Jan Attempt: the paper's own level sheet (a row per question number), a dry run first, then "Lagao".
export function ShiftSheet({m,onDone}){
 const ref=useRef(null),[open,setOpen]=useState(false),[busy,setBusy]=useState(false),[dry,setDry]=useState(null);
 const s=m.level_sheet;
 async function send(f,apply){if(!f)return;toast.dismiss();setBusy(true);const form=new FormData();form.append('file',f);
  try{const r=await api(`/admin/shift-papers/${m.id}/level-sheet${apply?'':'?dry=true'}`,{method:'POST',body:form});
   if(apply){toast.success(r.message,{duration:10000});setDry(null);setOpen(false);onDone();}else setDry({file:f,r});}
  catch(e){toast.error(e.message,{duration:15000});setDry(null);}finally{setBusy(false);if(ref.current)ref.current.value='';}}
 return <>
  <Button size="sm" variant="ghost" onClick={()=>{setDry(null);setOpen(true);}} aria-label={'Level sheet: '+m.title} data-testid={'mock-level-sheet-'+m.id}><FileSpreadsheet size={15}/>Level sheet</Button>
  <Dialog open={open} onOpenChange={x=>!x&&!busy&&setOpen(false)}><DialogContent className="tejas-dialog admin-dialog master-dialog" data-testid="shift-sheet-dialog">
   <DialogTitle>Level sheet: {m.title}</DialogTitle>
   <DialogDescription>Wahi AITS card wali Excel; har row sawaal ke number ("Question") se. Level chhe score se, warna "Difficulty /100" se. Pehle dry run; saari rows sahi hon tabhi lagti hai. Jis sawaal ki row nahi, woh "Medium". Level aur Tags ka "2027 Jan Attempt" switch On hone par hi students ko dikhta hai.</DialogDescription>
   <p className="admin-note" data-testid="shift-sheet-state">{s?`Lagi hui: ${s.filename} (${s.rows} / ${s.questions} rows, ${s.by}) · ${levelLine(s.levels)}`:'Abhi koi sheet nahi lagi: is paper ka level students ke result se (aaj jaisa).'}</p>
   <label className="badle-file">Sheet chuniye (.xlsx)<input ref={ref} type="file" accept=".xlsx" disabled={busy} onChange={e=>send(e.target.files?.[0],false)} data-testid="shift-sheet-file"/>{busy&&<Loader2 size={16} className="spin" aria-hidden="true"/>}</label>
   {dry&&<Dry dry={dry} busy={busy} send={send} cancel={()=>setDry(null)}/>}
  </DialogContent></Dialog>
 </>;
}
