import React,{useCallback,useEffect,useState} from 'react';
import {Copy,HeartHandshake,KeyRound,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';

const DAY=s=>new Date(s*1000).toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'});

function ParentsDialog({iid,member,onClose}){
 const base=`/institutes/${iid}/parents`;
 const [d,setD]=useState(null),[code,setCode]=useState(null),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`${base}/students/${member.user_id}`).then(setD).catch(e=>toast.error(e.message)),[base,member.user_id]);
 useEffect(()=>{load();},[load]);
 async function make(){setBusy(true);try{const r=await post(`${base}/students/${member.user_id}/code`);setCode(r);toast.success(r.message);load();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 const copy=()=>navigator.clipboard?.writeText(code.code).then(()=>toast.success('Code copied.'),()=>{});
 async function remove(id){try{const r=await post(`${base}/links/${id}/remove`);toast.success(r.message);load();}catch(e){toast.error(e.message);}}
 return <Dialog open onOpenChange={v=>{if(!v)onClose();}}><DialogContent data-testid="parents-dialog">
  <DialogHeader><DialogTitle>Parents of {member.name}</DialogTitle><DialogDescription>A parent signs in with his own JeeLive phone account and enters a code. He sees only this child, read only. Up to 2 parents.</DialogDescription></DialogHeader>
  {!d?<Loading/>:<>
   {d.parents.length?<ul className="inst-items" data-testid="parents-list">{d.parents.map(p=><li key={p.id} className="inst-person" data-testid={'parent-'+p.id}>
    <span className="inst-person-main"><strong>{p.name}</strong><small>Linked {DAY(p.since)}</small></span>
    <Button size="sm" variant="ghost" onClick={()=>remove(p.id)} data-testid={'parent-remove-'+p.id}><Trash2 size={15}/>Remove</Button></li>)}</ul>
    :<p className="inst-muted" data-testid="parents-none">No parent linked yet.</p>}
   {code?<div className="pr-code" data-testid="parents-code-box"><span className="inst-muted inst-small">Give this code to the parent. It works once, until {DAY(code.expires_at)}.</span>
     <strong data-testid="parents-code">{code.code}</strong><Button size="sm" variant="outline" onClick={copy} data-testid="parents-code-copy"><Copy size={14}/>Copy</Button></div>
    :d.code_expires_at&&<p className="inst-muted inst-small" data-testid="parents-code-live">A code made earlier works until {DAY(d.code_expires_at)}. A new code replaces it.</p>}
   {d.can_add?<Button className="btn btn-primary" disabled={busy} onClick={make} data-testid="parents-make-code"><KeyRound size={15}/>{code||d.code_expires_at?'Make a new code':'Make a parent code'}</Button>
    :<p className="inst-muted inst-small" data-testid="parents-full">2 parents are linked. Remove one to add another.</p>}
  </>}
 </DialogContent></Dialog>;
}

export function ParentsButton({iid,member,on}){
 const [open,setOpen]=useState(false);
 if(!on)return null;
 return <><Button size="sm" variant="ghost" onClick={()=>setOpen(true)} data-testid={'member-parents-'+member.user_id}><HeartHandshake size={15}/>Parents</Button>
  {open&&<ParentsDialog iid={iid} member={member} onClose={()=>setOpen(false)}/>}</>;
}
