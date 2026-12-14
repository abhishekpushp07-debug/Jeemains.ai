// Super Admin › High chance › a subject: Chapter gaps. Which official JEE Main syllabus units and which of your chapters have too few
// questions (a number you set, 10 at the start), and chapters with MCQs but no numerical: so you know which PDFs to upload next.
import React,{useEffect,useState} from 'react';
import {Loader2,Save} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {MCQ_ONLY,HOME_SUBJECTS} from '../../lib/examProfile';
import {HOME_EXAM} from '../../lib/exams';

const STATE={none:'Koi sawaal nahi',few:'Kam',ok:'Theek'};

function Few({d,few,onPage}){
 const [v,setV]=useState(String(few)),[busy,setBusy]=useState(false);
 useEffect(()=>{setV(String(few));},[few]);
 const n=Number(v),ok=Number.isInteger(n)&&n>=1&&n<=300&&n!==few;
 async function save(){setBusy(true);
  try{const r=await put('/admin/high-chance/'+HOME_EXAM+'/gaps',{few:n,expected_revision:d.revision});toast.success(r.message,{duration:6000});onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 return <div className="hc-gaps-few"><label htmlFor="hc-gaps-few">Kam maane: is se kam sawaal</label>
  <input id="hc-gaps-few" type="number" min="1" max="300" inputMode="numeric" value={v} onChange={e=>setV(e.target.value)} data-testid="hc-gaps-few-input"/>
  <button type="button" className="hc-sheet-get" disabled={!ok||busy} onClick={save} data-testid="hc-gaps-few-save">{busy?<Loader2 size={15} className="spin"/>:<Save size={15}/>}Save</button>
  <small>{({4:'Chaaron',3:'Teeno',2:'Dono'})[HOME_SUBJECTS.length]||'Sab'} subjects ke liye</small></div>;
}

function Units({rows,ids='hc-gaps-unit-'}){
 return <table className="hc-chapters-table hc-gaps-units"><thead><tr><th>Syllabus unit</th><th>MCQ</th>{!MCQ_ONLY&&<th>Numerical</th>}<th>Kul</th><th>Haal</th></tr></thead>
  <tbody>{rows.map(u=><tr key={u.number} className={'is-'+u.state} data-testid={ids+u.number}><td>{u.number}. {u.name}{u.chapters.length>0&&<small>{u.chapters.join(' · ')}</small>}</td>
   <td>{u.mcq}</td>{!MCQ_ONLY&&<td>{u.numerical}</td>}<td><b>{u.total}</b></td><td><span className={'hc-gap-tag is-'+u.state}>{STATE[u.state]}</span>{!MCQ_ONLY&&u.no_numerical&&<span className="hc-gap-tag is-num">Numerical nahi</span>}</td></tr>)}</tbody></table>;
}

function List({title,items,testid}){
 if(!items.length)return null;
 return <div className="hc-gaps-list" data-testid={testid}><b>{title}</b><ul>{items.map((x,i)=><li key={i}>{x}</li>)}</ul></div>;
}

function Body({g}){
 const need=g.units.filter(u=>u.state!=='ok');
 return <>
  <p className="hc-chapters-head"><span data-testid="hc-gaps-summary">{g.missing} units mein 0 sawaal · {g.few_units} units {g.few} se kam · {g.below.length} chapters {g.few} se kam{MCQ_ONLY?'':` · ${g.no_numerical.length} chapters mein numerical nahi`}</span></p>
  {need.length>0&&<Units rows={need}/>}
  <List title={`Aapke chapters, ${g.few} se kam sawaal`} items={g.below.map(c=>MCQ_ONLY?`${c.name}: ${c.total}`:`${c.name}: ${c.total} (MCQ ${c.mcq} · Numerical ${c.numerical})`)} testid="hc-gaps-below"/>
  {!MCQ_ONLY&&<List title="MCQ hain, numerical nahi" items={g.no_numerical} testid="hc-gaps-no-numerical"/>}
  <List title="Syllabus ke kisi unit se nahi mile (inki ginti upar nahi judi)" items={(g.held&&g.held.length?g.held.map(h=>`${h.name}: ${h.reason}`):g.unmatched)} testid="hc-gaps-unmatched"/>
  <details data-testid="hc-gaps-all"><summary data-testid="hc-gaps-all-toggle">Poora syllabus ({g.units.length} units)</summary><Units rows={g.units} ids="hc-gaps-all-unit-"/></details>
  <small className="hc-gaps-source">{g.source}</small>
 </>;
}

export function HcGaps({subject,d,onPage}){
 const [g,setG]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let live=true;
  api(`/admin/high-chance/${HOME_EXAM}/gaps?subject=${subject}`).then(x=>{if(live){setG(x);setError('');}}).catch(e=>{if(live)setError(e.message);});
  return()=>{live=false;};},[subject,d.revision]);
 if(error)return <p className="ch-error" role="alert" data-testid="hc-gaps-error">{error}</p>;
 if(!g)return <p className="ch-muted" data-testid="hc-gaps-loading"><Loader2 size={15} className="spin"/>Chapter gaps…</p>;
 return <section className="hc-chapters hc-gaps" data-testid="hc-gaps"><p className="hc-chapters-head"><b>Chapter gaps</b><span>kaunsi PDF agli upload karein</span></p>
  <Few d={d} few={g.few} onPage={onPage}/><Body g={g}/></section>;
}
