// Matched › Exams › one exam's own cards (Phase 3): find a card, see its places, join its other-language copy ("Ek sawaal, do bhasha").
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Search,X} from 'lucide-react';
import {api} from '../../../lib/api';
import YaadCardJoin from './YaadCardJoin';

function Card({id,onClose,onChanged}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/admin/matched/yaad/cards/${id}/brief`).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[id]);
 useEffect(()=>{setD(null);load();},[load]);
 if(!d)return <p className="ch-muted" data-testid="exam-card-loading">{error||<><Loader2 size={14} className="spin"/>Card khul raha hai…</>}</p>;
 return <div className="yc-view" data-testid="exam-card-view">
  <div className="mt-row"><b data-testid="exam-card-id">{d.id}</b><button type="button" onClick={onClose} aria-label="Band karo" data-testid="exam-card-close"><X size={14}/></button></div>
  <p className="ch-muted" data-testid="exam-card-facts">{d.facts.subject} · Answer {d.facts.answer.join(', ')||'—'}</p>
  <p className="yc-text">{d.text}</p>
  <h4 className="yc-h">Kahan-kahan hai ({d.locations.length})</h4>
  <ul className="yc-locs" data-testid="exam-card-locations">{d.locations.map((l,i)=><li key={i}>{l.section} · {l.label}</li>)}</ul>
  <YaadCardJoin yid={d.id} onChanged={()=>{load();onChanged();}}/>
 </div>;
}

const Row=({r,onOpen})=><button type="button" className="yc-item" onClick={()=>onOpen(r.id)} data-testid={'exam-card-row-'+r.id}>
 <span className="yc-item-top"><b>{r.subject}</b> · {r.gone?'ab kahin nahi':`${r.places} jagah · ${r.sections.join(', ')}`}</span><span className="yc-item-text">{r.text||'(sirf picture)'}</span></button>;

export default function ExamCards({exam,stamp,onChanged}){
 const [q,setQ]=useState(''),[page,setPage]=useState(1),[d,setD]=useState(null),[open,setOpen]=useState(''),[error,setError]=useState('');
 const load=useCallback(()=>api(`/admin/matched/exams/${exam}/cards?q=${encodeURIComponent(q.trim())}&page=${page}`).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[exam,q,page]);
 useEffect(()=>{const t=setTimeout(load,250);return ()=>clearTimeout(t);},[load,stamp]);
 const changed=()=>{load();onChanged();};
 return <div className="ex-cards" data-testid={`exam-${exam}-card-list`}>
  <label className="yc-search"><Search size={14}/><input value={q} maxLength={80} onChange={e=>{setQ(e.target.value);setPage(1);}} placeholder="Shabd ya card id" data-testid={`exam-${exam}-card-search`}/></label>
  {!d?<p className="ch-muted">{error||<><Loader2 size={14} className="spin"/>Card load ho rahe hain…</>}</p>:<>
   <p className="ch-muted" data-testid={`exam-${exam}-card-total`}>{d.total} card</p>
   <ul className="yc-list">{d.rows.map(r=><li key={r.id}>{open===r.id?<Card id={r.id} onClose={()=>setOpen('')} onChanged={changed}/>:<Row r={r} onOpen={setOpen}/>}</li>)}</ul>
   {d.pages>1&&<div className="mt-row"><button type="button" disabled={page<=1} onClick={()=>setPage(page-1)} data-testid={`exam-${exam}-card-prev`}>Pichhe</button>
    <span className="ch-muted">{page}/{d.pages}</span><button type="button" disabled={page>=d.pages} onClick={()=>setPage(page+1)} data-testid={`exam-${exam}-card-next`}>Aage</button></div>}
  </>}
 </div>;
}
