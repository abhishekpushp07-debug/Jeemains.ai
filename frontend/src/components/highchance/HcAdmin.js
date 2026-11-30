// Super Admin › High chance, one subject: upload its PDFs (the unified importer), add a ready upload to the list, the tags sheet,
// and the list itself (order, take off, put back). A question taken off stays in every mock already made.
import React,{useRef,useState} from 'react';
import {ArrowDown,ArrowUp,FileSpreadsheet,Loader2,Plus,RefreshCw,Upload} from 'lucide-react';
import {Link} from 'react-router-dom';
import {toast} from 'sonner';
import {api,post,put} from '../../lib/api';
import {LevelChip} from '../LevelChip';

const STATUS={queued:'Line mein',organising:'Padh rahe hain',interrupted:'Ruk gaya: Retry',ready:'Taiyaar',blocked:'Galtiyan hain',failed:'Nahi bana'};

function UploadForm({subject,onDone}){
 const [format,setFormat]=useState('pdf'),[busy,setBusy]=useState(false);const q=useRef(null),s=useRef(null),key=useRef(null);
 async function send(){
  const qf=q.current?.files?.[0],sf=s.current?.files?.[0];
  if(!qf||(format==='pdf'&&!sf)){toast.error(format==='pdf'?'Questions aur Solutions (answer key ke saath) dono PDF chuniye.':'Excel workbook chuniye.');return;}
  setBusy(true);key.current ||= crypto.randomUUID();
  const form=new FormData();form.append('questions',qf);if(format==='pdf')form.append('solutions',sf);form.append('format',format);form.append('request_id',key.current);form.append('high_chance',subject);
  try{await api('/studio/imports',{method:'POST',body:form});toast.success('Upload mil gaya. Taiyaar hote hi "List mein jodo" dabaiye.');key.current=null;if(q.current)q.current.value='';if(s.current)s.current.value='';onDone();}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}
 }
 return <div data-testid="hc-admin-upload">
  <div className="ch-subjects" role="tablist" aria-label="Format">{[['pdf','PDF'],['xlsx','Excel']].map(([k,l])=><button key={k} type="button" role="tab" aria-selected={format===k} className={'ch-subject'+(format===k?' is-on is-physics':'')} onClick={()=>setFormat(k)} data-testid={'hc-admin-format-'+k}>{l}</button>)}</div>
  <div className="hc-admin-files">
   <label>{format==='pdf'?'Questions PDF':'Excel workbook (.xlsx)'}<input ref={q} type="file" accept={format==='pdf'?'.pdf':'.xlsx'} data-testid="hc-admin-file-questions"/></label>
   {format==='pdf'&&<label>Solutions PDF (answer key ke saath)<input ref={s} type="file" accept=".pdf" data-testid="hc-admin-file-solutions"/></label>}
   <button type="button" className="ch-btn" disabled={busy} onClick={send} data-testid="hc-admin-upload-send">{busy?<Loader2 size={16} className="spin"/>:<Upload size={16}/>}Upload</button>
  </div>
 </div>;
}

function Uploads({d,subject,uploads,onPage}){
 const [busy,setBusy]=useState('');
 async function add(id){setBusy(id);try{const r=await post(`/admin/high-chance/jee-main/${subject}/add`,{import_id:id,expected_revision:d.revision});toast.success(r.message);onPage(r);}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 if(!uploads.length)return <p className="ch-muted" data-testid="hc-admin-uploads-none">Abhi koi upload nahi.</p>;
 return <ul className="hc-admin-uploads" data-testid="hc-admin-uploads">{uploads.map(x=><li key={x.id} data-testid={'hc-admin-upload-'+x.id}>
  <span><b>{x.title}</b> · <span data-testid={'hc-admin-upload-status-'+x.id}>{STATUS[x.status]||x.status}</span> · {x.count} sawaal{x.issues?` · ${x.issues} galti`:''}{x.added?` · ${x.added} list mein`:''}</span>
  <span className="hc-admin-actions"><Link to={'/studio/imports/'+x.id} data-testid={'hc-admin-upload-open-'+x.id}>Dekho</Link>
   {x.status==='ready'&&!x.issues&&x.added<x.count&&<button type="button" disabled={!!busy} onClick={()=>add(x.id)} data-testid={'hc-admin-upload-add-'+x.id}>{busy===x.id?<Loader2 size={14} className="spin"/>:<Plus size={14}/>}List mein jodo</button>}</span></li>)}</ul>;
}

const LV={easy:'Easy',medium:'Medium',hard:'Hard',extremely_hard:'Extremely hard',none:'Score nahi (Medium)'};

// The tags sheet: a dry run first (what would change, nothing written), then "Lagao".
function TagsSheet({d,subject,onPage}){
 const ref=useRef(null),[busy,setBusy]=useState(false),[dry,setDry]=useState(null);
 async function send(f,apply){if(!f)return;setBusy(true);const form=new FormData();form.append('file',f);
  try{const r=await api(`/admin/high-chance/jee-main/${subject}/tags?revision=${d.revision}${apply?'':'&dry=true'}`,{method:'POST',body:form});
   if(apply){toast.success(r.message);setDry(null);onPage(r);}else setDry({file:f,r});}
  catch(e){toast.error(e.message,{duration:15000});setDry(null);}finally{setBusy(false);if(ref.current)ref.current.value='';}}
 return <div data-testid="hc-admin-tags"><div className="hc-admin-files"><label>Tags sheet (.xlsx): number (ya id), chapter, tag, score 0–100<input ref={ref} type="file" accept=".xlsx" disabled={busy} onChange={e=>send(e.target.files?.[0],false)} data-testid="hc-admin-tags-file"/></label>
  {busy?<Loader2 size={16} className="spin"/>:<FileSpreadsheet size={16} aria-hidden="true"/>}<small className="ch-muted">Pehle dry run: kya badlega, dikhta hai. Saari rows sahi hon tabhi lagti hai; jo sawaal sheet mein nahi, uska pehle jaisa rehta hai.</small></div>
  {dry&&<div className="hc-admin-dry" data-testid="hc-admin-tags-dry"><p data-testid="hc-admin-tags-dry-message">{dry.r.message}</p>
   <small data-testid="hc-admin-tags-dry-levels">{Object.entries(dry.r.levels).filter(([,n])=>n).map(([k,n])=>`${LV[k]} ${n}`).join(' · ')}</small>
   <span className="hc-admin-actions"><button type="button" disabled={busy} onClick={()=>send(dry.file,true)} data-testid="hc-admin-tags-apply">Lagao</button><button type="button" disabled={busy} onClick={()=>setDry(null)} data-testid="hc-admin-tags-cancel">Chhodo</button></span></div>}
 </div>;
}

function Row({it,first,last,busy,move,flip}){
 return <li className={'hc-admin-row'+(it.removed?' is-off':'')} data-testid={'hc-admin-item-'+it.id}>
  <b>{it.removed?'—':'Q '+it.number}</b>
  <div><p data-testid={'hc-admin-item-text-'+it.id}>{it.text||'(sirf picture)'}{it.pictures?` · ${it.pictures} picture`:''}</p>
   <small>{it.chapter||'Chapter nahi diya'}{it.tag?' · '+it.tag:''} · {it.type==='integer'?'Numerical':'MCQ'} · key {it.answer||'—'} · {it.source}</small>
   <small>{it.level?<LevelChip level={it.level}/>:'Level: Medium (score nahi)'}{it.score!=null?` · score ${it.score}`:''}</small></div>
  <span className="hc-admin-actions">{!it.removed&&<><button type="button" disabled={busy||first} onClick={()=>move(it.id,-1)} aria-label="Upar" data-testid={'hc-admin-up-'+it.id}><ArrowUp size={14}/></button>
   <button type="button" disabled={busy||last} onClick={()=>move(it.id,1)} aria-label="Neeche" data-testid={'hc-admin-down-'+it.id}><ArrowDown size={14}/></button></>}
   <button type="button" disabled={busy} onClick={()=>flip(it)} data-testid={'hc-admin-remove-'+it.id}>{it.removed?'Wapas lao':'Hatao'}</button></span>
 </li>;
}

export function SubjectPanel({d,s,onPage,reload}){
 const [busy,setBusy]=useState(false);
 const active=s.items.filter(x=>!x.removed);
 async function run(job){setBusy(true);try{onPage(await job());}catch(e){toast.error(e.message,{duration:10000});reload();}finally{setBusy(false);}}
 const move=(id,by)=>run(()=>{const ids=active.map(x=>x.id),i=ids.indexOf(id);[ids[i],ids[i+by]]=[ids[i+by],ids[i]];return put(`/admin/high-chance/jee-main/${s.name}/order`,{ids,expected_revision:d.revision});});
 const flip=it=>run(()=>post(`/admin/high-chance/jee-main/items/${it.id}/remove`,{removed:!it.removed,expected_revision:d.revision}));
 return <section className="ch-card" data-testid={'hc-admin-subject-'+s.name.toLowerCase()}>
  <h2 className="ch-h2">{s.short} · {active.length} sawaal list mein</h2>
  <UploadForm subject={s.name} onDone={reload}/>
  <div className="ch-sh-head"><h3 className="ch-h2">Uploads</h3><button type="button" className="ch-btn ghost" onClick={reload} data-testid="hc-admin-refresh"><RefreshCw size={15}/>Refresh</button></div>
  <Uploads d={d} subject={s.name} uploads={s.uploads} onPage={onPage}/>
  <TagsSheet d={d} subject={s.name} onPage={onPage}/>
  {s.items.length?<ul className="hc-admin-list" data-testid="hc-admin-list">{s.items.map(it=><Row key={it.id} it={it} busy={busy} first={it.number===1} last={it.number===active.length} move={move} flip={flip}/>)}</ul>
   :<p className="ch-muted" data-testid="hc-admin-list-empty">List khaali hai. Upload taiyaar hone par "List mein jodo" dabaiye.</p>}
 </section>;
}
