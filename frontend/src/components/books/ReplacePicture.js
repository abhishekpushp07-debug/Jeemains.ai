import React,{useEffect,useRef,useState} from 'react';
import {Loader2,ImageUp,RotateCcw,ChevronLeft,ChevronRight,Maximize,Eye,FileUp} from 'lucide-react';
import {Button} from '../ui/button';
import {Dialog,DialogContent,DialogHeader,DialogTitle,DialogDescription} from '../ui/dialog';
import {post,fetchWithSession} from '../../lib/api';
import {useAuth} from '../../lib/auth';
import {BookError,PrivateBookImage} from './BookShared';
import {toast} from 'sonner';
import '../../replace-picture.css';

// "Picture badlo": any picture of a question (the question, one option, a solution) replaced by a part of an image or PDF, cropped here.
const LIMIT=20*1024*1024;
const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
const slug=t=>t.replace(':','-').toLowerCase();
export const nameOf=t=>{const [k,v]=t.split(':');return k==='piece'?(v==='q'?'Sawaal':'Option '+v):`${k==='question'?'Sawaal':'Solution'} picture ${Number(v)+1}`;};
const replacedPath=(bookId,mockId,q,t)=>`/admin/books/${bookId}/mocks/${mockId}/questions/${q.id}/replaced/${encodeURIComponent(t)}`;

// The pictures a student gets for this question: its pieces when it is cut, else its whole pictures; then its solution pictures.
function targetsOf(q){
 const cut=q.cut&&['ok','manual','trim'].includes(q.cut.status);
 const pieces=cut?[...new Set(q.cut.parts.map(p=>p.part))].map(p=>'piece:'+p):[];
 const whole=cut?[]:Array.from({length:q.question_images},(_,i)=>'question:'+i);
 return [...pieces,...whole,...Array.from({length:q.solution_images},(_,i)=>'solution:'+i)];
}

function useObjectUrl(path){
 const [url,setUrl]=useState(''),[error,setError]=useState('');
 useEffect(()=>{
  if(!path){setUrl('');return undefined;}
  const ctl=new AbortController();let made;setUrl('');setError('');
  fetchWithSession(path,{signal:ctl.signal}).then(async r=>{if(!r.ok)throw new Error('Picture nahi khuli. Dobara koshish karo.');made=URL.createObjectURL(await r.blob());if(!ctl.signal.aborted)setUrl(made);})
   .catch(e=>{if(e.name!=='AbortError')setError(e.message);});
  return()=>{ctl.abort();if(made)URL.revokeObjectURL(made);};
 },[path]);
 return {url,error};
}

export function ReplacedPiece({bookId,mockId,q,part,width}){
 const {url}=useObjectUrl(replacedPath(bookId,mockId,q,'piece:'+part.part));
 return <img className="piece-img" src={url||undefined} style={{width,aspectRatio:`${part.w} / ${part.h}`,background:'#fff'}} alt={part.part==='q'?'Sawaal ki nayi picture':'Option '+part.part+' ki nayi picture'} data-testid={`replaced-piece-${q.number}-${part.part}`}/>;
}

async function sendSource({bookId,mockId,file,onProgress}){
 if(file.size>LIMIT)throw new Error('File 20 MB tak ki chuno.');
 const base=`/admin/books/${bookId}/mocks/${mockId}/replace/sources`;
 const src=await post(base,{filename:(file.name||'picture').slice(0,200),size:file.size,sha256:await sha(await file.arrayBuffer())});
 if(src.state==='ready')return src;
 const have=new Set(src.received_parts),total=Math.ceil(file.size/src.chunk_size);
 for(let i=0;i<total;i++){
  if(have.has(i))continue;
  const chunk=file.slice(i*src.chunk_size,(i+1)*src.chunk_size),hash=await sha(await chunk.arrayBuffer());
  let r=null;
  for(let t=0;t<4&&!(r&&r.ok);t++){
   r=await fetchWithSession(`${base}/${src.id}/parts/${i}?sha256=${hash}`,{method:'PUT',headers:{'Content-Type':'application/octet-stream'},body:chunk}).catch(()=>null);
   if(r&&!r.ok&&r.status<500&&r.status!==408&&r.status!==429)break;
  }
  if(!r||!r.ok){const d=r?await r.json().catch(()=>({})):{};throw new Error(d.error?.message||d.detail||'File bhejte waqt connection toota. Wahi file dobara chuno.');}
  onProgress((i+1)/total);
 }
 return post(`${base}/${src.id}/complete`);
}

// Drag on the page to draw the box of the part that is wanted (mouse or finger).
function CropArea({src,box,onBox}){
 const ref=useRef(null),start=useRef(null);
 const at=e=>{const r=ref.current.getBoundingClientRect();return [Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),Math.min(1,Math.max(0,(e.clientY-r.top)/r.height))];};
 function down(e){e.preventDefault();ref.current.setPointerCapture?.(e.pointerId);start.current=at(e);}
 function move(e){if(!start.current)return;const [x,y]=at(e),[sx,sy]=start.current;if(Math.abs(x-sx)>.004||Math.abs(y-sy)>.004)onBox([Math.min(sx,x),Math.min(sy,y),Math.max(sx,x),Math.max(sy,y)].map(v=>Math.round(v*1e5)/1e5));}
 function up(){start.current=null;}
 return <div ref={ref} className="rp-crop" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} data-testid="replace-crop-area">
  <img src={src} alt="Upload kiya hua page" draggable={false} data-testid="replace-source-page"/>
  {box&&<div className="rp-box" style={{left:`${box[0]*100}%`,top:`${box[1]*100}%`,width:`${(box[2]-box[0])*100}%`,height:`${(box[3]-box[1])*100}%`}} data-testid="replace-crop-box"/>}
 </div>;
}

function Current({bookId,mockId,q,target,replaced}){
 const [kind,at]=target.split(':');
 if(replaced)return <PrivateBookImage path={replacedPath(bookId,mockId,q,target)} alt="Abhi wali picture" testId="replace-current-img"/>;
 if(kind!=='piece')return <PrivateBookImage path={`/admin/books/${bookId}/mocks/${mockId}/questions/${q.id}/asset/${kind}/${at}`} alt="Abhi wali picture" testId="replace-current-img"/>;
 // A piece is cut out of the question's printed region: that whole region is shown, so the owner sees what the machine cut from.
 return <><small className="held-hint" data-testid="replace-current-note">Machine ne {at==='q'?'sawaal':'option '+at} isi hisse se kaata hai:</small><PrivateBookImage path={`/admin/books/${bookId}/mocks/${mockId}/questions/${q.id}/asset/question/0`} alt="Kitaab ka poora sawaal" testId="replace-current-img"/></>;
}

function PagePicker({bookId,mockId,src,box,setBox,page,setPage}){
 const {url,error}=useObjectUrl(`/admin/books/${bookId}/mocks/${mockId}/replace/sources/${src.id}/page/${page}`);
 return <div className="rp-step">
  <div className="rp-row"><strong>2. Jo hissa chahiye uspar box banao</strong>{src.pages>1&&<span className="rp-pages"><Button size="sm" variant="outline" disabled={page<=1} onClick={()=>{setPage(page-1);setBox(null);}} aria-label="Pichhla page" data-testid="replace-page-prev"><ChevronLeft size={15}/></Button><span data-testid="replace-page-number">Page {page} / {src.pages}</span><Button size="sm" variant="outline" disabled={page>=src.pages} onClick={()=>{setPage(page+1);setBox(null);}} aria-label="Agla page" data-testid="replace-page-next"><ChevronRight size={15}/></Button></span>}
   <Button size="sm" variant="outline" onClick={()=>setBox([0,0,1,1])} data-testid="replace-whole-page"><Maximize size={15}/>Poora page lo</Button></div>
  {error?<p className="book-error" role="alert">{error}</p>:url?<CropArea src={url} box={box} onBox={setBox}/>:<p className="held-hint" data-testid="replace-page-loading"><Loader2 size={15} className="spin"/>Page khul raha hai…</p>}
 </div>;
}

function ReplaceDialog({bookId,mockId,q,target,revision,live,replaced,onClose,onSaved}){
 const [src,setSrc]=useState(null),[progress,setProgress]=useState(-1),[page,setPage]=useState(1),[box,setBox]=useState(null);
 const [preview,setPreview]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 useEffect(()=>{setPreview(null);},[box,page,src]);
 async function choose(e){const file=e.target.files?.[0];e.target.value='';if(!file)return;setError('');setSrc(null);setBox(null);setPage(1);setProgress(0);
  try{setSrc(await sendSource({bookId,mockId,file,onProgress:setProgress}));}catch(x){setError(x.message);}finally{setProgress(-1);}}
 const body=save=>({revision,question_id:q.id,target,source_id:src.id,page,rect:box,save});
 async function look(){setBusy(true);setError('');try{setPreview(await post(`/admin/books/${bookId}/mocks/${mockId}/replace`,body(false)));}catch(x){setError(x.message);}finally{setBusy(false);}}
 async function save(){setBusy(true);setError('');try{const r=await post(`/admin/books/${bookId}/mocks/${mockId}/replace`,body(true));toast.success(r.message);onSaved();onClose();}catch(x){setError(x.message);}finally{setBusy(false);}}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}>
  <DialogContent className="rp-dialog" data-testid="replace-dialog">
   <DialogHeader><DialogTitle data-testid="replace-dialog-title">{q.subject} Q{q.number} · {nameOf(target)} badlo</DialogTitle>
    <DialogDescription>Apni image (PNG, JPG, WebP) ya PDF chuno, jo hissa chahiye uspar box banao, dekho, phir Replace karo. Machine wali picture delete nahi hoti: "Machine wala wapas" se laut aati hai.</DialogDescription></DialogHeader>
   {live&&<p className="admin-note warn" data-testid="replace-live-warning">Yeh mock Live hai. Replace karte hi har student ko nayi picture dikhegi, unhe bhi jo paper de chuke hain.</p>}
   <div className="rp-step"><strong>1. Image ya PDF chuno</strong>
    <label className="rp-file"><FileUp size={16}/><span>{src?`${src.filename} (${src.pages} page)`:'File chuno (20 MB tak)'}</span><input type="file" accept="image/png,image/jpeg,image/webp,application/pdf,.pdf" onChange={choose} disabled={progress>=0||busy} data-testid="replace-file-input"/></label>
    {progress>=0&&<p className="held-hint" data-testid="replace-upload-progress"><Loader2 size={15} className="spin"/>File ja rahi hai… {Math.round(progress*100)}%</p>}
   </div>
   {src&&<PagePicker bookId={bookId} mockId={mockId} src={src} box={box} setBox={setBox} page={page} setPage={setPage}/>}
   {src&&<div className="rp-actions"><Button variant="outline" disabled={!box||busy} onClick={look} data-testid="replace-preview-button">{busy&&!preview?<Loader2 size={16} className="spin"/>:<Eye size={16}/>}3. Dekho kaisa dikhega</Button></div>}
   {preview&&<div className="rp-compare" data-testid="replace-compare">
    <figure><figcaption>Abhi</figcaption><Current bookId={bookId} mockId={mockId} q={q} target={target} replaced={replaced}/></figure>
    <figure><figcaption>Nayi (student ko aise dikhegi)</figcaption><img src={preview.image} alt="Nayi picture" data-testid="replace-preview-img"/></figure>
   </div>}
   <BookError error={error}/>
   {preview&&<div className="rp-actions"><Button disabled={busy} onClick={save} data-testid="replace-save-button">{busy?<Loader2 size={16} className="spin"/>:<ImageUp size={16}/>}Replace karo</Button><Button variant="ghost" disabled={busy} onClick={onClose} data-testid="replace-cancel-button">Rehne do</Button></div>}
  </DialogContent>
 </Dialog>;
}

function Undo({tag,target,onUndo,busy}){
 const [ask,setAsk]=useState(false);
 if(!ask)return <Button size="sm" variant="ghost" onClick={()=>setAsk(true)} data-testid={`${tag}-undo-${slug(target)}`}><RotateCcw size={14}/>Machine wala wapas</Button>;
 return <span className="rp-ask">Pakka?<Button size="sm" variant="outline" disabled={busy} onClick={()=>onUndo(target).finally(()=>setAsk(false))} data-testid={`${tag}-undo-yes-${slug(target)}`}>Haan</Button><Button size="sm" variant="ghost" onClick={()=>setAsk(false)} data-testid={`${tag}-undo-no-${slug(target)}`}>Rehne do</Button></span>;
}

export function ReplaceParts({q,bookId,mockId,revision,frozen,onSaved}){
 const {user}=useAuth();const tag='held-q-'+q.number+'-replace';
 const [open,setOpen]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const targets=targetsOf(q),replaced=q.replaced||[];
 if(user?.role!=='owner'||!targets.length)return null;
 async function undo(target){setBusy(true);setError('');try{const r=await post(`/admin/books/${bookId}/mocks/${mockId}/replace/undo`,{revision,question_id:q.id,target});toast.success(r.message);onSaved();}catch(x){setError(x.message);}finally{setBusy(false);}}
 return <fieldset className="rp-parts" data-testid={tag}>
  <legend>Picture badlo</legend>
  <small className="held-hint">Kisi bhi picture ki jagah apni image ya PDF ka hissa lagao. {frozen?'Yeh mock Live hai: badalte hi har student ko nayi picture dikhegi.':'Live karte waqt yahi lagegi.'}</small>
  <div className="rp-list">{targets.map(t=><div key={t} className={'rp-item'+(replaced.includes(t)?' is-replaced':'')}>
   <Button size="sm" variant="outline" disabled={busy} onClick={()=>setOpen(t)} data-testid={`${tag}-${slug(t)}`}><ImageUp size={14}/>{nameOf(t)}</Button>
   {replaced.includes(t)&&<><span className="rp-badge" data-testid={`${tag}-badge-${slug(t)}`}>Badli hui</span><Undo tag={tag} target={t} onUndo={undo} busy={busy}/></>}
  </div>)}</div>
  <BookError error={error}/>
  {open&&<ReplaceDialog bookId={bookId} mockId={mockId} q={q} target={open} revision={revision} live={frozen} replaced={replaced.includes(open)} onClose={()=>setOpen(null)} onSaved={onSaved}/>}
 </fieldset>;
}
