// Super Admin › "Search se students" (SEO Phase 1 · pocket 10): how many new students came from Google/Bing, and which page they
// first opened. Counts only, from what sign-up already saves; a browser may hide where it came from, so this is the minimum.
import React,{useEffect,useState} from 'react';
import {api} from '../../lib/api';

const SPANS=[7,30,90];

function Rows({items,label,testId,keyOf}){
 if(!items.length)return null;
 return <div className="seo-students-rows" data-testid={testId}><h3>{label}</h3><ul>{items.map(r=><li key={keyOf(r)} data-testid={`${testId}-${keyOf(r)}`}><span>{r.name||r.path}</span><b>{r.count}</b></li>)}</ul></div>;
}

export function SeoSearchStudents(){
 const [days,setDays]=useState(30),[d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let on=true;setD(null);api(`/admin/seo/search-students?days=${days}`,{cache:'no-store'}).then(r=>{if(on){setD(r);setError('');}}).catch(e=>{if(on)setError(e.message);});return ()=>{on=false;};},[days]);
 return <section className="admin-panel seo-students" data-testid="seo-search-students">
  <div className="seo-students-head"><h2>Search se students</h2>
   <div className="seo-students-spans" role="group" aria-label="Kitne din">{SPANS.map(n=><button key={n} type="button" className={n===days?'is-on':''} aria-pressed={n===days} onClick={()=>setDays(n)} data-testid={`seo-students-days-${n}`}>{n} din</button>)}</div></div>
  {error&&<p className="admin-note" data-testid="seo-students-error">{error}</p>}
  {!d&&!error&&<p className="admin-note" data-testid="seo-students-loading">Ginti ho rahi hai…</p>}
  {d&&<>
   <p className="seo-students-big" data-testid="seo-students-summary"><b data-testid="seo-students-count">{d.from_search}</b> naye students Google/Bing se aaye · pichhle {d.days} din ke {d.signups} sign-up ka {d.share}%</p>
   <Rows items={d.engines} label="Kahan se" testId="seo-students-engines" keyOf={r=>r.name.toLowerCase().replace(/\s+/g,'-')}/>
   <Rows items={d.landings} label="Pehla page" testId="seo-students-landings" keyOf={r=>r.name.toLowerCase().replace(/\s+/g,'-')}/>
   <Rows items={d.top_pages} label="Sabse zyada" testId="seo-students-pages" keyOf={r=>r.path.replace(/[^a-z0-9]+/gi,'-')}/>
   <p className="admin-note">Sirf ginti, koi naam ya number nahi. Kuch browser batate hi nahi ki woh kahan se aaye, isliye asli number isse zyada ho sakta hai.</p>
  </>}
 </section>;
}
