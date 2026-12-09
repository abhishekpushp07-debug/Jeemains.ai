import React,{useState} from 'react';
import {Phone} from 'lucide-react';
import {patch} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {run} from '../people/peopleParts';

export const STATUS={new:'New',called:'Called',visited:'Visited',joined:'Joined',closed:'Closed'};
const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});

// One enquiry: who, how to call, and the desk's status, note and next call date.
export function EnquiryItem({iid,e,onSaved}){
 const [f,setF]=useState({status:e.status,note:e.note||'',next_on:e.next_on||''}),[busy,setBusy]=useState(false);
 const changed=f.status!==e.status||f.note!==(e.note||'')||f.next_on!==(e.next_on||'');
 async function save(){setBusy(true);await run(()=>patch(`/institutes/${iid}/enquiries/${e.id}`,{...f,next_on:f.next_on||null,revision:e.revision}),onSaved);setBusy(false);}
 return <li className="inst-card en-item" data-testid={'en-item-'+e.id}>
  <div className="en-head"><div><strong data-testid={'en-name-'+e.id}>{e.name}</strong><small className="inst-muted"> · {e.class}{e.course?' · '+e.course:''}</small></div>
   <span className={'en-status is-'+e.status} data-testid={'en-status-'+e.id}>{STATUS[e.status]}</span></div>
  <a className="en-phone" href={'tel:'+e.phone} data-testid={'en-phone-'+e.id}><Phone size={15}/>{e.phone}</a>
  {e.message&&<p className="en-msg" data-testid={'en-msg-'+e.id}>{e.message}</p>}
  <p className="inst-muted inst-small">Came {AT(e.created_at)}{e.by?` · last changed by ${e.by}`:''}</p>
  <div className="inst-chips" role="radiogroup" aria-label="Status">{Object.entries(STATUS).map(([k,l])=>
   <button type="button" key={k} role="radio" aria-checked={f.status===k} className={'inst-chip'+(f.status===k?' is-on':'')} onClick={()=>setF(o=>({...o,status:k}))} data-testid={`en-set-${k}-${e.id}`}>{l}</button>)}</div>
  <div className="en-edit"><Input value={f.note} maxLength={500} placeholder="Note (what they said)" onChange={ev=>setF(o=>({...o,note:ev.target.value}))} aria-label="Note" data-testid={'en-note-'+e.id}/>
   <Input type="date" value={f.next_on} onChange={ev=>setF(o=>({...o,next_on:ev.target.value}))} aria-label="Call again on" title="Call again on" data-testid={'en-next-'+e.id}/>
   <Button size="sm" disabled={!changed||busy} onClick={save} data-testid={'en-save-'+e.id}>{busy?'Saving…':'Save'}</Button></div>
 </li>;
}
