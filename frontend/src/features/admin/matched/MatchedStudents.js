// Matched › Students tak: each counted shift's "Publish" / "Wapas lo" (with its own paper), mocks made of several published shifts,
// and Home's card switch. Only pairs you passed, at their mock's bar, from All India days whose result is out.
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {shiftName} from '../../../lib/matched';
import {HAS_SHIFTS,PROFILE} from '../../../lib/examProfile';

const NOTE={day:nl('AITS din ka result abhi nahi aaya'),jee:nl('JEE sawaal ke shabd/picture nahi'),ours:'hamare sawaal ke shabd/picture nahi',no_answer:'jawab ke bina',no_solution:'solution ke bina'};

function ShiftRow({r,act,picked,pick}){
 const notes=Object.entries(r.notes||{}).filter(([,n])=>n>0);
 return <li className="ch-card" data-testid={'matched-students-shift-'+r.set_id}>
  <div className="mt-row"><b>{r.shift}</b><span className="mt-badge s-stored">{r.origin==='nta'?'NTA':'Memory-based'}</span>
   {r.published?<span className="mt-badge s-ready" data-testid={'matched-students-live-'+r.set_id}>Published · {r.matched} matched</span>:<span className="mt-badge">Students ko nahi dikhta</span>}
   {r.published&&<label className="mt-row"><input type="checkbox" checked={picked} onChange={pick} data-testid={'matched-students-pick-'+r.id}/>Mock mein lo</label>}</div>
  <p className="ch-muted" data-testid={'matched-students-ready-'+r.set_id}>{r.ready} sawaal taiyaar · {r.waiting_pass} jodi Pass ka intezaar · {r.waiting_day} {nl('AITS din ka intezaar')}{r.paper_id?` · paper ${r.attempts} attempt`:''}{r.list_only?` · ${r.list_only} sirf list mein (paper attempt ho chuka)`:''}</p>
  {notes.length>0&&<p className="mt-note">{notes.map(([k,n])=>`${n} ${NOTE[k]||k}`).join(' · ')}</p>}
  {!r.id?<p className="mt-note">{nl("Is paper ki date ya shift theek nahi (Real papers mein dekhiye).")}</p>:r.other_paper?<p className="mt-note">{nl("Is shift ka doosra paper publish hua hai.")}</p>:
  <div className="mt-row"><button type="button" className="ch-btn" onClick={()=>act('/admin/matched-students/shifts/'+r.set_id+'/publish')} data-testid={'matched-students-publish-'+r.set_id}>{r.published?'Dobara publish':'Publish'}</button>
   {r.published&&<button type="button" onClick={()=>act('/admin/matched-students/shifts/'+r.id+'/take-back')} data-testid={'matched-students-takeback-'+r.set_id}>Wapas lo</button>}</div>}
 </li>;
}

function Mocks({d,act,picked,make}){
 return <section data-testid="matched-students-mocks"><h2 className="ch-h2">Matched mock</h2>
  <p className="ch-muted">{PROFILE.paper===75?nl("Upar published shifts chuniye (jis kram mein chunenge, usi kram mein sawaal aayenge): ek mock mein 75 tak, har subject 25 tak; ek sawaal ek hi mock mein."):nl("Upar published shifts chuniye (jis kram mein chunenge, usi kram mein sawaal aayenge): "+`ek mock mein ${PROFILE.paper} tak, har subject ${PROFILE.paper/PROFILE.subjects.length} tak`+"; ek sawaal ek hi mock mein.")}</p>
  <div className="mt-row"><button type="button" className="ch-btn" disabled={!picked.length} onClick={make} data-testid="matched-students-make-mock">Mock banao ({picked.map(x=>shiftName(x,true)).join(', ')||nl('koi shift nahi chuni')})</button></div>
  <ul className="mt-list">{d.mocks.map(m=><li key={m.id} className="ch-card" data-testid={'matched-students-mock-'+m.id}>
   <div className="mt-row"><b>{m.title}</b><span className="ch-muted">{Object.entries(m.counts).map(([s,n])=>`${s[0]} ${n}`).join(' · ')} · {m.minutes} min · {m.attempts} attempt</span>
    {m.published?<span className="mt-badge s-ready">Published</span>:<span className="mt-badge">Students ko nahi dikhta</span>}
    <button type="button" onClick={()=>act(`/admin/matched-students/mocks/${m.id}/${m.published?'take-back':'publish'}`)} data-testid={'matched-students-mock-toggle-'+m.id}>{m.published?'Wapas lo':'Publish'}</button></div>
   <small className="ch-muted">{m.shifts.map(x=>shiftName(x,true)).join(' · ')}</small></li>)}</ul>
 </section>;
}

export default function MatchedStudents(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[picked,setPicked]=useState([]);
 const load=useCallback(()=>api('/admin/matched-students').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 const run=async fn=>{setBusy(true);try{const r=await fn();toast.success(r.message);await load();}catch(e){toast.error(e.message,{duration:9000});}finally{setBusy(false);}};
 const act=path=>run(()=>post(path));
 const make=()=>run(async()=>{const r=await post('/admin/matched-students/mocks',{shifts:picked});setPicked([]);return r;});
 const card=v=>run(()=>put('/admin/matched-students/card',{value:v}));
 if(!d)return <div data-testid="matched-students"><ErrorBox error={error} retry={load}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>}</div>;
 return <div data-testid="matched-students" aria-busy={busy}><ErrorBox error={error}/>
  <p className="ch-muted">{nl('Students ko sirf wahi dikhta hai jo aap yahan Publish karte hain: aapki "Pass" ki hui jodiyan, mock ke bar par, aur sirf un AITS dinon ki jinka result aa chuka. "Wapas lo" chhupata hai, kuch delete nahi karta.')}</p>
  <div className="mt-row"><b>Home ka card</b><select value={d.card} onChange={e=>card(e.target.value)} disabled={busy} data-testid="matched-students-card">{['auto','on','off'].map(v=><option key={v} value={v}>{v}</option>)}</select></div>
  <h2 className="ch-h2">{HAS_SHIFTS?nl('Shifts'):'Papers'}</h2>
  {d.shifts.length?<ul className="mt-list">{d.shifts.map(r=><ShiftRow key={r.set_id} r={r} act={act} picked={picked.includes(r.id)} pick={()=>setPicked(p=>p.includes(r.id)?p.filter(x=>x!==r.id):[...p,r.id])}/>)}</ul>
   :<p className="ch-muted" data-testid="matched-students-none">Abhi ginti mein koi paper nahi (Real papers dekhiye).</p>}
  <Mocks d={d} act={act} picked={picked} make={make}/>
 </div>;
}
