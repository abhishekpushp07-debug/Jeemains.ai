// Score 200 › Recipe aur Samples: each mock's recipe supply (exact shortages), 5 inspection papers, and every issued paper's accounting.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';

const SUB=['Physics','Chemistry','Mathematics'];

function Sample({p,i}){
 if(!p.ok)return <li data-testid={'s2a-sample-'+i}><span className="s2a-chip bad">Nahi bana</span> {(p.shortage||[]).map(z=>z.text).join(' · ')}</li>;
 const a=p.account;
 return <li data-testid={'s2a-sample-'+i}><span className={'s2a-chip '+(p.check.length?'bad':'ok')}>{p.check.length?'Niyam toota':'Niyam theek'}</span>{' '}
  <small>{a.from_reference} reference se · {a.minutes_estimate??'—'} min anumaan{a.gap!=null?` (190 se ${a.gap>0?'+':''}${a.gap})`:''} · doosre phase se {Object.values(a.borrowed||{}).reduce((x,y)=>x+y,0)} ·{' '}
   {SUB.map(s=>`${s.slice(0,4)} ${a.subjects[s].mcq}/${a.subjects[s].num}/${a.subjects[s].fig} fig, ${a.subjects[s].families} chapter`).join(' · ')}</small>
  {p.check.length>0&&<small> — {p.check.join(' · ')}</small>}
  <details><summary><small>75 sawaal</small></summary><small>{p.rows.map(r=>`${r.qid} (${r.alloc} ${r.bin}${r.credited?' fig':''})`).join(', ')}</small></details></li>;
}

function RecipeRow({s,m}){
 const [busy,setBusy]=useState(false),[res,setRes]=useState(null);
 async function make(){setBusy(true);try{setRes(await post(`/admin/score200/${s}/mocks/${m.mock}/samples`));}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 async function show(){try{setRes(await api(`/admin/score200/${s}/mocks/${m.mock}/samples`));}catch(e){toast.error(e.message);}}
 return <div className="s2a-card" data-testid={'s2a-recipe-'+m.mock}>
  <h3>Mock {String(m.mock).padStart(2,'0')} ki recipe<span className={'s2a-chip '+(m.shortage.length?'bad':'ok')}>{m.shortage.length?'Kami hai':'Ban sakta hai'}</span></h3>
  <small>{m.phase} · {m.status} · {m.issued} paper diye · sample {m.samples_ok}/5 theek</small>
  {m.shortage.length>0&&<ul>{m.shortage.map(z=><li key={z.text}>{z.text}</li>)}</ul>}
  <div className="s2a-row"><button type="button" className="ch-btn" disabled={busy} onClick={make} data-testid={'s2a-recipe-samples-'+m.mock}>{busy&&<Loader2 size={14} className="spin"/>}5 sample banao</button>
   {m.samples_at&&<button type="button" className="ch-btn" onClick={show}>Pichhle sample</button>}</div>
  {res&&<ol>{(res.papers||[]).map((p,i)=><Sample key={i} p={p} i={i}/>)}{!(res.papers||[]).length&&<li>{(res.shortage||[]).map(z=>z.text).join(' · ')||'Koi sample nahi.'}</li>}</ol>}
 </div>;
}

function Issued({s}){
 const [d,setD]=useState(null);
 useEffect(()=>{api(`/admin/score200/${s}/issued`).then(setD).catch(()=>{});},[s]);
 if(!d)return null;
 return <div className="s2a-card" data-testid="s2a-issued"><h3>Diye gaye paper ({d.total})</h3>
  <table className="s2a-table"><thead><tr><th>Kab</th><th>Recipe</th><th>#</th><th>Naye</th><th>Min</th><th>Jaanch</th></tr></thead>
   <tbody>{d.items.map(x=><tr key={x.paper_id}><td>{new Date(x.at*1000).toLocaleString('en-IN')}</td><td>Mock {x.mock}</td><td>{x.number}</td><td>{x.account.new}/75</td><td>{x.account.minutes_estimate??'—'}</td><td>{x.check.length?x.check.join(' · '):'Theek'}</td></tr>)}</tbody></table>
  {d.refusals.length>0&&<><h3>Mana kiye gaye</h3><ul>{d.refusals.map((r,i)=><li key={i}><small>{new Date(r.at*1000).toLocaleString('en-IN')} · Mock {r.mock}: {(r.shortage||[]).map(z=>z.text).join(' · ')}</small></li>)}</ul></>}
 </div>;
}

export default function T200Recipes({s}){
 const [d,setD]=useState(null);
 const load=useCallback(()=>api(`/admin/score200/${s}/recipes`).then(setD).catch(e=>toast.error(e.message)),[s]);
 useEffect(()=>{load();},[load]);
 if(!d)return <p><Loader2 size={15} className="spin"/> Recipe aa rahi hain…</p>;
 return <div className="s2a" data-testid="s2a-recipes">
  <p className="ch-muted">Pool: {d.pool} sawaal (sirf crop check Pass mock ke). Har paper: recipe ke chapter × level khaane, 20 MCQ + 5 numerical, 8 credited figure, ek route se ek sawaal, pehle na dekhe sawaal pehle. Niyam na bane to paper nahi diya jaata, kaaran likha jaata hai.</p>
  <div className="s2a-grid">{d.mocks.map(m=><RecipeRow key={m.mock} s={s} m={m}/>)}</div>
  <Issued s={s}/>
 </div>;
}
