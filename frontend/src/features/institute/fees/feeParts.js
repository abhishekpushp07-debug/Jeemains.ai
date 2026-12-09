import React,{useState} from 'react';
import {BellRing,Download} from 'lucide-react';
import {toast} from 'sonner';
import {downloadFile,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Label} from '../../../components/ui/label';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';

export const rs=p=>(p<0?'-':'')+'₹'+(Math.abs(p)/100).toLocaleString('en-IN',{minimumFractionDigits:p%100?2:0,maximumFractionDigits:2});
export const DAY=d=>new Date(d+'T00:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'});
export const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});
const STATE={paid:'Paid',part:'Part paid',due:'Due',overdue:'Overdue'};

export function ReceiptPdf({iid,r}){
 const [busy,setBusy]=useState(false);
 async function get(){setBusy(true);try{await downloadFile(`/institutes/${iid}/fees/receipts/${r.id}/pdf`,`Receipt ${r.number.replace(/\//g,'-')}.pdf`);toast.success('Receipt downloaded.');}
  catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <Button size="sm" variant="ghost" disabled={busy} onClick={get} data-testid={'fee-receipt-pdf-'+r.id}><Download size={15}/>PDF</Button>;
}

export function Instalments({a}){
 return <ul className="fe-inst" data-testid={'fee-inst-'+a.id}>{a.instalments.map(i=><li key={i.id} data-testid={'fee-inst-row-'+i.id}>
  <span><strong>{i.label}</strong><small>Due {DAY(i.due_on)}</small></span>
  <span className="fe-amt">{rs(i.amount)}{i.left>0&&i.left<i.amount&&<small>{rs(i.left)} left</small>}</span>
  <span className={'fe-state is-'+i.state} data-testid={'fee-inst-state-'+i.id}>{STATE[i.state]}</span></li>)}</ul>;
}

export function ReceiptRow({iid,r,onReverse,showStudent,onStudent}){
 const gone=r.status==='reversed';
 return <li className={'fe-receipt'+(gone?' is-reversed':'')} data-testid={'fee-receipt-'+r.id}>
  <span className="fe-receipt-main"><strong className="fe-big" data-testid={'fee-receipt-amount-'+r.id}>{rs(r.collected)}</strong>
   <small><b data-testid={'fee-receipt-number-'+r.id}>{r.number}</b> · {DAY(r.paid_on)} · {r.way_name}{r.reference?' '+r.reference:''}{r.gst?' · GST '+rs(r.gst.tax):''}</small>
   {showStudent&&r.student&&<button type="button" className="fe-link" onClick={()=>onStudent?.(r.student)} data-testid={'fee-receipt-student-'+r.id}>{r.student.name}</button>}
   {gone&&<small className="fe-why" data-testid={'fee-receipt-reversed-'+r.id}>Reversed: {r.reversed?.reason}</small>}</span>
  <span className="fe-actions"><ReceiptPdf iid={iid} r={r}/>{!gone&&onReverse&&<Button size="sm" variant="ghost" onClick={()=>onReverse(r)} data-testid={'fee-receipt-reverse-'+r.id}>Reverse</Button>}</span>
 </li>;
}

export function ReverseDialog({iid,r,onClose,onDone}){
 const [why,setWhy]=useState(''),[busy,setBusy]=useState(false);
 async function go(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/fees/receipts/${r.id}/reverse`,{reason:why.trim()}),onDone);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="fee-reverse-dialog">
  <DialogHeader><DialogTitle>Reverse receipt {r.number}?</DialogTitle><DialogDescription>It stays in the book, struck through, and its number is never used again. This cannot be undone.</DialogDescription></DialogHeader>
  <div className="inst-field"><Label htmlFor="fee-reverse-why">Reason</Label><Textarea id="fee-reverse-why" rows={2} maxLength={200} value={why} onChange={e=>setWhy(e.target.value)} placeholder="e.g. Entered twice by mistake" data-testid="fee-reverse-reason"/></div>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="fee-reverse-cancel">Cancel</Button>
   <Button className="btn btn-primary" disabled={busy||why.trim().length<3} onClick={go} data-testid="fee-reverse-confirm">Reverse receipt</Button></DialogFooter>
 </DialogContent></Dialog>;
}

// A student's (or a parent's child's) own fees: what is left, each plan's instalments, the receipts, the latest reminder.
export function FeeSummary({iid,f,testId='fee-summary'}){
 if(!f.accounts.length)return <p className="inst-muted" data-testid={testId+'-none'}>No fees are recorded here yet.</p>;
 return <div className="fe-summary" data-testid={testId}>
  <p className="fe-totals"><span>Still to pay<strong className="fe-big" data-testid={testId+'-balance'}>{rs(f.balance)}</strong></span>
   {f.overdue>0&&<span className="is-overdue">Overdue<strong data-testid={testId+'-overdue'}>{rs(f.overdue)}</strong></span>}</p>
  {f.reminders[0]&&<p className="fe-reminder" data-testid={testId+'-reminder'}><BellRing size={15}/>{f.reminders[0].text}<small>{AT(f.reminders[0].at)}</small></p>}
  {f.accounts.map(a=><div key={a.id} className="fe-acc"><h4>{a.plan_name}{a.discount&&<small> · {a.discount.kind} {rs(a.discount.amount)}</small>}</h4><Instalments a={a}/></div>)}
  {f.receipts.length>0&&<><h4>Receipts</h4><ul className="fe-receipts">{f.receipts.map(r=><ReceiptRow key={r.id} iid={iid} r={r}/>)}</ul></>}
 </div>;
}
