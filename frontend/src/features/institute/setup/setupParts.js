import React,{useCallback,useEffect,useState} from 'react';
import {Archive,Check,Pencil,RotateCcw,X} from 'lucide-react';
import {toast} from 'sonner';
import {api} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';

// Everything the Setup tab shows comes in one read; each change reads it again (an institute's setup is small).
export function useSetup(iid){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const reload=useCallback(()=>api('/institutes/'+iid+'/setup').then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{reload();},[reload]);
 return {data,error,reload};
}

// Runs one change: a toast either way, then the fresh setup. Returns true when it worked.
export async function act(run,reload){
 try{const r=await run();if(r?.message)toast.success(r.message);await reload();return true;}catch(e){toast.error(e.message);return false;}
}

export const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');

export function AddRow({placeholder,onAdd,testId,extra=null,maxLength=60}){
 const [v,setV]=useState(''),[busy,setBusy]=useState(false);
 async function submit(e){e.preventDefault();if(!v.trim()||busy)return;setBusy(true);const ok=await onAdd(v.trim());setBusy(false);if(ok)setV('');}
 return <form className="inst-add-row" onSubmit={submit} data-testid={testId}>
  <Input value={v} maxLength={maxLength} placeholder={placeholder} onChange={e=>setV(e.target.value)} aria-label={placeholder} data-testid={testId+'-input'}/>
  {extra}
  <Button type="submit" className="btn btn-primary" disabled={!v.trim()||busy} data-testid={testId+'-submit'}>Add</Button>
 </form>;
}

// One named item: rename in place, archive or restore. children: anything extra on the row (a join code, a capacity).
export function ItemRow({item,manage,onRename,onArchive,testId,children}){
 const [edit,setEdit]=useState(false),[v,setV]=useState(item.name);
 const archived=item.status==='archived';
 async function save(){if(v.trim()&&v.trim()!==item.name){if(await onRename(v.trim()))setEdit(false);}else setEdit(false);}
 return <li className={'inst-item'+(archived?' is-archived':'')} data-testid={testId}>
  {edit?<span className="inst-item-edit"><Input value={v} maxLength={60} autoFocus onChange={e=>setV(e.target.value)} onKeyDown={e=>{if(e.key==='Enter')save();if(e.key==='Escape')setEdit(false);}} aria-label="New name" data-testid={testId+'-name-input'}/>
   <Button size="icon" variant="ghost" onClick={save} aria-label="Save name" data-testid={testId+'-name-save'}><Check size={16}/></Button>
   <Button size="icon" variant="ghost" onClick={()=>{setEdit(false);setV(item.name);}} aria-label="Cancel" data-testid={testId+'-name-cancel'}><X size={16}/></Button></span>
   :<strong className="inst-item-name" data-testid={testId+'-name'}>{item.name}</strong>}
  <span className="inst-item-extra">{children}</span>
  {manage&&!edit&&<span className="inst-item-actions">
   {!archived&&<Button size="icon" variant="ghost" onClick={()=>{setV(item.name);setEdit(true);}} aria-label={'Rename '+item.name} data-testid={testId+'-rename'}><Pencil size={15}/></Button>}
   <Button size="sm" variant="ghost" onClick={()=>onArchive(!archived)} data-testid={testId+(archived?'-restore':'-archive')}>{archived?<><RotateCcw size={15}/>Restore</>:<><Archive size={15}/>Archive</>}</Button>
  </span>}
 </li>;
}

export function Archived({count,open,onToggle,testId}){
 if(!count)return null;
 return <button type="button" className="inst-archived-toggle" onClick={onToggle} aria-expanded={open} data-testid={testId}>{open?'Hide':'Show'} archived ({count})</button>;
}
