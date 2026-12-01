// Score 200 › one mock's crop gallery: every question piece, option pieces and the worked solution; hold / chhodo an item;
// "Crop check Pass" opens the Live button (it is bound to these exact pictures; any change asks again).
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {ChevronLeft,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {acquireSourceAsset} from '../../../lib/privateResources';

function Pic({fid,alt,testId}){
 const ref=useRef(null),[url,setUrl]=useState(''),[seen,setSeen]=useState(false);
 useEffect(()=>{const o=new IntersectionObserver(([e])=>{if(e.isIntersecting){setSeen(true);o.disconnect();}},{rootMargin:'400px'});if(ref.current)o.observe(ref.current);return()=>o.disconnect();},[]);
 useEffect(()=>{if(!seen)return;let rel=null,live=true;acquireSourceAsset('/admin/score200/picture/'+fid).then(a=>{if(live){rel=a.release;setUrl(a.url);}else a.release();}).catch(()=>{});return()=>{live=false;rel&&rel();};},[seen,fid]);
 return <div className="s2a-pic" ref={ref} data-testid={testId}>{url?<img src={url} alt={alt}/>:<b>{alt}</b>}</div>;
}

function Item({s,x,onChange}){
 const [sol,setSol]=useState(false),[busy,setBusy]=useState(false);
 async function flag(kind,on){setBusy(true);try{const r=await post(`/admin/score200/${s}/items/${x.qid}/${kind}`,{on,why:on?(kind==='hold'?'Crop/sawaal theek nahi':'Owner ne dekh kar chhoda'):''});onChange(r.item);}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 const q=x.pieces.find(p=>p.part==='q'),opts=x.pieces.filter(p=>p.part!=='q');
 return <article className="s2a-item" data-testid={'s2a-item-'+x.qid}>
  <header><b>{x.pos}. {x.qid} · {x.subject} · {x.format==='mcq'?'MCQ':'Numerical'} · key {x.key}</b>
   <span><span className={'s2a-chip '+(x.state==='matched'?'ok':x.state==='crop'?'wait':'bad')} data-testid={'s2a-item-state-'+x.qid}>{x.state}</span> <small>{x.alloc} · {x.bin} · {x.level}{x.credited?' · credited fig':''}</small></span></header>
  {x.pieces.length?<div className="s2a-pics">{q&&<Pic fid={q.file_id} alt={'Question '+x.pos}/>}
   {opts.length>0&&<div className="s2a-opts">{opts.map(p=><Pic key={p.part} fid={p.file_id} alt={'Option '+p.part}/>)}</div>}</div>:<p><small>Tasveer abhi nahi bani. {x.crop_error||''}</small></p>}
  {[...x.reasons,...x.notes].length>0&&<p><small>{[...x.reasons,...x.notes].map(r=>r.text).join(' · ')}</small></p>}
  <div className="s2a-row">
   {x.solution[0]&&<button type="button" className="ch-btn" onClick={()=>setSol(v=>!v)} data-testid={'s2a-item-sol-'+x.qid}>{sol?'Solution chhupao':'Solution dekho'} ({x.solution_parts}/9 hisse)</button>}
   <button type="button" className="ch-btn" disabled={busy} onClick={()=>flag('hold',!x.hold?.on)} data-testid={'s2a-item-hold-'+x.qid}>{x.hold?.on?'Hold hatao':'Hold karo'}</button>
   {x.status==='held'&&<button type="button" className="ch-btn" disabled={busy} onClick={()=>flag('release',!x.release?.on)} data-testid={'s2a-item-release-'+x.qid}>{x.release?.on?'Wapas held':'Dekh liya, chhodo'}</button>}
  </div>
  {sol&&<div className="s2a-pics"><Pic fid={x.solution[0]} alt="Solution"/></div>}
 </article>;
}

export default function T200Gallery({s,mock,onBack}){
 const [d,setD]=useState(null),[note,setNote]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/admin/score200/${s}/mocks/${mock}`).then(setD).catch(e=>toast.error(e.message)),[s,mock]);
 useEffect(()=>{load();},[load]);
 async function decide(ok){setBusy(true);try{const r=await post(`/admin/score200/${s}/mocks/${mock}/crop-check`,{ok,note});toast.success(r.message);load();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 if(!d)return <p><Loader2 size={15} className="spin"/> Gallery khul rahi hai…</p>;
 return <div className="s2a" data-testid="s2a-gallery">
  <div className="s2a-row"><button type="button" className="ch-btn" onClick={onBack} data-testid="s2a-gallery-back"><ChevronLeft size={15}/>Sab mock</button>
   <b>Mock {String(mock).padStart(2,'0')} · {d.phase}</b><span className={'s2a-chip '+(d.crop_passed?'ok':'wait')} data-testid="s2a-gallery-crop">{d.crop_passed?'Crop check Pass':'Crop check baaki'}</span></div>
  {(d.blocked||[]).length>0&&<ul data-testid="s2a-gallery-blocked">{d.blocked.map(b=><li key={b}>{b}</li>)}</ul>}
  {d.items.map(x=><Item key={x.qid} s={s} x={x} onChange={y=>setD(v=>({...v,items:v.items.map(i=>i.qid===y.qid?y:i)}))}/>)}
  <div className="s2a-sticky"><input type="text" value={note} onChange={e=>setNote(e.target.value)} placeholder="Note (zaroori nahi)" data-testid="s2a-crop-note"/>
   <button type="button" className="ch-btn" disabled={busy} onClick={()=>decide(true)} data-testid="s2a-crop-pass">Crop check Pass</button>
   <button type="button" className="ch-btn" disabled={busy} onClick={()=>decide(false)} data-testid="s2a-crop-fail">Fail</button></div>
 </div>;
}
