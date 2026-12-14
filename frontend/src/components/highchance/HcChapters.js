// Super Admin › High chance › a subject: the chapters card (each chapter's MCQ and numerical count, "Chapter nahi diya", names that look
// alike: only a warning, nothing is renamed) and the tags sheet download (every listed question with its id).
import React,{useEffect,useState} from 'react';
import {AlertTriangle,Download,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../lib/api';

import {HOME_EXAM} from '../../lib/exams';
import {MCQ_ONLY} from '../../lib/examProfile';
export function HcSheetDownload({subject}){
 const [busy,setBusy]=useState(false);
 async function go(){setBusy(true);
  try{await downloadFile(`/admin/high-chance/${HOME_EXAM}/${subject}/tags-sheet`,`High_chance_${subject==='Mathematics'?'Maths':subject}_tags.xlsx`);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 return <button type="button" className="hc-sheet-get" disabled={busy} onClick={go} data-testid="hc-admin-tags-download">{busy?<Loader2 size={15} className="spin"/>:<Download size={15}/>}Sheet download (id ke saath)</button>;
}

function Similar({pairs}){
 return <div className="hc-chapters-similar" data-testid="hc-chapters-similar"><p><AlertTriangle size={15} aria-hidden="true"/><b>Milte-julte naam</b> · khud nahi badlenge; ek karna ho to tags sheet mein dono jagah ek hi naam likhiye.</p>
  <ul>{pairs.map(([a,b],i)=><li key={a+b} data-testid={'hc-chapters-similar-'+i}>"{a}" · "{b}"</li>)}</ul></div>;
}

function Table({rows}){
 return <table className="hc-chapters-table"><thead><tr><th>Chapter</th><th>MCQ</th>{!MCQ_ONLY&&<th>Numerical</th>}<th>Kul</th></tr></thead>
  <tbody>{rows.map((c,i)=><tr key={c.key} data-testid={'hc-chapters-row-'+i}><td>{c.name}{c.spellings.length>1&&<small>{c.spellings.length} tarah se likha: {c.spellings.join(' / ')}</small>}</td>
   <td>{c.mcq}</td>{!MCQ_ONLY&&<td>{c.numerical}</td>}<td><b>{c.total}</b></td></tr>)}</tbody></table>;
}

export function HcChapters({subject,revision}){
 const [c,setC]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let live=true;
  api(`/admin/high-chance/${HOME_EXAM}/chapters?subject=${subject}`).then(x=>{if(live){setC(x);setError('');}}).catch(e=>{if(live)setError(e.message);});
  return()=>{live=false;};},[subject,revision]);
 if(error)return <p className="ch-error" role="alert" data-testid="hc-chapters-error">{error}</p>;
 if(!c)return <p className="ch-muted" data-testid="hc-chapters-loading"><Loader2 size={15} className="spin"/>Chapters…</p>;
 return <section className="hc-chapters" data-testid="hc-chapters">
  <p className="hc-chapters-head"><b>Chapters</b><span data-testid="hc-chapters-summary">{c.chapters.length} chapters · {c.total} sawaal{c.from_pdf?` · ${c.from_pdf} ka chapter PDF ke naam se`:''}</span></p>
  {c.none.total>0&&<p className="hc-chapters-none" data-testid="hc-chapters-none">{c.none_name}: <b>{c.none.total}</b> sawaal{MCQ_ONLY?'':` (MCQ ${c.none.mcq} · Numerical ${c.none.numerical})`}. Tags sheet se chapter dijiye; tab tak yeh chapter-wise mein nahi aayenge.</p>}
  {c.similar.length>0&&<Similar pairs={c.similar}/>}
  {c.chapters.length>0&&<details data-testid="hc-chapters-list"><summary data-testid="hc-chapters-toggle">Har chapter ki ginti</summary><Table rows={c.chapters}/></details>}
 </section>;
}
