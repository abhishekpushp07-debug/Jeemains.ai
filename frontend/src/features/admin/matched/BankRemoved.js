// Matched › Poora database › "Hataye hue": every match, whole question and whole paper taken off the students' page and not put
// back yet, newest first, each with "Wapas lo" (the same doors the shift screen uses).
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {ArrowLeft,Loader2,Undo2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {shiftName} from '../../../lib/matched';

const when=t=>t?new Date(t>1e12?t:t*1000).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'';
const KIND={memory:'Memory',nta:'Asli (NTA)'};
const key=m=>m.real+'-'+(m.whole_question?'all':m.card);

function Paper({p,undo,busy}){
 return <li className="bank-q" data-testid={'bank-removed-paper-'+p.set_id}>
  <div className="bank-main"><b>{p.title}</b>{p.shift_id&&<small> · {shiftName(p.shift_id)}</small>}{KIND[p.origin]&&<small> · {KIND[p.origin]}</small>}
   <small className="bank-more"> · poora paper hataya {when(p.at)}</small></div>
  <button type="button" disabled={busy} onClick={()=>undo(`/admin/matched/bank/${p.set_id}/hide`,{on:false})} data-testid={'bank-removed-paper-undo-'+p.set_id}><Undo2 size={14}/>Wapas lo</button>
 </li>;
}

function Match({m,undo,busy}){
 return <li className="bank-q" data-testid={'bank-removed-match-'+key(m)}>
  <span className="bank-no">Q{m.number??'?'}</span>
  <div className="bank-main"><small className="bank-more">{m.title}{m.subject?' · '+m.subject:''}</small><br/>
   {m.whole_question?<b>Is sawaal ke saare match</b>:<><b>{m.grade||'Match'}</b> · {m.sources[0]||m.card}{m.text&&<small className="bank-more"> · {m.text}</small>}</>}
   <small className="bank-more"> · hataya {when(m.at)}</small></div>
  <button type="button" disabled={busy} onClick={()=>undo(`/admin/matched/bank/${m.set_id}/remove`,{real:m.real,card:m.card,on:false})} data-testid={'bank-removed-undo-'+key(m)}><Undo2 size={14}/>Wapas lo</button>
 </li>;
}

export default function BankRemoved({back}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api('/admin/matched/bank-removed').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 const undo=async(url,body)=>{setBusy(true);try{const r=await post(url,body);toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 const head=<button type="button" className="mt-back" onClick={back} data-testid="bank-removed-back"><ArrowLeft size={14}/>{nl("Saari shifts")}</button>;
 if(error&&!d)return <section>{head}<ErrorBox error={error} retry={load}/></section>;
 if(!d)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 const c=d.counts;
 return <section data-testid="bank-removed-log">{head}<h2 className="ch-h2">Hataye hue</h2>
  <p className="ch-muted" data-testid="bank-removed-counts">{c.papers} poore paper · {c.questions} poore sawaal · {c.matches} match</p>
  <p className="ch-muted" style={{fontSize:13}}>{nl('"Wapas lo": "Naya Matched students ko" On ho to apne aap students tak jayega, warna us shift ke agle Publish par.')}</p>
  {!d.papers.length&&!d.matches.length&&<p className="ch-muted" data-testid="bank-removed-empty">Abhi kuch bhi hataya hua nahi hai.</p>}
  {d.papers.length>0&&<><h3 className="bank-removed-h">Poore paper</h3>
   <ul className="bank-rows" data-testid="bank-removed-papers">{d.papers.map(p=><Paper key={p.set_id} p={p} undo={undo} busy={busy}/>)}</ul></>}
  {d.matches.length>0&&<><h3 className="bank-removed-h">Match aur sawaal</h3>
   <ul className="bank-rows" data-testid="bank-removed-matches">{d.matches.map(m=><Match key={key(m)} m={m} undo={undo} busy={busy}/>)}</ul></>}
 </section>;
}
