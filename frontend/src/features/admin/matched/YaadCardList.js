// Matched › Yaad › Card dekho: one page of cards (section, full / still to fill, words or a Yaad id); a card opens in place.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Search} from 'lucide-react';
import {api} from '../../../lib/api';
import {MISSING,AI} from './yaadSay';
import YaadCardView from './YaadCardView';
import {HOME_SUBJECTS,SERIES_SECTION} from '../../../lib/examProfile';

const SECTIONS=[SERIES_SECTION,'PYQ','High Chance','Chapter-wise','Bloodline','Wing Fire','Mocks'];

function Item({r,open,onOpen}){
 return <li><button type="button" className={'yc-item'+(open?' is-open':'')} onClick={()=>onOpen(open?null:r.id)} data-testid={'yaad-card-row-'+r.id}>
  <span className="yc-item-top"><b>{r.subject}</b> · {r.sections.join(', ')} · <span className={r.state==='full'?'yc-ok':'yc-todo'}>{r.state==='full'?'poora':r.state?'baaki: '+r.missing.map(m=>MISSING[m]||m).join(', '):'bana nahi'}</span>{r.ai?` · AI: ${AI[r.ai]||r.ai}`:''}{r.review===true?' · theek':r.review===false?' · galat':''}</span>
  <span className="yc-item-text">{r.chapter?`${r.chapter} — `:''}{r.text||'(sirf picture)'}</span></button></li>;
}

export default function YaadCardList({stamp}){
 const [f,setF]=useState({section:'',state:'',q:'',only:'',subject:'',level:''}),[page,setPage]=useState(1),[d,setD]=useState(null),[open,setOpen]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>{const p=new URLSearchParams({...f,page:String(page)});api('/admin/matched/yaad/cards/list?'+p).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message));},[f,page]);
 useEffect(()=>{load();},[load,stamp]);
 const set=(k,v)=>{setPage(1);setF(x=>({...x,[k]:v}));};
 return <div className="yc-browse" data-testid="yaad-card-list">
  <h3 className="ch-h2" style={{fontSize:15}}>Card dekho</h3>
  <div className="yc-filters">
   <select value={f.subject} onChange={e=>set('subject',e.target.value)} data-testid="yaad-card-filter-subject" aria-label="Subject"><option value="">Saare subjects</option>{HOME_SUBJECTS.map(s=><option key={s} value={s}>{s}</option>)}</select>
   <select value={f.level} onChange={e=>set('level',e.target.value)} data-testid="yaad-card-filter-level" aria-label="Level"><option value="">Saare levels</option>{[['easy','Easy'],['medium','Medium'],['hard','Hard'],['extremely_hard','Extremely hard']].map(([k,l])=><option key={k} value={k}>{l}</option>)}</select>
   <select value={f.section} onChange={e=>set('section',e.target.value)} data-testid="yaad-card-filter-section" aria-label="Section"><option value="">Saare sections</option>{SECTIONS.map(s=><option key={s} value={s}>{s}</option>)}</select>
   <select value={f.state} onChange={e=>set('state',e.target.value)} data-testid="yaad-card-filter-state" aria-label="Haalat"><option value="">Saare</option><option value="full">Poore</option><option value="needs_ai">Khaane baaki</option></select>
   <select value={f.only} onChange={e=>set('only',e.target.value)} data-testid="yaad-card-filter-only" aria-label="Padhai"><option value="">Har card</option><option value="sample">Namoona</option><option value="done">AI ne padhe</option><option value="failed">Nahi padh saka</option><option value="held">Picture nahi mili</option></select>
   <label className="yc-search"><Search size={14}/><input value={f.q} onChange={e=>set('q',e.target.value)} placeholder="Shabd ya Yaad id" data-testid="yaad-card-search"/></label>
  </div>
  {error&&<p className="mt-note" data-testid="yaad-card-list-error">{error}</p>}
  {!d?<p className="ch-muted"><Loader2 size={14} className="spin"/>Load ho raha hai…</p>:<>
   <p className="ch-muted" data-testid="yaad-card-list-total">{d.total} card · page {d.page}/{d.pages}</p>
   <ul className="yc-list">{d.items.map(r=><React.Fragment key={r.id}><Item r={r} open={open===r.id} onOpen={setOpen}/>{open===r.id&&<li><YaadCardView id={r.id} onClose={()=>setOpen(null)} onChanged={load}/></li>}</React.Fragment>)}</ul>
   {d.pages>1&&<div className="mt-row"><button type="button" disabled={page<=1} onClick={()=>setPage(page-1)} data-testid="yaad-card-prev">Pichhla</button>
    <button type="button" disabled={page>=d.pages} onClick={()=>setPage(page+1)} data-testid="yaad-card-next">Agla</button></div>}
  </>}
 </div>;
}
