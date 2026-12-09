import React from 'react';
import {Check,X} from 'lucide-react';
import {del,post} from '../../../lib/api';
import {ROLE_LABEL} from '../../../lib/institute';
import {Button} from '../../../components/ui/button';
import {run} from './peopleParts';

const day=t=>new Date(t*1000).toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'Asia/Kolkata'});

// Join requests (when "approve each join" is on, or a removed student comes back) and invites still waiting for a sign-in.
export function Pending({iid,data,reload}){
 return <div className="inst-setup-pane" data-testid="people-pending">
  <section><h3>Join requests</h3>
   <ul className="inst-items">{data.requests.map(r=><li key={r.id} className="inst-item" data-testid={'request-'+r.id}>
    <strong className="inst-item-name">{r.name}</strong><span className="inst-item-extra"><span className="inst-muted-chip">{r.batch}</span><span className="inst-muted-chip">{day(r.at)}</span></span>
    <span className="inst-item-actions"><Button size="sm" className="btn btn-primary" onClick={()=>run(()=>post(`/institutes/${iid}/people/requests/${r.id}`,{approve:true}),reload)} data-testid={'request-approve-'+r.id}><Check size={15}/>Let in</Button>
     <Button size="sm" variant="ghost" onClick={()=>run(()=>post(`/institutes/${iid}/people/requests/${r.id}`,{approve:false}),reload)} data-testid={'request-decline-'+r.id}><X size={15}/>Decline</Button></span>
   </li>)}</ul>
   {!data.requests.length&&<p className="inst-empty" data-testid="requests-empty">No requests waiting.</p>}
  </section>
  <section><h3>Waiting for sign-in ({data.invites_total})</h3>
   <ul className="inst-items">{data.invites.map(i=><li key={i.id} className="inst-item" data-testid={'invite-'+i.id}>
    <strong className="inst-item-name">{i.label||i.phone}</strong>
    <span className="inst-item-extra"><span className="inst-muted-chip">{ROLE_LABEL[i.role]}</span>{i.label&&<span className="inst-muted-chip">{i.phone}</span>}{i.batches.map(b=><span key={b} className="inst-muted-chip">{b}</span>)}</span>
    <span className="inst-item-actions"><Button size="sm" variant="ghost" onClick={()=>run(()=>del(`/institutes/${iid}/people/invites/${i.id}`),reload)} data-testid={'invite-cancel-'+i.id}><X size={15}/>Cancel</Button></span>
   </li>)}</ul>
   {!data.invites.length&&<p className="inst-empty" data-testid="invites-empty">Nobody is waiting.</p>}
  </section>
 </div>;
}
