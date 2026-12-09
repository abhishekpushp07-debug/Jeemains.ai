import React,{useEffect,useState} from 'react';
import {FolderInput} from 'lucide-react';
import {api,patch,post,put} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Checkbox} from '../../../components/ui/checkbox';
import {Switch} from '../../../components/ui/switch';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {BatchPicks,run} from '../people/peopleParts';
import {Trail,TypeIcon,sizeText,useDrive} from './driveParts';

function Shell({title,text,testId,busy,onClose,children,foot}){
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="dv-dialog" data-testid={testId}>
  <DialogHeader><DialogTitle>{title}</DialogTitle>{text&&<DialogDescription>{text}</DialogDescription>}</DialogHeader>
  {children}
  <DialogFooter className="dv-foot">{foot}</DialogFooter>
 </DialogContent></Dialog>;
}

export function NameDialog({iid,item,folder,onClose,onSaved}){
 const [v,setV]=useState(item?item.name.replace(/\.[^.]+$/,item.kind==='file'?'':'$&'):''),[busy,setBusy]=useState(false);
 async function go(e){e.preventDefault();setBusy(true);
  const ok=await run(()=>item?patch(`/institutes/${iid}/drive/items/${item.id}`,{name:v.trim()}):post(`/institutes/${iid}/drive/folders`,{name:v.trim(),parent_id:folder||null}),onSaved);
  setBusy(false);if(ok)onClose();}
 return <Shell title={item?'Rename':'New folder'} text={item?.kind==='file'?`The .${item.ext} stays at the end.`:''} testId="dv-name-dialog" busy={busy} onClose={onClose}
  foot={<><Button variant="outline" onClick={onClose} disabled={busy} data-testid="dv-name-cancel">Cancel</Button>
   <Button className="btn btn-primary" type="submit" form="dv-name-form" disabled={!v.trim()||busy} data-testid="dv-name-save">{item?'Save':'Make folder'}</Button></>}>
  <form id="dv-name-form" onSubmit={go}><Input autoFocus value={v} maxLength={item?.kind==='file'?110:80} onChange={e=>setV(e.target.value)} placeholder="e.g. Physics notes" aria-label="Name" data-testid="dv-name-input"/></form>
 </Shell>;
}

export function Browser({iid,at,setAt,skip,pickFiles,picked,flip}){
 const {data}=useDrive(iid,at);
 if(!data)return <Loading/>;
 const rows=data.items.filter(i=>i.id!==skip&&(pickFiles?(i.kind==='folder'||i.state==='ready'):i.kind==='folder'));
 return <div className="dv-browser" data-testid="dv-browser">
  <Trail trail={data.trail} onGo={setAt} testId="dv-browser-trail"/>
  {!rows.length&&<p className="inst-muted inst-small" data-testid="dv-browser-empty">{pickFiles?'Nothing here.':'No folders here.'}</p>}
  <ul className="dv-browser-list">{rows.map(i=>i.kind==='folder'
   ?<li key={i.id}><button type="button" className="dv-browser-row" onClick={()=>setAt(i.id)} data-testid={'dv-browser-folder-'+i.id}><TypeIcon type="Folder" size={17}/><span>{i.name}</span></button></li>
   :<li key={i.id}><label className="dv-browser-row" data-testid={'dv-browser-file-'+i.id}><Checkbox checked={picked.some(p=>p.id===i.id)} onCheckedChange={()=>flip(i)} aria-label={i.name}/>
     <TypeIcon type={i.type} size={17}/><span>{i.name}</span><small>{sizeText(i.size)}</small></label></li>)}</ul>
 </div>;
}

export function MoveDialog({iid,item,onClose,onSaved}){
 const [at,setAt]=useState(null),[busy,setBusy]=useState(false);
 const same=at===(item.folder_id||null);
 async function go(){setBusy(true);const ok=await run(()=>patch(`/institutes/${iid}/drive/items/${item.id}`,at?{folder_id:at}:{to_root:true}),onSaved);setBusy(false);if(ok)onClose();}
 return <Shell title={`Move "${item.name}"`} text="Open the folder to move it into." testId="dv-move-dialog" busy={busy} onClose={onClose}
  foot={<><Button variant="outline" onClick={onClose} disabled={busy} data-testid="dv-move-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={same||busy} data-testid="dv-move-save"><FolderInput size={15}/>Move here</Button></>}>
  <Browser iid={iid} at={at} setAt={setAt} skip={item.id}/>
 </Shell>;
}

export function useBatchesFor(iid,role){
 const {user}=useAuth();const [list,setList]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/setup`).then(s=>{const cn=Object.fromEntries(s.courses.map(c=>[c.id,c.name]));
  const mine=new Set(s.assignments.filter(a=>a.teacher_ids.includes(user?.id)).map(a=>a.batch_id));
  setList(s.batches.filter(b=>b.status==='active'&&(role!=='teacher'||mine.has(b.id))).map(b=>({id:b.id,name:b.name,course:cn[b.course_id]||''})));}).catch(()=>setList([]));},[iid,role,user?.id]);
 return list;
}

export function ShareDialog({iid,item,role,onClose,onSaved}){
 const batches=useBatchesFor(iid,role);
 const [ids,setIds]=useState(item.batch_ids),[view,setView]=useState(!!item.view_only),[busy,setBusy]=useState(false);
 const hidden=item.batch_ids.filter(b=>batches&&!batches.some(x=>x.id===b));
 async function go(){setBusy(true);const body={batch_ids:[...new Set([...ids,...hidden])]};if(item.kind==='file')body.view_only=view;
  const ok=await run(()=>patch(`/institutes/${iid}/drive/items/${item.id}`,body),onSaved);setBusy(false);if(ok)onClose();}
 return <Shell title={`Share "${item.name}"`} text={item.kind==='folder'?'Students of these batches see this folder and everything in it.':'Students of these batches see this file.'}
  testId="dv-share-dialog" busy={busy} onClose={onClose}
  foot={<><Button variant="outline" onClick={onClose} disabled={busy} data-testid="dv-share-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={busy||!batches} data-testid="dv-share-save">Save</Button></>}>
  {!batches?<Loading/>:<BatchPicks batches={batches} value={ids} onChange={setIds} testId="dv-share-batch"/>}
  {role==='teacher'&&<p className="inst-muted inst-small">You can share with the batches you teach.</p>}
  {item.kind==='file'&&<label className="inst-switch-row" data-testid="dv-share-view-only"><Switch checked={view} onCheckedChange={setView} aria-label="View only"/>
   <span><strong>View only</strong><small>Students can open it but get no download button. A determined student can still take a screenshot.</small></span></label>}
 </Shell>;
}

export function FilePicker({iid,classId,files,onClose,onSaved}){
 const [at,setAt]=useState(null),[picked,setPicked]=useState(files),[busy,setBusy]=useState(false);
 const flip=f=>setPicked(p=>p.some(x=>x.id===f.id)?p.filter(x=>x.id!==f.id):[...p,{id:f.id,name:f.name}].slice(0,10));
 async function go(){setBusy(true);let out=null;
  const ok=await run(async()=>{out=await put(`/institutes/${iid}/drive/classes/${classId}/files`,{file_ids:picked.map(p=>p.id)});return out;});
  setBusy(false);if(ok){onSaved(out.files);onClose();}}
 return <Shell title="Files for this class" text="Pick up to 10 files from your Drive. They are shared with this batch." testId="dv-pick-dialog" busy={busy} onClose={onClose}
  foot={<><span className="inst-muted inst-small dv-picked" data-testid="dv-pick-count">{picked.length} picked</span>
   <Button variant="outline" onClick={onClose} disabled={busy} data-testid="dv-pick-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={busy} data-testid="dv-pick-save">Save</Button></>}>
  <Browser iid={iid} at={at} setAt={setAt} pickFiles picked={picked} flip={flip}/>
 </Shell>;
}
