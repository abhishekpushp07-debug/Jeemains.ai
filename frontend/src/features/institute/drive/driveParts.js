import React,{useCallback,useEffect,useState} from 'react';
import {ChevronRight,File,FileArchive,FileImage,FileSpreadsheet,FileText,Folder,HardDrive,Presentation} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile,fetchWithSession} from '../../../lib/api';

const ICONS={Folder,PDF:FileText,Picture:FileImage,Word:File,PowerPoint:Presentation,Excel:FileSpreadsheet,ZIP:FileArchive};
export const TypeIcon=({type,size=20})=>{const I=ICONS[type]||File;return <I size={size} aria-hidden="true"/>;};
export function sizeText(b){
 if(b==null)return '';
 if(b>=1024**3)return (b/1024**3).toFixed(1)+' GB';
 if(b>=1024**2)return (b/1024**2).toFixed(b>=10*1024**2?0:1)+' MB';
 return Math.max(1,Math.round(b/1024))+' KB';
}
export const fileUrl=(iid,id)=>`/institutes/${iid}/drive/files/${id}/download`;

/** Opens a file in a new tab (PDFs and pictures show there; other files download). */
export function openFile(iid,item){
 const w=window.open('','_blank');
 fetchWithSession(fileUrl(iid,item.id)+'?view=true').then(async r=>{
  if(!r.ok){const d=await r.json().catch(()=>({}));throw new Error(d.error?.message||'This file could not be opened.');}
  const url=URL.createObjectURL(await r.blob());
  if(w)w.location.href=url;else window.location.href=url;
  setTimeout(()=>URL.revokeObjectURL(url),60000);
 }).catch(e=>{w?.close();toast.error(e.message);});
}
export const saveFile=(iid,item)=>downloadFile(fileUrl(iid,item.id),item.name).catch(e=>toast.error(e.message));

export function useDrive(iid,folder,extra=''){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/drive${extra}${folder?(extra?'&':'?')+'folder='+folder:''}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[iid,folder,extra]);
 useEffect(()=>{setData(null);load();},[load]);
 return {data,error,load};
}

export function Trail({trail,onGo,top='Drive',testId='dv-trail'}){
 return <nav className="dv-trail" aria-label="Folders" data-testid={testId}>
  <button type="button" onClick={()=>onGo(null)} data-testid={testId+'-top'}><HardDrive size={15}/>{top}</button>
  {trail.map(t=><React.Fragment key={t.id}><ChevronRight size={14} aria-hidden="true"/><button type="button" onClick={()=>onGo(t.id)} data-testid={testId+'-'+t.id}>{t.name}</button></React.Fragment>)}
 </nav>;
}

export function Meter({usage}){
 const pct=Math.min(100,Math.round(usage.used/usage.limit*100));
 return <div className={'dv-meter'+(pct>=90?' is-full':'')} data-testid="dv-meter">
  <span><strong data-testid="dv-used">{sizeText(usage.used)||'0 KB'}</strong> of {sizeText(usage.limit)} used</span>
  <span className="dv-meter-bar" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100} aria-label="Drive space used"><i style={{width:pct+'%'}}/></span>
 </div>;
}
