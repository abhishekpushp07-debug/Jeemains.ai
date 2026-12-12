// Matched › Real papers: the 2027 Jan Attempt papers Matched took in by itself. One line says where the AI stands; what stopped is named, with "Dobara".
import {nl} from '../../../lib/examProfile';
import React,{useState} from 'react';
import {RotateCcw} from 'lucide-react';
import {toast} from 'sonner';
import {post,put} from '../../../lib/api';

const STATE={live:'Live',scheduled:'Scheduled',unlive:'Off',ended:'Khatam',paused:'Ruka',gone:'Website se hata'};
const GONE={deleted:'Paper website se delete hua.',library:'Paper Library mein gaya.',withdrawn:'Paper wapas liya gaya.',draft:'Paper abhi Fix mein hai. Dobara Live ya Off hote hi yahan ginti mein wapas aata hai.'};
const WHERE={subject:'subject nahi mila. Paper ke Fix mein subject bhariye.',queued:'padhne par ruka',read:'shortlist par ruka',shortlisted:'gehri jaanch par ruka'};

function note(p){
 if(p.site.gone)return (GONE[p.site.why]||'Paper website par nahi hai.')+' Iske padhe hue sawaal aur jodiyan rakhi hain; ginti mein nahi.';
 if(!p.on)return 'Aapne ise count se hataya hai. AI iske bache sawaal nahi padhta.';
 if(!p.counted)return nl(`Is shift ki ginti "${p.stand_in}" se ho rahi hai. Iske bache sawaal AI abhi nahi padhta.`);
 if(p.why==='switch')return 'AI ka switch band hai: Settings › "AI apne aap padhe".';
 return p.why;
}

function Stops({p,refresh}){
 const [busy,setBusy]=useState(false),more=p.work.stopped-p.stopped.length;
 const again=async()=>{setBusy(true);try{const r=await post(`/admin/matched/papers/${p.set_id}/retry`);toast.success(`${r.queued} sawaal dobara line mein`);refresh();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <div className="mt-stops" data-testid={'matched-auto-stops-'+p.set_id}>
  <ul>{p.stopped.map(s=><li key={s.id}>Q{s.number}: {WHERE[s.where]||s.where}</li>)}{more>0&&<li>aur {more} sawaal</li>}</ul>
  {p.work.failed>0&&<button type="button" className="ch-btn ghost" disabled={busy} onClick={again} data-testid={'matched-auto-retry-'+p.set_id}><RotateCcw size={15}/>Dobara</button>}
 </div>;
}

export function AutoRow({p,refresh,Detail}){
 const [open,setOpen]=useState(false),w=p.work,say=note(p);
 const toggle=async()=>{try{await put('/admin/matched/papers/'+p.set_id,{on:!p.on});refresh();}catch(e){toast.error(e.message);}};
 return <li className="ch-card" data-testid={'matched-auto-'+p.set_id}>
  <div className="mt-row"><b>{p.title}</b>
   <span className="mt-badge s-stored">{p.origin==='nta'?'NTA':'Memory-based'}</span>
   <span className={'mt-badge'+(p.site.gone?' s-failed':'')} data-testid={'matched-auto-state-'+p.set_id}>{STATE[p.site.state]||p.site.state}</span>
   {p.counted&&<span className="mt-badge s-ready" data-testid={'matched-auto-counted-'+p.set_id}>Ginti isi se</span>}
   <button type="button" onClick={toggle} data-testid={'matched-auto-toggle-'+p.set_id}>{p.on?'Count se hatao':'Count mein lao'}</button>
   <button type="button" onClick={()=>setOpen(v=>!v)} data-testid={'matched-auto-open-'+p.set_id}>{open?'Band':'Sawaal dekho'}</button></div>
  <p className="mt-auto-line" data-testid={'matched-auto-line-'+p.set_id}>Padhe <b>{w.read} / {w.total}</b> · shortlist <b>{w.shortlisted}</b> · jaanch <b>{w.checked}</b> · ruke <b>{w.stopped}</b> · jodiyan <b>{p.pairs}</b>{p.busy?' · AI padh raha hai…':p.counted&&w.waiting>0&&!p.why?' · AI ki line mein':''}</p>
  {say&&<p className="mt-say" data-testid={'matched-auto-note-'+p.set_id}>{say}</p>}
  {p.stopped.length>0&&<Stops p={p} refresh={refresh}/>}
  {open&&<Detail id={p.set_id}/>}
 </li>;
}
