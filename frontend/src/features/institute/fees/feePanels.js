import React,{lazy,Suspense,useCallback,useEffect,useState} from 'react';
import {BellRing} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {run} from '../people/peopleParts';
import {AT,DAY,ReceiptRow,ReverseDialog,rs} from './feeParts';

const StudentFees=lazy(()=>import('./StudentFees'));

export function StudentFeesOpen({iid,who,onClose,onChanged}){
 if(!who)return null;
 return <Suspense fallback={null}><StudentFees iid={iid} sid={who.id} name={who.name} onClose={onClose} onChanged={onChanged}/></Suspense>;
}

function DueRow({r,on,toggle,open}){
 return <li className={'fe-due'+(r.overdue?' is-overdue':'')} data-testid={'fee-due-'+r.id}>
  <input type="checkbox" checked={on} onChange={()=>toggle(r.id)} aria-label={'Pick '+r.name} data-testid={'fee-due-pick-'+r.id}/>
  <button type="button" className="fe-due-main" onClick={()=>open(r)} data-testid={'fee-due-open-'+r.id}><strong>{r.name}</strong>
   <small>{r.batches.join(', ')}{r.overdue?` · overdue since ${DAY(r.overdue_since)}`:r.next?` · next ${rs(r.next.left)} on ${DAY(r.next.due_on)}`:''}{r.reminded_at?' · reminded '+AT(r.reminded_at):''}</small></button>
  <span className="fe-due-amt"><strong className="fe-big" data-testid={'fee-due-balance-'+r.id}>{rs(r.balance)}</strong>{r.overdue>0&&<small data-testid={'fee-due-overdue-'+r.id}>{rs(r.overdue)} overdue</small>}</span>
 </li>;
}

export function DuesPanel({iid,onOpen,tick}){
 const [d,setD]=useState(null),[err,setErr]=useState(null),[pick,setPick]=useState([]),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/dues`).then(v=>{setD(v);setErr(null);}).catch(setErr),[iid]);
 useEffect(()=>{load();},[load,tick]);
 const toggle=id=>setPick(p=>p.includes(id)?p.filter(x=>x!==id):[...p,id]);
 async function remind(){setBusy(true);await run(()=>post(`/institutes/${iid}/fees/remind`,{student_ids:pick}),()=>{setPick([]);load();});setBusy(false);}
 if(err)return <ErrorBox error={err.message} retry={load}/>;
 if(!d)return <Loading/>;
 return <div className="fe-panel" data-testid="fee-dues">
  <p className="fe-totals"><span>Total due<strong className="fe-big" data-testid="fee-dues-total">{rs(d.total_due)}</strong></span><span className="is-overdue">Overdue<strong data-testid="fee-dues-overdue">{rs(d.total_overdue)}</strong></span>
   <span>Students on fee plans<strong>{d.students_on_plans}</strong></span></p>
  <div className="inst-people-actions"><Button variant="outline" onClick={()=>setPick(d.items.filter(r=>r.overdue).map(r=>r.id))} disabled={!d.items.some(r=>r.overdue)} data-testid="fee-dues-pick-overdue">Pick all overdue</Button>
   <Button className="btn btn-primary" disabled={!pick.length||busy} onClick={remind} data-testid="fee-dues-remind"><BellRing size={15}/>Remind {pick.length||''}</Button></div>
  <p className="inst-muted inst-small">"Remind" leaves a fee reminder in the app for the student and linked parents. No SMS or WhatsApp is sent.</p>
  {d.items.length?<ul className="fe-dues" data-testid="fee-dues-list">{d.items.map(r=><DueRow key={r.id} r={r} on={pick.includes(r.id)} toggle={toggle} open={onOpen}/>)}</ul>
   :<p className="inst-card inst-muted fe-none" data-testid="fee-dues-none">Nobody owes fees right now. Add plans to students from People, then Fees.</p>}
 </div>;
}

export function BookPanel({iid,onOpen,tick,onChanged}){
 const [month,setMonth]=useState(()=>new Date(Date.now()+19800000).toISOString().slice(0,7)),[d,setD]=useState(null),[err,setErr]=useState(null),[rev,setRev]=useState(null);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/book?month=${month}`).then(v=>{setD(v);setErr(null);}).catch(setErr),[iid,month]);
 useEffect(()=>{load();},[load,tick]);
 if(err)return <ErrorBox error={err.message} retry={load}/>;
 return <div className="fe-panel" data-testid="fee-book">
  <div className="fe-book-head"><Input type="month" value={month} onChange={e=>e.target.value&&setMonth(e.target.value)} aria-label="Month" data-testid="fee-book-month"/></div>
  {!d?<Loading/>:<>
   <p className="fe-totals"><span>Today<strong className="fe-big" data-testid="fee-book-today">{rs(d.totals.today)}</strong></span><span>This month<strong className="fe-big" data-testid="fee-book-month-total">{rs(d.totals.month)}</strong></span>
    {d.totals.gst>0&&<span>GST in it<strong className="fe-big" data-testid="fee-book-gst">{rs(d.totals.gst)}</strong></span>}</p>
   <p className="inst-muted inst-small" data-testid="fee-book-ways">{Object.entries(d.totals.by_way).filter(([,v])=>v).map(([k,v])=>`${{cash:'Cash',upi:'UPI',cheque:'Cheque',transfer:'Bank transfer',card:'Card machine'}[k]} ${rs(v)}`).join(' · ')||'No money recorded this month.'}{d.totals.reversed?` · ${d.totals.reversed} reversed`:''}</p>
   {d.items.length?<ul className="fe-receipts" data-testid="fee-book-list">{d.items.map(r=><ReceiptRow key={r.id} iid={iid} r={r} showStudent onStudent={onOpen} onReverse={setRev}/>)}</ul>
    :<p className="inst-card inst-muted fe-none" data-testid="fee-book-none">No receipts in this month.</p>}
   {d.reversed_later?.length>0&&<><h4>Reversed this month (receipts of earlier months)</h4><p className="inst-muted inst-small">They were counted in their own month; that month's totals no longer include them.</p>
    <ul className="fe-receipts" data-testid="fee-book-reversed-later">{d.reversed_later.map(r=><ReceiptRow key={r.id} iid={iid} r={r} showStudent onStudent={onOpen}/>)}</ul></>}</>}
  {rev&&<ReverseDialog iid={iid} r={rev} onClose={()=>setRev(null)} onDone={()=>{load();onChanged?.();}}/>}
 </div>;
}
