import React,{useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {ImagePlus,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {del,patch,post} from '../../lib/api';
import {forgetInstituteState,logoSrc,initials,useInstituteState} from '../../lib/institute';
import {Button} from '../../components/ui/button';
import {Input} from '../../components/ui/input';
import {Label} from '../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../components/ui/dialog';
import {useInstitute} from './instituteContext';
import {ExamChips,sendLogo} from './InstituteStart';

function Profile({inst,reload}){
 const s=useInstituteState();
 const [name,setName]=useState(inst.name),[city,setCity]=useState(inst.city),[exams,setExams]=useState(inst.exams),[busy,setBusy]=useState(false);
 const changed=name.trim()!==inst.name||city.trim()!==inst.city||exams.join()!==inst.exams.join();
 async function save(e){e.preventDefault();setBusy(true);try{const r=await patch('/institutes/'+inst.id,{name:name.trim(),city:city.trim(),exams});toast.success(r.message);await reload();}catch(err){toast.error(err.message);}finally{setBusy(false);}}
 return <form className="inst-card inst-form" onSubmit={save} data-testid="institute-settings-profile">
  <h2>Profile</h2>
  <div className="inst-field"><Label htmlFor="set-name">Institute name</Label><Input id="set-name" value={name} maxLength={80} onChange={e=>setName(e.target.value)} data-testid="institute-settings-name"/></div>
  <div className="inst-field"><Label htmlFor="set-city">City</Label><Input id="set-city" value={city} maxLength={60} onChange={e=>setCity(e.target.value)} data-testid="institute-settings-city"/></div>
  <div className="inst-field"><Label>Exams you teach</Label><ExamChips all={s?.exams||inst.exams} value={exams} onChange={setExams} testId="institute-settings-exam"/></div>
  <Button type="submit" className="btn btn-primary" disabled={!changed||busy||!exams.length} data-testid="institute-settings-save">{busy?'Saving…':'Save changes'}</Button>
 </form>;
}

function Logo({inst,reload}){
 const [busy,setBusy]=useState(false);
 async function pick(e){const f=e.target.files?.[0];e.target.value='';if(!f)return;setBusy(true);try{const r=await sendLogo(inst.id,f);toast.success(r.message);await reload();}catch(err){toast.error(err.message);}finally{setBusy(false);}}
 async function remove(){setBusy(true);try{const r=await del('/institutes/'+inst.id+'/logo');toast.success(r.message);await reload();}catch(err){toast.error(err.message);}finally{setBusy(false);}}
 return <div className="inst-card" data-testid="institute-settings-logo">
  <h2>Logo</h2>
  <div className="inst-logo-row">{inst.logo?<img src={logoSrc(inst.logo)} alt="Institute logo" width="72" height="72" data-testid="institute-settings-logo-image"/>:<span className="inst-initials is-big" aria-hidden="true">{initials(inst.name)}</span>}
   <label className="inst-file" htmlFor="set-logo"><ImagePlus size={18} aria-hidden="true"/>{busy?'Saving…':inst.logo?'Change logo':'Add a logo'}</label>
   <input id="set-logo" type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" disabled={busy} onChange={pick} data-testid="institute-settings-logo-input"/>
   {inst.logo&&<Button variant="ghost" size="sm" disabled={busy} onClick={remove} data-testid="institute-settings-logo-remove">Remove</Button>}</div>
 </div>;
}

function DeleteZone({inst}){
 const [open,setOpen]=useState(false),[typed,setTyped]=useState(''),[busy,setBusy]=useState(false);const nav=useNavigate();
 async function run(){setBusy(true);try{const r=await post('/institutes/'+inst.id+'/delete',{confirm_name:typed});toast.success(r.message);forgetInstituteState();nav('/institute',{replace:true});}catch(err){toast.error(err.message);setBusy(false);}}
 return <div className="inst-card inst-danger" data-testid="institute-settings-delete">
  <h2>Delete institute</h2>
  <p className="inst-muted">Everyone loses access at once. You can restore it from Run Your Institute for 30 days.</p>
  <Button variant="outline" className="inst-danger-button" onClick={()=>setOpen(true)} data-testid="institute-delete-open"><Trash2 size={16}/>Delete institute</Button>
  <Dialog open={open} onOpenChange={v=>{if(!busy)setOpen(v);}}>
   <DialogContent data-testid="institute-delete-dialog">
    <DialogHeader><DialogTitle>Delete {inst.name}?</DialogTitle><DialogDescription>Type the institute name to confirm. You can restore it for 30 days.</DialogDescription></DialogHeader>
    <Input value={typed} onChange={e=>setTyped(e.target.value)} placeholder={inst.name} aria-label="Institute name" data-testid="institute-delete-confirm-input"/>
    <DialogFooter><Button variant="outline" onClick={()=>setOpen(false)} disabled={busy} data-testid="institute-delete-cancel">Keep it</Button>
     <Button className="inst-danger-solid" onClick={run} disabled={busy||typed.trim().toLowerCase()!==inst.name.toLowerCase()} data-testid="institute-delete-confirm">{busy?'Deleting…':'Delete'}</Button></DialogFooter>
   </DialogContent>
  </Dialog>
 </div>;
}

export default function InstituteSettings(){
 const {inst,reload}=useInstitute();
 return <div className="inst-settings" data-testid="institute-settings"><Profile key={inst.name+inst.city+inst.exams.join()} inst={inst} reload={reload}/><Logo inst={inst} reload={reload}/><DeleteZone inst={inst}/></div>;
}
