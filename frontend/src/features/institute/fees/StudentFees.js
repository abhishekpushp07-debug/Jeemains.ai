import React,{useCallback,useEffect,useState} from 'react';
import {Plus,Trash2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';
import {Instalments,ReceiptRow,ReverseDialog,rs} from './feeParts';

const newId=()=>(window.crypto?.randomUUID?.()||String(Date.now())+Math.random().toString(16).slice(2));
const REF={upi:'UPI reference',cheque:'Cheque number and bank',transfer:'Transfer reference',card:'Card slip number (optional)'};
const back60=d=>new Date(Date.parse(d+'T00:00:00Z')-60*864e5).toISOString().slice(0,10);

function PayForm({iid,a,ways,today,onSaved}){
 const [f,setF]=useState({amount:a.next?String(a.next.left/100):'',way:'cash',reference:'',paid_on:today,note:''}),[rid,setRid]=useState(newId),[busy,setBusy]=useState(false);
 const set=v=>setF(o=>({...o,...v}));
 async function save(e){e.preventDefault();setBusy(true);
  const ok=await run(()=>post(`/institutes/${iid}/fees/accounts/${a.id}/payments`,{...f,amount:Number(f.amount),reference:f.reference.trim(),note:f.note.trim(),request_id:rid,revision:a.revision}),onSaved);
  setBusy(false);if(ok)setRid(newId());}
 const due=a.instalments.filter(i=>i.left>0),k=a.id;
 return <form className="fe-pay" onSubmit={save} data-testid={'fee-pay-'+k}>
  <div className="fe-quick">{due.slice(0,4).map(i=><button type="button" key={i.id} onClick={()=>set({amount:String(i.left/100)})} data-testid={'fee-pay-fill-'+i.id}>{i.label} · {rs(i.left)}</button>)}</div>
  <div className="fe-pay-grid">
   <div className="inst-field"><Label htmlFor={'fee-amt-'+k}>Amount (₹)</Label><Input id={'fee-amt-'+k} inputMode="decimal" value={f.amount} onChange={e=>set({amount:e.target.value.replace(/[^0-9.]/g,'')})} data-testid={'fee-pay-amount-'+k}/></div>
   <div className="inst-field"><Label htmlFor={'fee-on-'+k}>Paid on</Label><Input id={'fee-on-'+k} type="date" value={f.paid_on} min={back60(today)} max={today} onChange={e=>set({paid_on:e.target.value})} data-testid={'fee-pay-date-'+k}/></div>
  </div>
  <div className="inst-subnav fe-ways" role="group" aria-label="Paid by">{Object.entries(ways).map(([w,l])=><button type="button" key={w} className={f.way===w?'is-on':''} aria-pressed={f.way===w} onClick={()=>set({way:w})} data-testid={`fee-pay-way-${w}-${k}`}>{l}</button>)}</div>
  {f.way!=='cash'&&<div className="inst-field"><Label htmlFor={'fee-ref-'+k}>{REF[f.way]}</Label><Input id={'fee-ref-'+k} maxLength={60} value={f.reference} onChange={e=>set({reference:e.target.value})} data-testid={'fee-pay-reference-'+k}/></div>}
  <div className="inst-field"><Label htmlFor={'fee-note-'+k}>Note (optional)</Label><Input id={'fee-note-'+k} maxLength={200} value={f.note} onChange={e=>set({note:e.target.value})} data-testid={'fee-pay-note-'+k}/></div>
  <Button type="submit" className="btn btn-primary" disabled={busy||!(Number(f.amount)>0)} data-testid={'fee-pay-save-'+k}>Save and make receipt</Button>
 </form>;
}

function DiscountForm({iid,a,onSaved}){
 const d=a.discount||{};const [f,setF]=useState({amount:d.amount?String(d.amount/100):'',kind:d.kind||'discount',reason:d.reason||''}),[open,setOpen]=useState(false);
 const set=v=>setF(o=>({...o,...v}));
 if(!open)return <Button size="sm" variant="ghost" onClick={()=>setOpen(true)} data-testid={'fee-discount-open-'+a.id}>{a.discount?'Change '+a.discount.kind:'Add discount or scholarship'}</Button>;
 const save=()=>run(()=>post(`/institutes/${iid}/fees/accounts/${a.id}/discount`,{amount:Number(f.amount||0),kind:f.kind,reason:f.reason.trim(),revision:a.revision}),()=>{setOpen(false);onSaved();});
 return <div className="fe-discount" data-testid={'fee-discount-'+a.id}>
  <div className="inst-subnav" role="group" aria-label="Kind">{['discount','scholarship'].map(k=><button type="button" key={k} className={f.kind===k?'is-on':''} aria-pressed={f.kind===k} onClick={()=>set({kind:k})} data-testid={`fee-discount-kind-${k}-${a.id}`}>{k==='discount'?'Discount':'Scholarship'}</button>)}</div>
  <div className="fe-pay-grid"><Input inputMode="decimal" placeholder="Amount ₹ (0 to remove)" value={f.amount} onChange={e=>set({amount:e.target.value.replace(/[^0-9.]/g,'')})} data-testid={'fee-discount-amount-'+a.id}/>
   <Input placeholder="Reason" maxLength={200} value={f.reason} onChange={e=>set({reason:e.target.value})} data-testid={'fee-discount-reason-'+a.id}/></div>
  <div className="inst-people-actions"><Button size="sm" className="btn btn-primary" onClick={save} data-testid={'fee-discount-save-'+a.id}>Save</Button><Button size="sm" variant="ghost" onClick={()=>setOpen(false)} data-testid={'fee-discount-cancel-'+a.id}>Cancel</Button></div>
 </div>;
}

function Account({iid,a,ways,today,onSaved}){
 const remove=()=>{if(window.confirm(`Remove ${a.plan_name} from this student?`))run(()=>post(`/institutes/${iid}/fees/accounts/${a.id}/remove`),onSaved);};
 return <section className="inst-card fe-acc-card" data-testid={'fee-account-'+a.id}>
  <h4>{a.plan_name}</h4>
  <p className="fe-acc-line"><span>Fee {rs(a.total)}</span>{a.discount&&<span data-testid={'fee-account-discount-'+a.id}>{a.discount.kind} −{rs(a.discount.amount)} ({a.discount.reason})</span>}
   <span>Paid {rs(a.paid)}</span><strong data-testid={'fee-account-balance-'+a.id}>Left {rs(a.balance)}</strong></p>
  <Instalments a={a}/>
  {a.balance>0?<PayForm key={a.revision} iid={iid} a={a} ways={ways} today={today} onSaved={onSaved}/>:<p className="fe-cleared" data-testid={'fee-account-cleared-'+a.id}>All paid.</p>}
  <div className="inst-people-actions"><DiscountForm key={'d'+a.revision} iid={iid} a={a} onSaved={onSaved}/>
   {a.paid===0&&<Button size="sm" variant="ghost" onClick={remove} data-testid={'fee-account-remove-'+a.id}><Trash2 size={14}/>Remove plan</Button>}</div>
 </section>;
}

function AddPlan({iid,sid,plans,onSaved}){
 const [pid,setPid]=useState(''),[disc,setDisc]=useState({amount:'',kind:'discount',reason:''});
 if(!plans.length)return <p className="inst-muted inst-small" data-testid="fee-add-none">Make a fee plan first (Fees, then Plans).</p>;
 const add=()=>run(()=>post(`/institutes/${iid}/fees/students/${sid}/accounts`,{plan_id:pid,...(Number(disc.amount)>0?{discount:{amount:Number(disc.amount),kind:disc.kind,reason:disc.reason.trim()}}:{})}),()=>{setPid('');onSaved();});
 return <div className="fe-add" data-testid="fee-add-plan">
  <Label htmlFor="fee-add-select">Add a fee plan</Label>
  <select id="fee-add-select" className="fe-select" value={pid} onChange={e=>setPid(e.target.value)} data-testid="fee-add-select"><option value="">Choose a plan…</option>
   {plans.map(p=><option key={p.id} value={p.id}>{p.name} · {rs(p.total)}{p.fits?' (this student\u2019s batch)':''}</option>)}</select>
  {pid&&<div className="fe-pay-grid"><Input inputMode="decimal" placeholder="Discount ₹ (optional)" value={disc.amount} onChange={e=>setDisc(o=>({...o,amount:e.target.value.replace(/[^0-9.]/g,'')}))} data-testid="fee-add-discount"/>
   <Input placeholder="Reason for the discount" maxLength={200} value={disc.reason} onChange={e=>setDisc(o=>({...o,reason:e.target.value}))} data-testid="fee-add-reason"/></div>}
  <Button className="btn btn-primary" disabled={!pid} onClick={add} data-testid="fee-add-save"><Plus size={15}/>Add plan</Button>
 </div>;
}

export default function StudentFees({iid,sid,name,onClose,onChanged}){
 const [d,setD]=useState(null),[rev,setRev]=useState(null);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/students/${sid}`).then(setD).catch(e=>{setD({error:e.message});}),[iid,sid]);
 useEffect(()=>{load();},[load]);
 const saved=()=>{load();onChanged?.();};
 return <Dialog open onOpenChange={v=>{if(!v)onClose();}}><DialogContent className="fe-dialog" data-testid="fee-student-dialog">
  <DialogHeader><DialogTitle>Fees of {name}</DialogTitle><DialogDescription>{d?.student?.batches?.join(', ')||'Money received at the counter. Each payment becomes a numbered receipt.'}</DialogDescription></DialogHeader>
  {!d?<Loading/>:d.error?<p className="inst-muted">{d.error}</p>:<>
   <p className="fe-totals"><span>Still to pay<strong className="fe-big" data-testid="fee-student-balance">{rs(d.balance)}</strong></span>{d.overdue>0&&<span className="is-overdue">Overdue<strong data-testid="fee-student-overdue">{rs(d.overdue)}</strong></span>}</p>
   {d.accounts.map(a=><Account key={a.id} iid={iid} a={a} ways={d.ways} today={d.today} onSaved={saved}/>)}
   {(()=>{const left=d.plans.filter(p=>!d.accounts.some(a=>a.plan_id===p.id));return (left.length>0||!d.plans.length)&&<AddPlan iid={iid} sid={sid} plans={left} onSaved={saved}/>;})()}
   {d.receipts.length>0&&<><h4>Receipts</h4><ul className="fe-receipts" data-testid="fee-student-receipts">{d.receipts.map(r=><ReceiptRow key={r.id} iid={iid} r={r} onReverse={setRev}/>)}</ul></>}
  </>}
  {rev&&<ReverseDialog iid={iid} r={rev} onClose={()=>setRev(null)} onDone={saved}/>}
 </DialogContent></Dialog>;
}
