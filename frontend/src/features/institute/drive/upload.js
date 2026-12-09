// Drive: one file to the institute's Drive in 4 MB parts, each with its own sha-256; choosing the same file again carries on where it stopped.
import {post,fetchWithSession} from '../../../lib/api';

const hex=b=>Array.from(new Uint8Array(b),v=>v.toString(16).padStart(2,'0')).join('');
export const sha=async data=>hex(await crypto.subtle.digest('SHA-256',data));
const wait=ms=>new Promise(done=>setTimeout(done,ms));
export const FILE_MAX=100*1024*1024;
export const ACCEPT='.pdf,.png,.jpg,.jpeg,.webp,.gif,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.zip';
const VIDEO=/\.(mp4|mov|avi|mkv|webm|m4v|3gp|wmv|flv|mpe?g)$/i;

/** Why this file cannot go to the Drive, or '' when it can. */
export function refuse(file){
 if(VIDEO.test(file.name)||file.type.startsWith('video/'))return 'Videos are not allowed in the Drive yet.';
 if(!ACCEPT.split(',').some(e=>file.name.toLowerCase().endsWith(e)))return 'Use PDF, pictures, Word, PowerPoint, Excel or ZIP.';
 if(file.size>FILE_MAX)return 'This file is over 100 MB.';
 if(!file.size)return 'This file is empty.';
 return '';
}

export async function sendPart(base,i,chunk){
 const h=await sha(await chunk.arrayBuffer());
 let r=null;
 for(let t=1;t<=5;t++){
  r=await fetchWithSession(`${base}/parts/${i}?sha256=${h}`,{method:'PUT',headers:{'Content-Type':'application/octet-stream'},body:chunk}).catch(()=>null);
  if(r&&(r.ok||(r.status<500&&r.status!==408&&r.status!==429)))break;
  await wait(1500*t);
 }
 if(!r||!r.ok){const d=r?await r.json().catch(()=>({})):{};throw new Error(d.error?.message||d.detail||'The network dropped. Tap "Try again": the parts that went are kept.');}
}

export async function sendDriveFile(iid,file,folderId,onProgress){
 const base=`/institutes/${iid}/drive/files`;
 onProgress('Checking the file…',0);
 const f=await post(base,{name:file.name,size:file.size,sha256:await sha(await file.arrayBuffer()),folder_id:folderId||null});
 onProgress(f.received_parts.length?'Carrying on where it stopped…':'Sending…',f.received_parts.length/f.parts,f.id);
 const have=new Set(f.received_parts);let done=have.size;
 for(let i=0;i<f.parts;i++){
  if(have.has(i))continue;
  await sendPart(`${base}/${f.id}`,i,file.slice(i*f.chunk_size,(i+1)*f.chunk_size));
  done+=1;onProgress(`Sending… ${Math.round(done/f.parts*100)}%`,done/f.parts,f.id);
 }
 onProgress('Saving in the Drive…',1,f.id);
 return post(`${base}/${f.id}/complete`);
}

export const cancelDriveUpload=(iid,id)=>post(`/institutes/${iid}/drive/files/${id}/cancel`);
