// Homework files: a phone photo is made lighter (about 2000 px, JPEG) before it goes; then 4 MB parts with their sha-256, like the Drive.
import React,{useEffect,useState} from 'react';
import {FileText,X} from 'lucide-react';
import {toast} from 'sonner';
import {fetchWithSession,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {sendPart,sha} from '../drive/upload';

export const TYPES='.pdf,.jpg,.jpeg,.png,.webp';
export const ACCEPT='image/jpeg,image/png,image/webp,application/pdf';
const MAX=15*1024*1024;
export const size=b=>b>=1048576?(b/1048576).toFixed(1)+' MB':Math.max(1,Math.round(b/1024))+' KB';
const fileUrl=(iid,id)=>`/institutes/${iid}/homework/files/${id}`;

async function lighter(file){
 if(!/^image\/(jpeg|png|webp)$/.test(file.type)||file.size<=2*1024*1024)return file;
 try{
  const bmp=await createImageBitmap(file,{imageOrientation:'from-image'});
  const k=Math.min(1,2000/Math.max(bmp.width,bmp.height));
  const c=document.createElement('canvas');c.width=Math.round(bmp.width*k);c.height=Math.round(bmp.height*k);
  const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(bmp,0,0,c.width,c.height);
  const blob=await new Promise(done=>c.toBlob(done,'image/jpeg',0.82));
  if(!blob||blob.size>=file.size)return file;
  return new File([blob],file.name.replace(/\.[^.]+$/,'')+'.jpg',{type:'image/jpeg'});
 }catch{return file;}
}

export function refuse(file){
 if(!TYPES.split(',').some(e=>file.name.toLowerCase().endsWith(e)))return `${file.name}: hand in photos (JPG, PNG, WebP) or a PDF.`;
 if(!file.size)return `${file.name} is empty.`;
 return '';
}

export async function sendHomeworkFile(iid,hid,raw,onProgress){
 const file=await lighter(raw);
 if(file.size>MAX)throw new Error(`${raw.name} is over 15 MB.`);
 const base=`/institutes/${iid}/homework/mine/${hid}/files`;
 const f=await post(base,{name:file.name,size:file.size,sha256:await sha(await file.arrayBuffer())});
 const have=new Set(f.received_parts);let done=have.size;
 for(let i=0;i<f.parts;i++){
  if(have.has(i))continue;
  await sendPart(`${base}/${f.id}`,i,file.slice(i*f.chunk_size,(i+1)*f.chunk_size));
  done+=1;onProgress?.(done/f.parts);
 }
 return post(`${base}/${f.id}/complete`);
}

export function openHomeworkFile(iid,f){
 const w=window.open('','_blank');
 fetchWithSession(fileUrl(iid,f.id)).then(async r=>{
  if(!r.ok){const d=await r.json().catch(()=>({}));throw new Error(d.error?.message||'This file could not be opened.');}
  const url=URL.createObjectURL(await r.blob());
  if(w)w.location.href=url;else window.location.href=url;
  setTimeout(()=>URL.revokeObjectURL(url),60000);
 }).catch(e=>{w?.close();toast.error(e.message);});
}

function Thumb({iid,f}){
 const [url,setUrl]=useState('');
 useEffect(()=>{
  if(f.ext==='pdf')return undefined;
  let u='',live=true;
  fetchWithSession(fileUrl(iid,f.id)).then(r=>r.ok?r.blob():null).then(b=>{if(b&&live){u=URL.createObjectURL(b);setUrl(u);}}).catch(()=>{});
  return ()=>{live=false;if(u)URL.revokeObjectURL(u);};
 },[iid,f.id,f.ext]);
 return url?<img src={url} alt={f.name}/>:<FileText size={24} aria-hidden="true"/>;
}

export function HwFiles({iid,items,onRemove,testId}){
 if(!items.length)return null;
 return <ul className="hw-files" data-testid={testId}>{items.map(f=><li key={f.id} className="hw-file" data-testid={testId+'-'+f.id}>
  <button type="button" className="hw-thumb" onClick={()=>openHomeworkFile(iid,f)} aria-label={'Open '+f.name} data-testid={testId+'-open-'+f.id}><Thumb iid={iid} f={f}/></button>
  <span className="hw-file-name">{f.name}<small>{size(f.size)}</small></span>
  {onRemove&&<Button size="icon" variant="ghost" className="hw-file-x" onClick={()=>onRemove(f)} aria-label={'Remove '+f.name} data-testid={testId+'-remove-'+f.id}><X size={15}/></Button>}
 </li>)}</ul>;
}

export const STATE={to_do:'To do',late:'Late now',missed:'Missed',handed:'Handed in',checked:'Checked',redo:'Redo',not_handed:'Not handed in'};
export function StateTag({s,late,testId}){
 const tone=s==='checked'?'is-done':s==='missed'||s==='redo'?'is-missed':s==='to_do'||s==='handed'?'is-open':'';
 return <span className={'wk-state '+tone} data-testid={testId}>{STATE[s]}{late&&s!=='missed'?' · late':''}</span>;
}
