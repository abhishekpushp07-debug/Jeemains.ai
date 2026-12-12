// Matched › Real papers: the 2027 Jan Attempt papers come in by themselves (MatchedAuto). 2025 / 2026 PYQs are our database (matched
// against), never real papers; a 2027+ PYQ paper can still be added by hand. AI reads each question once; the owner passes or removes each pair.
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,RotateCcw} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {AutoRow} from './MatchedAuto';
import {MatchedTrial} from './MatchedTrial';
import {HAS_SHIFTS,PROFILE} from '../../../lib/examProfile';

const GRADES=['A','B','C1','C2','D','E'];
const NAME={A:'Same question',B:'Twin',C1:'Mirror',C2:'Close variant',D:'Same concept',E:'Not a match'};

function Pair({p,done}){
 const act=async(status,owner_grade=p.owner_grade)=>{try{await put('/admin/matched/pairs/'+p.id,{status,owner_grade:owner_grade||null,expected_revision:p.revision});done();}catch(e){toast.error(e.message);done();}};
 return <li className="mt-pair" data-testid={'matched-pair-'+p.id}><b>{p.card}</b> <span className={'mt-badge g-'+p.grade}>{NAME[p.grade]||p.grade}</span> {p.model1?.score??''} · {p.status}{p.why?' · '+p.why:''}
  <span className="mt-row"><button type="button" onClick={()=>act('CONFIRMED')} data-testid={'matched-pair-pass-'+p.id}>Pass</button><button type="button" onClick={()=>act('REMOVED')} data-testid={'matched-pair-remove-'+p.id}>Hatao</button>
   <select value={p.owner_grade||''} onChange={e=>act('CONFIRMED',e.target.value)} data-testid={'matched-pair-grade-'+p.id}><option value="">Machine ka grade</option>{GRADES.map(g=><option key={g} value={g}>{NAME[g]}</option>)}</select></span></li>;
}

function Detail({id}){
 const [d,setD]=useState(null);
 const load=useCallback(()=>api('/admin/matched/papers/'+id).then(setD).catch(e=>toast.error(e.message)),[id]);
 useEffect(()=>{load();},[load]);
 if(!d)return <p className="ch-muted"><Loader2 size={14} className="spin"/>…</p>;
 const again=async rid=>{try{await post(`/admin/matched/reals/${rid}/reread`);load();}catch(e){toast.error(e.message);}};
 return <div className="mt-scroll"><table className="mt-table" data-testid="matched-paper-detail"><thead><tr><th>Q</th><th>Subject</th><th>Haal</th><th>Chapter · topic</th><th>Jodiyan</th><th/></tr></thead>
  <tbody>{d.reals.map(r=><tr key={r.id}><td>{r.number}</td><td>{r.subject}</td><td>{r.stage}</td><td>{r.path?.family||'—'} · {r.path?.topic||''}</td>
   <td>{r.pairs.length?<ul className="mt-list">{r.pairs.map(p=><Pair key={p.id} p={p} done={load}/>)}</ul>:<span className="ch-muted">{r.stage==='done'?'Koi nahi':'—'}</span>}</td>
   <td><button type="button" className="mt-icon" onClick={()=>again(r.id)} aria-label="AI dobara padhe" data-testid={'matched-real-reread-'+r.id}><RotateCcw size={14}/></button></td></tr>)}</tbody></table></div>;
}

function Row({p,refresh}){
 const [open,setOpen]=useState(false),reg=p.registered;
 const add=async origin=>{try{await post('/admin/matched/papers',{set_id:p.set_id,origin});toast.success('Jud gaya: AI padhna shuru');refresh();}catch(e){toast.error(e.message);}};
 const change=async body=>{try{await put('/admin/matched/papers/'+p.set_id,body);refresh();}catch(e){toast.error(e.message);}};
 return <li className="ch-card" data-testid={'matched-paper-'+p.set_id}>
  <div className="mt-row"><b>{p.title}</b><span className="ch-muted">{p.date}{HAS_SHIFTS?` · Shift ${p.shift}`:''} · {p.count} sawaal</span>
   {reg?<><span className="mt-badge s-stored">{reg.origin==='nta'?'NTA':'Memory-based'}{reg.on?'':' · band'}</span>
    <button type="button" onClick={()=>change({origin:reg.origin==='nta'?'memory':'nta'})} data-testid={'matched-paper-origin-'+p.set_id}>{reg.origin==='nta'?'Memory-based banao':'NTA banao'}</button>
    <button type="button" onClick={()=>change({on:!reg.on})} data-testid={'matched-paper-toggle-'+p.set_id}>{reg.on?'Count se hatao':'Count mein lao'}</button>
    <button type="button" onClick={()=>setOpen(v=>!v)} data-testid={'matched-paper-open-'+p.set_id}>{open?'Band':'Sawaal dekho'}</button></>
   :<><button type="button" className="ch-btn" onClick={()=>add('memory')} data-testid={'matched-paper-add-memory-'+p.set_id}>Memory-based jodo</button>
    <button type="button" className="ch-btn ghost" onClick={()=>add('nta')} data-testid={'matched-paper-add-nta-'+p.set_id}>NTA jodo</button></>}</div>
  {open&&<Detail id={p.set_id}/>}
 </li>;
}

export default function MatchedPapers({refresh:outer}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 const refresh=()=>{setTick(t=>t+1);outer();};
 useEffect(()=>{api('/admin/matched/papers').then(setD).catch(e=>setError(e.message));},[tick]);
 useEffect(()=>{if(!d?.syncing&&!d?.auto?.some(p=>p.counted&&p.work.waiting>0&&!p.why))return undefined;const t=setTimeout(()=>setTick(x=>x+1),4000);return()=>clearTimeout(t);},[d]);
 if(!d)return <div data-testid="matched-papers"><ErrorBox error={error}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>}</div>;
 const auto=d.auto||[],fresh=d.items.filter(p=>(p.date||'')>='2027'),old=d.items.filter(p=>(p.date||'')<'2027');
 const year=y=>old.filter(p=>(p.date||'').startsWith(y)).length,aside=old.filter(p=>p.registered).length,still=old.filter(p=>p.registered?.on).length;
 return <div data-testid="matched-papers"><ErrorBox error={error}/>
  <h2 className="ch-h2">{nl("2027 Jan Attempt ke paper")}</h2>
  <p className="ch-muted">{HAS_SHIFTS?nl('Master › JEE Main › 2027 Jan Attempt ka paper test bante hi (Live, Scheduled ya Off) yahan apne aap aata hai; koi button nahi dabana. AI har sawaal ek hi baar padhta hai. Ek shift ka NTA paper aate hi ginti usi se hoti hai.'):`Master › ${PROFILE.key} › ${PROFILE.key} 2027 ka paper test bante hi (Live, Scheduled ya Off) yahan apne aap aata hai; koi button nahi dabana. AI har sawaal ek hi baar padhta hai. NTA paper aate hi ginti usi se hoti hai.`}</p>
  {auto.length?<ul className="mt-list" data-testid="matched-auto-list">{auto.map(p=><AutoRow key={p.set_id} p={p} refresh={refresh} Detail={Detail}/>)}</ul>:<p className="ch-muted" data-testid="matched-no-auto">{nl("Abhi 2027 Jan Attempt ka koi paper test nahi bana.")}</p>}
  {fresh.length>0&&<><h2 className="ch-h2">2027 ke PYQ paper (haath se)</h2>
   <ul className="mt-list">{fresh.map(p=><Row key={p.set_id} p={p} refresh={refresh}/>)}</ul></>}
  <h2 className="ch-h2">2025 aur 2026 ke PYQ: hamara database</h2>
  <p className="ch-muted" data-testid="matched-pyq-database">{old.length} PYQ paper (2026: {year('2026')}, 2025: {year('2025')}) hamare database mein hain. 2027 ke memory-based aur NTA papers inse, aur {nl('AITS')}, High Chance, Bloodline, Wing Fire aur Chapter-wise se, milaaye jaate hain. Inhe real paper ki tarah joda nahi jaata.</p>
  {aside>0&&<p className="ch-muted" data-testid="matched-pyq-aside">{still?`${still} purane PYQ abhi real paper ki tarah jude hain; agle upkeep (15 minute ke andar) mein apne-aap side mein chale jayenge.`:`Pehle real paper ki tarah jude ${aside} purane PYQ side mein rakh diye gaye.`} Unke padhe sawaal aur jodiyan save hain; kuch delete nahi hua.</p>}
  <MatchedTrial items={old}/>
 </div>;
}
