import React,{useState} from 'react';
import {Paperclip} from 'lucide-react';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {FilePicker} from './driveDialogs';
import {openFile} from './driveParts';

export function ClassFileLinks({files,testId}){
 const {inst}=useInstitute();
 if(!files?.length)return null;
 return <ul className="dv-class-files" data-testid={testId}>{files.map(f=><li key={f.id}>
  <button type="button" onClick={()=>openFile(inst.id,f)} data-testid={`${testId}-${f.id}`}><Paperclip size={13}/>{f.name}</button></li>)}</ul>;
}

/** In the attendance sheet: the class's files, and attaching more from the Drive. */
export function ClassFiles({iid,classId,files}){
 const [list,setList]=useState(files||[]),[open,setOpen]=useState(false);
 return <div className="dv-class-box" data-testid="att-files">
  <div className="dv-class-head"><strong><Paperclip size={15}/>Class files</strong>
   <Button size="sm" variant="outline" onClick={()=>setOpen(true)} data-testid="att-files-attach">{list.length?'Change files':'Attach from Drive'}</Button></div>
  {list.length?<ClassFileLinks files={list} testId="att-file"/>:<p className="inst-muted inst-small">No files yet. Notes or a sheet attached here reach the batch.</p>}
  {open&&<FilePicker iid={iid} classId={classId} files={list} onClose={()=>setOpen(false)} onSaved={setList}/>}
 </div>;
}
