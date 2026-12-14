// Matched › Upload: the five owner files (each in parts, kept privately), then each workbook or pack read as a dry run; "Lagao" applies it.
import React,{useEffect,useRef,useState} from 'react';
import {Upload,Loader2,Check,RotateCcw,Eye} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {sendMatchedFile} from './upload';

const ORDER=['A','B','pack','atlas','cards'];
const STATE={uploading:'Aadhi aayi',checking:'Check ho rahi',stored:'Rakhi gayi',kept:'Storage ka intezaar',refused:'Nahi li',failed:'Dobara bhejiye'};
const IMP={reading:'Padh rahe',ready:'Dry run taiyaar',applying:'Lag raha',applied:'Lag gaya',paused:'Ruka: sheet dekhiye',refused:'Nahi li',failed:'Ruk gaya'};
const mb=n=>(n/1048576).toFixed(1)+' MB';

function Slot({role,info,file,refresh}){
 const input=useRef(null),[msg,setMsg]=useState(''),[busy,setBusy]=useState(false);
 async function pick(e){
  const f=e.target.files?.[0];e.target.value='';if(!f)return;
  setBusy(true);
  try{await sendMatchedFile(role,f,m=>setMsg(m));toast.success(info.label+': pahunch gayi');refresh();}
  catch(x){setMsg(x.message);}finally{setBusy(false);}
 }
 async function again(){setBusy(true);try{await post(`/admin/matched/files/${file.id}/complete`);refresh();}catch(x){setMsg(x.message);}finally{setBusy(false);}}
 return <div className="mt-slot" data-testid={'matched-slot-'+role}>
  <div><b>{info.label}</b><small className="ch-muted">{info.ext} · {info.max_mb} MB tak</small></div>
  {file?<p className="mt-file" data-testid={'matched-file-'+role}><span className={'mt-badge s-'+file.state}>{STATE[file.state]||file.state}</span>{file.filename} · {mb(file.size)}{file.pages?` · ${file.pages} pages`:''}</p>:<p className="ch-muted">Abhi koi file nahi.</p>}
  {file?.say&&<p className="mt-say" data-testid={'matched-file-say-'+role}>{file.say}</p>}
  {msg&&<p className="ch-muted" data-testid={'matched-progress-'+role}>{msg}</p>}
  <div className="mt-row">
   <input ref={input} type="file" accept={info.ext} hidden onChange={pick} data-testid={'matched-input-'+role}/>
   <button type="button" className="ch-btn" disabled={busy} onClick={()=>input.current?.click()} data-testid={'matched-upload-'+role}>{busy?<Loader2 size={16} className="spin"/>:<Upload size={16}/>}{file?'Nayi file':'Upload'}</button>
   {file?.state==='kept'&&<button type="button" className="ch-btn ghost" disabled={busy} onClick={again} data-testid={'matched-retry-'+role}><RotateCcw size={15}/>Phir rakho</button>}
  </div>
 </div>;
}

function Counts({i}){
 const s=i.summary||{};
 if(i.role==='pack'&&s.counts)return <p className="ch-muted">{s.counts.families} families · {s.counts.topics} topics · {s.counts.identity} sawaal · {s.counts.owner_check} owner check · {s.counts.twins} near-copy jodiyan · nayi {s.changes?.new}, badli {s.changes?.changed}</p>;
 if(!s.shown)return null;
 return <p className="ch-muted" data-testid={'matched-import-counts-'+i.id}>Ready {s.shown.ready} · Paper ka intezaar {s.shown.waiting} · Review {s.shown.review} · Rejected {s.shown.rejected} — nayi {s.changes.new}, badli {s.changes.changed}, wahi {s.changes.same}</p>;
}

function Items({id}){
 const [f,setF]=useState(''),[page,setPage]=useState(1),[d,setD]=useState(null);
 useEffect(()=>{api(`/admin/matched/imports/${id}?s=${f}&page=${page}`).then(setD).catch(()=>setD(null));},[id,f,page]);
 if(!d)return <p className="ch-muted"><Loader2 size={14} className="spin"/>…</p>;
 const sheets=d.summary?.sheets||[];
 return <div className="mt-items" data-testid="matched-import-items">
  {sheets.some(x=>x.missing?.length||x.collisions?.length)&&<ul className="mt-say">{sheets.map(x=><li key={x.sheet}>{x.sheet}: {x.missing?.length?'nahi mile: '+x.missing.join(', '):''} {x.collisions?.length?'do baar: '+x.collisions.join(', '):''}</li>)}</ul>}
  <div className="mt-pills">{['','ready','waiting','review','rejected'].map(k=><button key={k||'all'} type="button" className={f===k?'is-on':''} onClick={()=>{setF(k);setPage(1);}} data-testid={'matched-items-filter-'+(k||'all')}>{k||'sab'}</button>)}</div>
  <table className="mt-table"><thead><tr><th>Sawaal</th><th>Haal</th><th>Badlav</th><th>Wajah</th></tr></thead>
   <tbody>{d.items.map(x=><tr key={x.k+x.r}><td>{x.k}</td><td>{x.s}</td><td>{x.c}</td><td>{x.p.join(', ')}</td></tr>)}</tbody></table>
  <div className="mt-row"><button type="button" className="ch-btn ghost" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid="matched-items-prev">Pichhe</button>
   <span className="ch-muted">{d.items_total} mein se page {page}</span>
   <button type="button" className="ch-btn ghost" disabled={page*100>=d.items_total} onClick={()=>setPage(p=>p+1)} data-testid="matched-items-next">Aage</button></div>
 </div>;
}

function ImportRow({i,refresh}){
 const [open,setOpen]=useState(false),[busy,setBusy]=useState(false);
 async function apply(){setBusy(true);try{const r=await post(`/admin/matched/imports/${i.id}/apply`);toast.success(`${r.applied} cards par laga`);refresh();}catch(x){toast.error(x.message);}finally{setBusy(false);}}
 return <li className="ch-card mt-import" data-testid={'matched-import-'+i.id}>
  <div className="mt-row"><b>{i.role==='pack'?'Engine Pack':'Source '+i.role}</b><span className={'mt-badge s-'+i.state}>{IMP[i.state]||i.state}</span><span className="ch-muted">{i.filename}</span>{i.current&&<span className="mt-badge s-stored">Abhi lagi hui</span>}</div>
  <Counts i={i}/>{i.say&&<p className="mt-say">{i.say}</p>}
  <div className="mt-row">
   {i.role!=='pack'&&<button type="button" className="ch-btn ghost" onClick={()=>setOpen(v=>!v)} data-testid={'matched-import-view-'+i.id}><Eye size={15}/>{open?'Band':'Dry run dekho'}</button>}
   {i.state==='ready'&&<button type="button" className="ch-btn" disabled={busy} onClick={apply} data-testid={'matched-import-apply-'+i.id}>{busy?<Loader2 size={16} className="spin"/>:<Check size={16}/>}Lagao</button>}
  </div>
  {open&&<Items id={i.id}/>}
 </li>;
}

export default function MatchedUpload({s,refresh}){
 return <div data-testid="matched-upload">
  <section className="mt-slots">{ORDER.map(r=><Slot key={r} role={r} info={s.roles[r]} file={s.files[r]} refresh={refresh}/>)}</section>
  <h2 className="ch-h2">Dry runs aur imports</h2>
  {s.imports.length?<ul className="mt-list">{s.imports.map(i=><ImportRow key={i.id} i={i} refresh={refresh}/>)}</ul>:<p className="ch-muted" data-testid="matched-no-imports">Abhi koi import nahi. Pehle Engine Pack, phir Source A aur B.</p>}
 </div>;
}
