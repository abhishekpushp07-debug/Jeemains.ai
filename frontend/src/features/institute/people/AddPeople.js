import React,{useState} from 'react';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {BatchPicks,run} from './peopleParts';

const NOTE='They sign in to JeeLive with this number (their own account and PIN) and your institute appears for them.';

function PhoneName({phone,setPhone,name,setName,prefix}){
 return <>
  <div className="inst-field"><Label htmlFor={prefix+'-phone'}>Mobile number</Label><Input id={prefix+'-phone'} inputMode="tel" maxLength={20} value={phone} onChange={e=>setPhone(e.target.value)} placeholder="98xxxxxxxx" data-testid={prefix+'-phone'}/></div>
  <div className="inst-field"><Label htmlFor={prefix+'-name'}>Name (optional)</Label><Input id={prefix+'-name'} maxLength={60} value={name} onChange={e=>setName(e.target.value)} placeholder="How your institute calls them" data-testid={prefix+'-name'}/></div>
 </>;
}

const STAFF_ROLES=[['teacher','Teacher'],['manager','Manager'],['counsellor','Counsellor'],['front_desk','Front desk'],['accounts','Accounts']];
const ROLE_NOTE={counsellor:'Students and parents, follow-ups and attendance. No fees, papers or marks.',front_desk:'Adds students, answers join requests, gives parent codes. No fees, papers or marks.',
 accounts:'Fees only: plans, payments, receipts and dues.'};

export function AddStaffDialog({iid,owner,more,onClose,onSaved}){
 const [phone,setPhone]=useState(''),[name,setName]=useState(''),[role,setRole]=useState('teacher'),[busy,setBusy]=useState(false);
 const roles=STAFF_ROLES.filter(([k])=>k==='teacher'||(k==='manager'?owner:more));
 async function save(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/people/staff`,{phone:phone.trim(),role,...(name.trim()?{label:name.trim()}:{})}),onSaved);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="add-staff-dialog">
  <DialogHeader><DialogTitle>Add staff</DialogTitle><DialogDescription>{NOTE}</DialogDescription></DialogHeader>
  <PhoneName phone={phone} setPhone={setPhone} name={name} setName={setName} prefix="add-staff"/>
  <div className="inst-chips" role="radiogroup" aria-label="Role">{roles.map(([k,l])=><button key={k} type="button" role="radio" aria-checked={role===k} className={'inst-chip'+(role===k?' is-on':'')} onClick={()=>setRole(k)} data-testid={'add-staff-role-'+k}>{l}</button>)}</div>
  {ROLE_NOTE[role]&&<p className="inst-muted inst-small" data-testid="add-staff-role-note">{ROLE_NOTE[role]}</p>}
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="add-staff-cancel">Cancel</Button><Button className="btn btn-primary" onClick={save} disabled={busy||phone.trim().length<6} data-testid="add-staff-save">Add</Button></DialogFooter>
 </DialogContent></Dialog>;
}

export function AddStudentDialog({iid,batches,onClose,onSaved}){
 const [phone,setPhone]=useState(''),[name,setName]=useState(''),[ids,setIds]=useState(batches.length===1?[batches[0].id]:[]),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/people/students`,{phone:phone.trim(),batch_ids:ids,...(name.trim()?{label:name.trim()}:{})}),onSaved);setBusy(false);if(ok){setPhone('');setName('');}}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="add-student-dialog">
  <DialogHeader><DialogTitle>Add a student</DialogTitle><DialogDescription>{NOTE} Students can also join themselves with a batch's join code.</DialogDescription></DialogHeader>
  <PhoneName phone={phone} setPhone={setPhone} name={name} setName={setName} prefix="add-student"/>
  <BatchPicks batches={batches} value={ids} onChange={setIds} testId="add-student-batch"/>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="add-student-close">Done</Button><Button className="btn btn-primary" onClick={save} disabled={busy||phone.trim().length<6||!ids.length} data-testid="add-student-save">Add student</Button></DialogFooter>
 </DialogContent></Dialog>;
}
