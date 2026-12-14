// Matched › Cards: one card per AITS question. Filters, then the card: where every value came from, the owner's edit, A beside B, AI read, pairs, history.
import {nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Download,Loader2,Search} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {LevelChip} from '../../../components/LevelChip';
import CardPanel from './CardPanel';
import {HOME_SUBJECTS} from '../../../lib/examProfile';

const SUBJECTS=['',...HOME_SUBJECTS];
const LEVELS=[['','Sab level'],['easy','Easy'],['medium','Medium'],['hard','Hard'],['extremely_hard','Extremely hard'],['pending','Score baaki']];
const STATES=[['','Sab'],['attached','Website se jude'],['waiting','Paper ka intezaar'],['review','Lock par ruke'],['held','Sawaal badla, card ruka'],['done','AI ne padhe'],['failed','AI nahi padh saka']];

function Filters({f,set}){
 return <div className="mt-filters" data-testid="matched-card-filters">
  <select value={f.mock} onChange={e=>set('mock',e.target.value)} data-testid="matched-filter-mock"><option value="">Sab mocks</option>{Array.from({length:50},(_,i)=><option key={i} value={i+1}>Mock {i+1}</option>)}</select>
  <select value={f.subject} onChange={e=>set('subject',e.target.value)} data-testid="matched-filter-subject">{SUBJECTS.map(s=><option key={s} value={s}>{s||'Sab subjects'}</option>)}</select>
  <select value={f.level} onChange={e=>set('level',e.target.value)} data-testid="matched-filter-level">{LEVELS.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select>
  <select value={f.state} onChange={e=>set('state',e.target.value)} data-testid="matched-filter-state">{STATES.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select>
  <label className="mt-search"><Search size={15}/><input value={f.q} onChange={e=>set('q',e.target.value)} placeholder={nl("AITS ID, chapter, topic")} data-testid="matched-filter-search"/></label>
  <label className="mt-check"><input type="checkbox" checked={f.flag==='two_chapters'} onChange={e=>set('flag',e.target.checked?'two_chapters':'')} data-testid="matched-filter-two-chapters"/>Do Excel, alag chapter</label>
 </div>;
}

export default function MatchedCards(){
 const [f,setF]=useState({mock:'',subject:'',level:'',state:'',q:'',flag:''}),[page,setPage]=useState(1),[d,setD]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null);
 const set=(k,v)=>{setF(x=>({...x,[k]:v}));setPage(1);};
 const query=()=>new URLSearchParams(Object.fromEntries(Object.entries(f).filter(([,v])=>v)));
 const sheet=()=>downloadFile('/admin/matched/cards.csv?'+query(),'Matched_cards_4_level.csv').catch(()=>toast.error('Sheet nahi bani. Dobara dabaiye.'));
 useEffect(()=>{
  const t=setTimeout(()=>{const p=new URLSearchParams({...Object.fromEntries(Object.entries(f).filter(([,v])=>v)),page});api('/admin/matched/cards?'+p).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message));},250);
  return()=>clearTimeout(t);
 },[f,page]);
 return <div data-testid="matched-cards"><Filters f={f} set={set}/><ErrorBox error={error}/>
  {!d?<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>:<>
   <div className="mt-row"><p className="ch-muted" data-testid="matched-cards-total">{d.total} cards</p>
    <button type="button" className="ch-btn ghost" onClick={sheet} disabled={!d.total} data-testid="matched-cards-export"><Download size={15} aria-hidden="true"/>Sheet (CSV) utaaro</button></div>
   <div className="mt-scroll"><table className="mt-table mt-click"><thead><tr><th>{nl("AITS ID")}</th><th>Subject</th><th>Chapter · topic</th><th>Difficulty</th><th>Level</th><th>Website</th><th>AI</th></tr></thead>
    <tbody>{d.items.map(c=><tr key={c.key} onClick={()=>setOpen(c.key)} data-testid={'matched-card-row-'+c.key}>
     <td>{nl(c.aits_id)}</td><td>{c.brief?.subject||'—'}</td><td>{c.family?.family||c.brief?.path1_chapter||'—'} · {c.brief?.path1_topic||''}</td>
     <td>{c.brief?.difficulty??'—'}</td><td data-testid={'matched-card-level-'+c.key}>{c.brief?.level?<LevelChip level={c.brief.level} name={c.brief.band}/>:'Score baaki'}{c.brief?.level&&c.brief.difficulty==null?<small className="mt-excel"> B ke score se</small>:null}</td>
     <td>{c.link?.state||'waiting'}</td><td>{c.read?.state||'—'}</td></tr>)}</tbody></table></div>
   <div className="mt-row"><button type="button" className="ch-btn ghost" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid="matched-cards-prev">Pichhe</button>
    <span className="ch-muted">Page {page}</span><button type="button" className="ch-btn ghost" disabled={page*d.page_size>=d.total} onClick={()=>setPage(p=>p+1)} data-testid="matched-cards-next">Aage</button></div>
  </>}
  {open&&<CardPanel id={open} onClose={()=>setOpen(null)}/>}
 </div>;
}
