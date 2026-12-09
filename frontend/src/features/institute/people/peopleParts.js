import React,{useCallback,useEffect,useState} from 'react';
import {Layers,Pencil,UserMinus} from 'lucide-react';
import {toast} from 'sonner';
import {api,patch,post,put} from '../../../lib/api';
import {ROLE_LABEL} from '../../../lib/institute';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Checkbox} from '../../../components/ui/checkbox';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {DropdownMenu,DropdownMenuContent,DropdownMenuItem,DropdownMenuTrigger} from '../../../components/ui/dropdown-menu';
import {useInstitute} from '../instituteContext';
import {ParentsButton} from './parentDialog';
import {FeesButton} from './feesButton';

export function usePeople(iid,query){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const key=JSON.stringify(query);
 const reload=useCallback(()=>{const c=new AbortController();api(`/institutes/${iid}/people?`+new URLSearchParams(JSON.parse(key)),{signal:c.signal}).then(v=>{setData(v);setError('');}).catch(e=>{if(!c.signal.aborted)setError(e.message);});return c;},[iid,key]);
 useEffect(()=>{const t=setTimeout(()=>reload(),200);return()=>clearTimeout(t);},[reload]);
 return {data,error,reload};
}

export async function run(call,after){
 try{const r=await call();if(r?.message)toast.success(r.message);after?.();return true;}catch(e){toast.error(e.message);return false;}
}

export function BatchPicks({batches,value,onChange,testId}){
 const flip=id=>onChange(value.includes(id)?value.filter(x=>x!==id):[...value,id].slice(0,10));
 if(!batches.length)return <p className="inst-muted">Add a batch in Setup first.</p>;
 return <div className="inst-picks" role="group" aria-label="Batches">{batches.map(b=><label key={b.id} className="inst-pick" data-testid={testId+'-'+b.id}>
  <Checkbox checked={value.includes(b.id)} onCheckedChange={()=>flip(b.id)} aria-label={b.name}/><span>{b.name}<small>{b.course}</small></span></label>)}</div>;
}

function BatchesDialog({iid,member,batches,onClose,onSaved}){
 const [ids,setIds]=useState(member.batches.map(b=>b.id)),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);const ok=await run(()=>put(`/institutes/${iid}/people/members/${member.user_id}/batches`,{batch_ids:ids}),onSaved);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="member-batches-dialog">
  <DialogHeader><DialogTitle>Batches for {member.name}</DialogTitle><DialogDescription>Past attendance and results stay with the batch where they happened.</DialogDescription></DialogHeader>
  <BatchPicks batches={batches} value={ids} onChange={setIds} testId="member-batch-pick"/>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="member-batches-cancel">Cancel</Button><Button className="btn btn-primary" onClick={save} disabled={busy} data-testid="member-batches-save">Save batches</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function RemoveDialog({iid,member,onClose,onSaved}){
 const [busy,setBusy]=useState(false);
 async function go(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/people/members/${member.user_id}/remove`),onSaved);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="member-remove-dialog">
  <DialogHeader><DialogTitle>Remove {member.name}?</DialogTitle><DialogDescription>They lose access to your institute at once. Their attendance and results stay in your records.</DialogDescription></DialogHeader>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="member-remove-cancel">Keep</Button><Button className="inst-danger-solid" onClick={go} disabled={busy} data-testid="member-remove-confirm">Remove</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function LabelDialog({iid,member,onClose,onSaved}){
 const [v,setV]=useState(member.label||''),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);const ok=await run(()=>patch(`/institutes/${iid}/people/members/${member.user_id}`,{label:v.trim()}),onSaved);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={x=>{if(!x&&!busy)onClose();}}><DialogContent data-testid="member-label-dialog">
  <DialogHeader><DialogTitle>Name in your institute</DialogTitle><DialogDescription>Only your institute sees this name. Leave it empty to show their own JeeLive name.</DialogDescription></DialogHeader>
  <Input value={v} maxLength={60} onChange={e=>setV(e.target.value)} placeholder="e.g. Sharma Sir" aria-label="Name" data-testid="member-label-input"/>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="member-label-cancel">Cancel</Button><Button className="btn btn-primary" onClick={save} disabled={busy} data-testid="member-label-save">Save</Button></DialogFooter>
 </DialogContent></Dialog>;
}

// Change a staff member's role: teacher, manager (only the owner makes managers) or, with "More staff roles" On, an office role.
function RoleMenu({member,me,onPick}){
 const rolesOn=!!useInstitute()?.inst?.parts?.roles;
 const opts=['teacher','manager','counsellor','front_desk','accounts'].filter(k=>k!==member.role&&(k==='teacher'||(k==='manager'?me.role==='owner':rolesOn)));
 if(!opts.length)return null;
 return <DropdownMenu><DropdownMenuTrigger asChild><Button size="sm" variant="ghost" data-testid={'member-role-'+member.user_id}>Change role</Button></DropdownMenuTrigger>
  <DropdownMenuContent align="end">{opts.map(k=><DropdownMenuItem key={k} onSelect={()=>onPick(k)} data-testid={`member-role-${k}-${member.user_id}`}>Make {ROLE_LABEL[k].toLowerCase()}</DropdownMenuItem>)}</DropdownMenuContent></DropdownMenu>;
}

// One person in the list. me: the viewer's own role and id; owner and managers are only changed by the owner.
export function MemberRow({iid,member,me,batches,onChanged,parentsOn,feesOn}){
 const [open,setOpen]=useState('');
 const manage=['owner','manager'].includes(me.role),desk=me.role!=='accounts',fees=['owner','manager','accounts'].includes(me.role);
 const touchable=manage&&member.role!=='owner'&&!(member.role==='manager'&&me.role!=='owner')&&member.user_id!==me.id;
 const removed=member.status!=='active';
 async function role(r){await run(()=>patch(`/institutes/${iid}/people/members/${member.user_id}`,{role:r}),onChanged);}
 return <li className={'inst-person'+(removed?' is-archived':'')} data-testid={'member-'+member.user_id}>
  <span className="inst-person-main"><strong data-testid={'member-name-'+member.user_id}>{member.name}</strong>
   <small>{ROLE_LABEL[member.role]}{member.phone_last4?` · ••${member.phone_last4}`:''}{removed?' · removed':''}</small></span>
  {member.role==='student'&&<span className="inst-person-batches">{member.batches.length?member.batches.map(b=><b key={b.id} className="inst-muted-chip">{b.name}</b>):<span className="inst-muted-chip">No batch</span>}</span>}
  {!removed&&<span className="inst-item-actions">
   {member.role==='student'&&desk&&<Button size="sm" variant="ghost" onClick={()=>setOpen('batches')} data-testid={'member-batches-'+member.user_id}><Layers size={15}/>Batches</Button>}
   {member.role==='student'&&desk&&<ParentsButton iid={iid} member={member} on={!!parentsOn}/>}
   {member.role==='student'&&fees&&<FeesButton iid={iid} member={member} on={!!feesOn}/>}
   {member.role!=='student'&&touchable&&<RoleMenu member={member} me={me} onPick={role}/>}
   {(touchable||(member.role==='student'&&desk)||member.user_id===me.id)&&<Button size="icon" variant="ghost" onClick={()=>setOpen('label')} aria-label={'Rename '+member.name} data-testid={'member-label-'+member.user_id}><Pencil size={15}/></Button>}
   {touchable&&<Button size="icon" variant="ghost" onClick={()=>setOpen('remove')} aria-label={'Remove '+member.name} data-testid={'member-remove-'+member.user_id}><UserMinus size={15}/></Button>}
  </span>}
  {open==='batches'&&<BatchesDialog iid={iid} member={member} batches={batches} onClose={()=>setOpen('')} onSaved={onChanged}/>}
  {open==='remove'&&<RemoveDialog iid={iid} member={member} onClose={()=>setOpen('')} onSaved={onChanged}/>}
  {open==='label'&&<LabelDialog iid={iid} member={member} onClose={()=>setOpen('')} onSaved={onChanged}/>}
 </li>;
}
