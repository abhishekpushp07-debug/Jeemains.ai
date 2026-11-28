import React from 'react';
import {Minus,Plus} from 'lucide-react';
import {SHORT} from '../../lib/choice';
import {TOP} from '../../lib/misfireMock';

/** One subject: how many questions (0 to 25) and, if he wants, which chapters (none ticked = every chapter). */
export function MockSubject({s,n,setN,picked,toggle}){
 const id=s.name.toLowerCase(),none=!s.open;
 return <div className={'mk-subject'+(none?' is-empty':'')} data-testid={'mock-subject-'+id}>
  <div className="mk-row">
   <div className="mk-name"><b>{SHORT[s.name]}</b><small data-testid={'mock-open-'+id}>{none?'Koi khula sawaal nahi':`${s.open} khule sawaal`}</small></div>
   <div className="mk-step" role="group" aria-label={`${SHORT[s.name]} sawaal`}>
    <button type="button" aria-label="Kam karo" disabled={none||n<=0} onClick={()=>setN(n-1)} data-testid={'mock-minus-'+id}><Minus size={16}/></button>
    <input inputMode="numeric" aria-label={`${SHORT[s.name]} ginti`} value={n} disabled={none} data-testid={'mock-count-'+id}
     onChange={e=>setN(Math.min(TOP,parseInt(e.target.value.replace(/\D/g,''),10)||0))}/>
    <button type="button" aria-label="Badhao" disabled={none||n>=TOP} onClick={()=>setN(n+1)} data-testid={'mock-plus-'+id}><Plus size={16}/></button>
   </div>
  </div>
  {n>0&&s.chapters.length>0&&<div className="mk-chapters" role="group" aria-label={`${SHORT[s.name]} chapters`}>
   <span className="mk-hint" data-testid={'mock-chapter-hint-'+id}>{picked.length?`${picked.length} chapter chune`:'Saare chapter'}</span>
   {s.chapters.map((c,i)=><button type="button" key={c.name} aria-pressed={picked.includes(c.name)} className={'mf-chip'+(picked.includes(c.name)?' is-on':'')}
    onClick={()=>toggle(c.name)} data-testid={`mock-chapter-${id}-${i}`}>{c.name} <small>{c.count}</small></button>)}
  </div>}
 </div>;
}
