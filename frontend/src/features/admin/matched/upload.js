// Matched: one owner file to the server in 4 MB parts, each with its own sha-256; a part that already arrived is never sent again.
import {post,fetchWithSession} from '../../../lib/api';

const hex=b=>Array.from(new Uint8Array(b),v=>v.toString(16).padStart(2,'0')).join('');
const sha=async data=>hex(await crypto.subtle.digest('SHA-256',data));
const wait=ms=>new Promise(done=>setTimeout(done,ms));

async function sendPart(id,i,chunk){
 const h=await sha(await chunk.arrayBuffer());
 let r=null;
 for(let t=1;t<=5;t++){
  r=await fetchWithSession(`/admin/matched/files/${id}/parts/${i}?sha256=${h}`,{method:'PUT',headers:{'Content-Type':'application/octet-stream'},body:chunk}).catch(()=>null);
  if(r&&(r.ok||(r.status<500&&r.status!==408&&r.status!==429)))break;
  await wait(1500*t);
 }
 if(!r||!r.ok){const d=r?await r.json().catch(()=>({})):{};throw new Error(d.error?.message||d.detail||`Hissa ${i+1} nahi gaya. Wahi file dobara chuniye: jo hisse gaye woh rakhe hain.`);}
}

export async function sendMatchedFile(role,file,onProgress){
 onProgress('File check ho rahi hai…',0);
 const f=await post('/admin/matched/files',{role,filename:file.name,size:file.size,sha256:await sha(await file.arrayBuffer())});
 if(f.state!=='uploading'){onProgress('Yeh file pehle se aayi hai: wahi dikh rahi hai.',1);return f;}
 const have=new Set(f.received_parts||[]);let done=have.size;
 for(let i=0;i<f.parts;i++){
  if(have.has(i))continue;
  await sendPart(f.id,i,file.slice(i*f.chunk_size,(i+1)*f.chunk_size));
  done+=1;onProgress(`Bhej rahe hain… ${f.parts} mein se ${done} hisse`,done/f.parts);
 }
 onProgress('Pahunch gayi. Check aur dry run ho raha hai…',1);
 return post(`/admin/matched/files/${f.id}/complete`);
}
