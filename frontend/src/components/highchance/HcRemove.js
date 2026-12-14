// Super Admin › High chance: a whole PDF (or an older upload) leaves High Chance and can come back. "Hatao" first shows what it would move,
// counted; "Hataaye hue" (closed at first) lists what left, each with "Wapas lao". Nothing is ever erased from here.
import React,{useState} from 'react';
import {ListPlus,Loader2,RotateCcw,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {AlertDialog,AlertDialogCancel,AlertDialogContent,AlertDialogDescription,AlertDialogFooter,AlertDialogHeader,AlertDialogTitle} from '../ui/alert-dialog';
import {HOME_EXAM} from '../../lib/exams';

const base=(kind,id)=>`/admin/high-chance/${HOME_EXAM}/pdfs/${kind}/${id}`;
const fail=e=>toast.error(e.message,{duration:10000});

function Counts({kind,f}){
 return <div className="hc-remove-counts" data-testid="hc-remove-confirm-counts">
  {kind==='book'&&<span data-testid="hc-remove-confirm-tests"><b>{f.tests}</b> test chhipenge</span>}
  <span data-testid="hc-remove-confirm-questions"><b>{f.questions}</b> sawaal list se jayenge</span></div>;
}

export function HcRemoveButton({d,kind,id,onPage}){
 const [f,setF]=useState(null),[busy,setBusy]=useState(false),t=kind+'-'+id;
 async function ask(){setBusy(true);try{setF(await api(base(kind,id)+'/remove'));}catch(e){fail(e);}finally{setBusy(false);}}
 async function go(){setBusy(true);
  try{const r=await post(base(kind,id)+'/remove',{expected_revision:d.revision});toast.success(r.message,{duration:8000});setF(null);onPage(r);}
  catch(e){fail(e);}finally{setBusy(false);}}
 return <>
  <button type="button" className="hc-danger" disabled={busy} onClick={ask} data-testid={'hc-remove-'+t}>{busy&&!f?<Loader2 size={14} className="spin"/>:<Trash2 size={14}/>}Hatao</button>
  <AlertDialog open={!!f} onOpenChange={o=>{if(!o&&!busy)setF(null);}}>
   <AlertDialogContent data-testid={'hc-remove-confirm-'+t}>
    <AlertDialogHeader><AlertDialogTitle data-testid="hc-remove-confirm-title">"{f?.title||'PDF'}" High Chance se hatani hai?</AlertDialogTitle>
     <AlertDialogDescription data-testid="hc-remove-confirm-message">{f?.message}</AlertDialogDescription></AlertDialogHeader>
    {f&&<Counts kind={kind} f={f}/>}
    <AlertDialogFooter><AlertDialogCancel disabled={busy} data-testid="hc-remove-confirm-cancel">Nahi</AlertDialogCancel>
     <button type="button" className="hc-danger is-solid" disabled={busy} onClick={go} data-testid="hc-remove-confirm-yes">{busy?<Loader2 size={15} className="spin"/>:<Trash2 size={15}/>}Haan, hatao{f?` (${f.questions} sawaal)`:''}</button></AlertDialogFooter>
   </AlertDialogContent></AlertDialog></>;
}

export function HcAddAll({d,b,onPage}){
 const [busy,setBusy]=useState(false);
 async function go(){setBusy(true);
  try{const r=await post(base('book',b.id)+'/add-all',{expected_revision:d.revision});toast.success(r.message,{duration:8000});onPage(r);}
  catch(e){fail(e);}finally{setBusy(false);}}
 return <button type="button" className="hc-icon" disabled={busy} onClick={go} data-testid={'hc-add-all-'+b.id}>{busy?<Loader2 size={14} className="spin"/>:<ListPlus size={14}/>}Saare tests list mein jodo</button>;
}

export function HcRemoved({d,list,onPage}){
 const [busy,setBusy]=useState('');
 async function back(x){setBusy(x.kind+x.id);
  try{const r=await post(base(x.kind,x.id)+'/restore',{expected_revision:d.revision});toast.success(r.message,{duration:8000});onPage(r);}
  catch(e){fail(e);}finally{setBusy('');}}
 if(!list?.length)return null;
 return <details className="hc-removed" data-testid="hc-removed">
  <summary data-testid="hc-removed-toggle">Hataaye hue ({list.length})</summary>
  <ul className="hc-admin-uploads">{list.map(x=><li key={x.kind+x.id} data-testid={`hc-removed-${x.kind}-${x.id}`}>
   <span><b>{x.title||'PDF'}</b> · {x.kind==='book'?`${x.tests} test`:'Purana upload'} · {x.questions} sawaal · {x.by} · {new Date(x.at*1000).toLocaleString('en-IN')}</span>
   <span className="hc-admin-actions"><button type="button" className="hc-icon" disabled={!!busy} onClick={()=>back(x)} data-testid={`hc-restore-${x.kind}-${x.id}`}>{busy===x.kind+x.id?<Loader2 size={14} className="spin"/>:<RotateCcw size={14}/>}Wapas lao</button></span></li>)}</ul>
 </details>;
}
