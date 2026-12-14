// Matched › Issues: the book's defects, import problems, A-vs-B conflicts, locks that stayed shut, AI key doubts. The owner closes each with a note.
import React,{useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

const KINDS=[['','Sab'],['book','Book'],['import','Import'],['conflict','A vs B'],['level','Level A vs B'],['lock','Lock'],['family','Chapter check'],['ai','AI']];
const STATES=[['','Khule'],['confirmed','Confirmed'],['resolved','Resolved'],['disputed','Disputed']];
const ACTIONS=[['confirmed','Sahi hai'],['disputed','Vivaad'],['resolved','Theek ho gaya']];

function Issue({i,done}){
 const [note,setNote]=useState(i.note||'');
 const set=async state=>{try{await put('/admin/matched/issues/'+i.id,{state,note,expected_revision:i.revision});toast.success('Save');}catch(e){toast.error(e.message);}done();};
 return <li className="ch-card mt-issue" data-testid={'matched-issue-'+i.id}><div className="mt-row"><b>{i.card}</b><span className="mt-badge">{i.kind}</span><span className={'mt-badge s-'+i.state}>{i.state}</span></div>
  <p>{i.say}</p><input value={note} onChange={e=>setNote(e.target.value)} placeholder="Note" maxLength={2000} data-testid={'matched-issue-note-'+i.id}/>
  <div className="mt-row">{ACTIONS.map(([k,l])=><button key={k} type="button" onClick={()=>set(k)} data-testid={`matched-issue-${k}-${i.id}`}>{l}</button>)}</div></li>;
}

export default function MatchedIssues(){
 const [params]=useSearchParams();
 const [kind,setKind]=useState(params.get('kind')||''),[state,setState]=useState(''),[page,setPage]=useState(1),[d,setD]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 useEffect(()=>{api(`/admin/matched/issues?kind=${kind}&state=${state}&page=${page}`).then(setD).catch(e=>setError(e.message));},[kind,state,page,tick]);
 return <div data-testid="matched-issues"><div className="mt-filters">
  <select value={kind} onChange={e=>{setKind(e.target.value);setPage(1);}} data-testid="matched-issue-kind">{KINDS.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select>
  <select value={state} onChange={e=>{setState(e.target.value);setPage(1);}} data-testid="matched-issue-state">{STATES.map(([k,l])=><option key={k} value={k}>{l}</option>)}</select></div>
  <ErrorBox error={error}/>
  {!d?<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>:<><p className="ch-muted" data-testid="matched-issues-total">{d.total} issues</p>
   <ul className="mt-list">{d.items.map(i=><Issue key={i.id} i={i} done={()=>setTick(t=>t+1)}/>)}</ul>
   <div className="mt-row"><button type="button" className="ch-btn ghost" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid="matched-issues-prev">Pichhe</button>
    <button type="button" className="ch-btn ghost" disabled={page*d.page_size>=d.total} onClick={()=>setPage(p=>p+1)} data-testid="matched-issues-next">Aage</button></div></>}
 </div>;
}
