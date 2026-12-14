// Matched › Yaad › one card (Phase 3): "Ek sawaal, do bhasha" — join its Hindi/English copy (or the same question written twice) into this card; "Alag karo" undoes.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Link2,Unlink} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';

const YID=/^Y[0-9a-f]{20}$/;

function Copy({x,onSplit,busy}){
 return <li data-testid={'yaad-join-copy-'+x.id}><span><b>{x.name}</b> · {x.id}</span><span className="ch-muted">{x.text||'—'}</span>
  <button type="button" disabled={busy} onClick={()=>onSplit(x.id)} data-testid={'yaad-join-split-'+x.id}><Unlink size={14}/>Alag karo</button></li>;
}

function Form({d,yid,done}){
 const [other,setOther]=useState(''),[kind,setKind]=useState('language'),[peek,setPeek]=useState(null),[busy,setBusy]=useState(false);
 const id=other.trim();
 const look=async()=>{setBusy(true);try{setPeek(await api(`/admin/matched/yaad/cards/${id}/brief`));}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 const join=async()=>{setBusy(true);try{const r=await post(`/admin/matched/yaad/cards/${yid}/join`,{other:id,kind});toast.success(r.message);setOther('');setPeek(null);done(r);}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <div className="yj-form" data-testid="yaad-join-form">
  <label className="yj-field">Doosre card ki Yaad id<input value={other} maxLength={21} onChange={e=>{setOther(e.target.value);setPeek(null);}} placeholder="Y…" data-testid="yaad-join-other"/></label>
  <label className="yj-field">Kaisa jod<select value={kind} onChange={e=>setKind(e.target.value)} data-testid="yaad-join-kind">{Object.entries(d.kinds).map(([k,n])=><option key={k} value={k}>{n}</option>)}</select></label>
  {!peek?<button type="button" disabled={busy||!YID.test(id)} onClick={look} data-testid="yaad-join-look">{busy?<Loader2 size={14} className="spin"/>:<Link2 size={14}/>}Pehle dekho</button>
  :<div className="yj-peek" data-testid="yaad-join-peek"><p className="ch-muted">{peek.facts.subject} · Answer {peek.facts.answer.join(', ')||'—'} · {peek.locations.length} jagah</p><p className="yc-text">{peek.text}</p>
   <span className="mt-row"><button type="button" className="ch-btn" disabled={busy} onClick={join} data-testid="yaad-join-yes">Haan, is card mein jodo</button>
    <button type="button" onClick={()=>setPeek(null)} data-testid="yaad-join-no">Nahi</button></span></div>}
 </div>;
}

export default function YaadCardJoin({yid,onChanged}){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const load=useCallback(()=>api(`/admin/matched/yaad/cards/${yid}/joins`).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[yid]);
 useEffect(()=>{load();},[load]);
 const after=r=>{setD(r);onChanged&&onChanged();};
 const split=async(card,other)=>{setBusy(true);try{const r=await post(`/admin/matched/yaad/cards/${card}/unjoin`,{other});toast.success(r.message);await load();onChanged&&onChanged();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(!d)return <p className="ch-muted" data-testid="yaad-join-loading">{error||<><Loader2 size={14} className="spin"/>Jod load ho rahe hain…</>}</p>;
 return <div className="yj" data-testid="yaad-join">
  <h4 className="yc-h">Ek sawaal, do bhasha</h4>
  {d.into?<p className="mt-row" data-testid="yaad-join-into"><span>Ye card <b>{d.into.id}</b> ki {d.into.name.toLowerCase()} hai; iski jagahein wahan hain.</span>
   <button type="button" disabled={busy} onClick={()=>split(d.into.id,yid)} data-testid="yaad-join-into-split"><Unlink size={14}/>Alag karo</button></p>
  :<>{d.copies.length>0&&<ul className="yj-copies" data-testid="yaad-join-copies">{d.copies.map(x=><Copy key={x.id} x={x} busy={busy} onSplit={o=>split(yid,o)}/>)}</ul>}
   <Form d={d} yid={yid} done={after}/></>}
 </div>;
}
