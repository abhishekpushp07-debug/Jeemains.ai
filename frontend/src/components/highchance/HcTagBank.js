// Super Admin › High chance, one subject: the owner's Tag Bank (.xlsx) on the questions cut with their printed label. Dry run, then "Lagao".
// When the labels are in more than one book, the owner picks the book first; only that book's questions change.
import React,{useRef,useState} from 'react';
import {BookOpen,Loader2,Tags} from 'lucide-react';
import {toast} from 'sonner';
import {api} from '../../lib/api';
import {HOME_EXAM} from '../../lib/exams';

const LV={easy:'Easy',medium:'Medium',hard:'Hard',extremely_hard:'Extremely hard',none:'Score nahi'};

function Dry({r}){
 return <><p data-testid="hc-tagbank-dry-message">{r.books.length===1?`${r.books[0].title}: `:''}{r.message}</p>
  <small data-testid="hc-tagbank-dry-levels">{Object.entries(r.levels).filter(([,n])=>n).map(([k,n])=>`${LV[k]} ${n}`).join(' · ')}</small>
  {r.conflicts.length>0&&<small data-testid="hc-tagbank-dry-conflicts">Kitaab ka chapter rahega: {r.conflicts.map(c=>`${c.label} (${c.book}; bank: ${c.bank})`).join(', ')}</small>}
  {r.no_chapter.length>0&&<small data-testid="hc-tagbank-dry-empty">Chapter ab bhi nahi: {r.no_chapter.join(', ')}</small>}
  {r.format_mismatch.length>0&&<small className="ch-error" data-testid="hc-tagbank-dry-format">Answer format alag: {r.format_mismatch.join(', ')}</small>}</>;
}

function Books({r,busy,pick}){
 return <span className="hc-admin-actions" data-testid="hc-tagbank-books">{r.books.map(b=><button key={b.id} type="button" className="hc-icon" disabled={busy} onClick={()=>pick(b.id)}
  data-testid={'hc-tagbank-book-'+b.id}><BookOpen size={14}/>{b.title} · {b.matched} label</button>)}</span>;
}

export function HcTagBank({d,subject,onPage}){
 const ref=useRef(null),[busy,setBusy]=useState(false),[dry,setDry]=useState(null);
 async function send(f,apply,book=''){if(!f)return;setBusy(true);const form=new FormData();form.append('file',f);
  try{const r=await api(`/admin/high-chance/${HOME_EXAM}/${subject}/tag-bank?revision=${d.revision}${apply?'':'&dry=true'}${book?`&book=${encodeURIComponent(book)}`:''}`,{method:'POST',body:form});
   if(apply){toast.success(r.message);setDry(null);onPage(r);}else setDry({file:f,r,book});}
  catch(e){toast.error(e.message,{duration:15000});setDry(null);}finally{setBusy(false);if(ref.current)ref.current.value='';}}
 const many=dry&&dry.r.books.length>1;
 return <div data-testid="hc-tagbank"><div className="hc-admin-files"><label>Tag Bank (.xlsx): PHY-001 jaise label se chapter, topic aur difficulty<input ref={ref} type="file" accept=".xlsx" disabled={busy} onChange={e=>send(e.target.files?.[0],false)} data-testid="hc-tagbank-file"/></label>
  {busy?<Loader2 size={16} className="spin"/>:<Tags size={16} aria-hidden="true"/>}<small className="ch-muted">Sirf machine se kaate sawaal (label wale). Kitaab ka chhapa chapter nahi badalta; pehle dry run.</small></div>
  {dry&&<div className="hc-admin-dry" data-testid="hc-tagbank-dry">{many?<p data-testid="hc-tagbank-dry-message">{dry.r.message}</p>:<Dry r={dry.r}/>}
   {many&&<Books r={dry.r} busy={busy} pick={id=>send(dry.file,false,id)}/>}
   <span className="hc-admin-actions">{!many&&dry.r.matched>0&&<button type="button" disabled={busy} onClick={()=>send(dry.file,true,dry.book)} data-testid="hc-tagbank-apply">Lagao</button>}<button type="button" disabled={busy} onClick={()=>setDry(null)} data-testid="hc-tagbank-cancel">Chhodo</button></span></div>}
 </div>;
}
