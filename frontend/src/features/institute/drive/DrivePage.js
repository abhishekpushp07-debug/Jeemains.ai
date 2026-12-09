import React,{useEffect,useRef,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {FolderPlus,RotateCcw,Trash2,Upload,X} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {run} from '../people/peopleParts';
import {DriveItem} from './DriveItem';
import {NameDialog} from './driveDialogs';
import {Meter,Trail,TypeIcon,sizeText,useDrive} from './driveParts';
import {ACCEPT,cancelDriveUpload,refuse,sendDriveFile} from './upload';

function useUploads(iid,onDone){
 const [list,setList]=useState([]);
 const set=(key,v)=>setList(l=>l.map(u=>u.key===key?{...u,...v}:u));
 async function send(u){
  set(u.key,{state:'sending',error:''});
  try{await sendDriveFile(iid,u.file,u.folder,(text,frac,id)=>set(u.key,{text,frac,...(id?{id}:{})}));set(u.key,{state:'done',text:'In the Drive',frac:1});onDone();}
  catch(e){set(u.key,{state:'error',error:e.message});}
 }
 function add(files,folder){
  const fresh=[...files].map((file,i)=>({key:Date.now()+'-'+i+'-'+file.name,file,folder,frac:0,text:'',error:refuse(file),state:refuse(file)?'refused':'waiting'}));
  setList(l=>[...fresh,...l.filter(u=>u.state!=='done')]);
  (async()=>{for(const u of fresh)if(u.state==='waiting')await send(u);})();
 }
 async function stop(u){if(u.id)await cancelDriveUpload(iid,u.id).catch(()=>{});setList(l=>l.filter(x=>x.key!==u.key));onDone();}
 return {list,add,send,stop,clear:()=>setList(l=>l.filter(u=>u.state==='sending'||u.state==='waiting'))};
}

function Uploads({up}){
 if(!up.list.length)return null;
 const busy=up.list.some(u=>u.state==='sending'||u.state==='waiting');
 return <div className="inst-card dv-uploads" data-testid="dv-uploads">
  <ul>{up.list.map(u=><li key={u.key} className={'dv-up is-'+u.state} data-testid={'dv-up-'+u.file.name}>
   <span className="dv-up-name"><strong>{u.file.name}</strong><small data-testid={'dv-up-state-'+u.file.name}>{u.error||u.text||(u.state==='waiting'?'Waiting…':'')} · {sizeText(u.file.size)}</small></span>
   {(u.state==='sending'||u.state==='done')&&<span className="dv-meter-bar" aria-hidden="true"><i style={{width:Math.round(u.frac*100)+'%'}}/></span>}
   {u.state==='error'&&<Button size="sm" variant="outline" onClick={()=>up.send(u)} data-testid={'dv-up-retry-'+u.file.name}><RotateCcw size={14}/>Try again</Button>}
   {(u.state==='error'||u.state==='refused')&&<Button size="icon" variant="ghost" onClick={()=>up.stop(u)} aria-label={'Remove '+u.file.name} data-testid={'dv-up-remove-'+u.file.name}><X size={15}/></Button>}
  </li>)}</ul>
  {!busy&&<Button size="sm" variant="ghost" onClick={up.clear} data-testid="dv-up-clear">Clear list</Button>}
 </div>;
}

function Bin({iid,onBack}){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const load=()=>api(`/institutes/${iid}/drive/bin`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message));
 useEffect(()=>{load();},[iid]);  // eslint-disable-line react-hooks/exhaustive-deps
 return <div className="dv-bin" data-testid="dv-bin">
  <div className="dv-top"><h2 className="dv-h"><Trash2 size={18}/>Bin</h2><Button variant="outline" onClick={onBack} data-testid="dv-bin-close">Back to Drive</Button></div>
  <p className="inst-muted inst-small">Items here come back with one tap for 30 days. After that they are gone for good and their space is free.</p>
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted" data-testid="dv-bin-empty">The bin is empty.</p>}
  {data&&data.items.length>0&&<ul className="dv-list">{data.items.map(i=><li key={i.id} className="dv-item" data-testid={'dv-bin-item-'+i.id}>
   <span className="dv-name"><TypeIcon type={i.type}/><span><strong>{i.name}</strong><small className="dv-meta">{i.days_left} day{i.days_left===1?'':'s'} left{i.kind==='file'?' · '+sizeText(i.size):''}</small></span></span>
   <span className="dv-actions"><Button size="sm" variant="outline" onClick={()=>run(()=>post(`/institutes/${iid}/drive/items/${i.id}/restore`),load)} data-testid={'dv-restore-'+i.id}><RotateCcw size={14}/>Bring back</Button></span>
  </li>)}</ul>}
 </div>;
}

export default function DrivePage(){
 const {inst,reload:reloadInst}=useInstitute();
 const [params,setParams]=useSearchParams();const folder=params.get('folder');
 const go=id=>setParams(id?{folder:id}:{});
 const {data,error,load}=useDrive(inst.id,folder);
 const [names,setNames]=useState({}),[dialog,setDialog]=useState(''),[bin,setBin]=useState(false);
 const pick=useRef(null);
 const up=useUploads(inst.id,()=>{load();reloadInst?.();});
 const staff=inst.role!=='student';
 useEffect(()=>{if(staff)api(`/institutes/${inst.id}/setup`).then(s=>setNames(Object.fromEntries(s.batches.map(b=>[b.id,b.name])))).catch(()=>{});},[inst.id,staff]);
 if(bin)return <Bin iid={inst.id} onBack={()=>{setBin(false);load();}}/>;
 return <div className="dv-page" data-testid="drive-page">
  <div className="dv-top">
   {data?<Trail trail={data.trail} onGo={go} top={staff?'Drive':'Shared with you'}/>:<span/>}
   {staff&&<div className="dv-tools">
    <Button className="btn btn-primary" onClick={()=>pick.current?.click()} data-testid="dv-upload"><Upload size={16}/>Upload files</Button>
    <Button variant="outline" onClick={()=>setDialog('folder')} data-testid="dv-new-folder"><FolderPlus size={16}/>New folder</Button>
    <Button variant="ghost" onClick={()=>setBin(true)} data-testid="dv-open-bin"><Trash2 size={16}/>Bin</Button>
    <input ref={pick} type="file" multiple accept={ACCEPT} hidden onChange={e=>{up.add(e.target.files,folder);e.target.value='';}} data-testid="dv-file-input"/>
   </div>}
  </div>
  {data?.usage&&<Meter usage={data.usage}/>}
  {staff&&<p className="inst-muted inst-small dv-rules">PDF, pictures, Word, PowerPoint, Excel and ZIP, up to 100 MB each. No videos yet. Big files go in parts, so a dropped network carries on where it stopped.</p>}
  <Uploads up={up}/>
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="dv-empty">{staff?(folder?'This folder is empty.':'Your Drive is empty. Upload notes, sheets and papers, then share them with batches.'):'Nothing is shared with your batches yet.'}</p>}
  {data&&data.items.length>0&&<ul className="dv-list" data-testid="dv-list">{data.items.filter(i=>i.state!=='uploading').map(i=>
   <DriveItem key={i.id} iid={inst.id} item={i} data={data} names={names} onFolder={go} onChanged={load}/>)}</ul>}
  {dialog==='folder'&&<NameDialog iid={inst.id} folder={folder} onClose={()=>setDialog('')} onSaved={load}/>}
 </div>;
}
