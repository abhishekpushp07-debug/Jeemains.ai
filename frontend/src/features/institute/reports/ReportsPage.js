import React,{useCallback,useEffect,useState} from 'react';
import {FileSpreadsheet,Files} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';
import {useInstitute} from '../instituteContext';
import {rs} from '../fees/feeParts';
import {CardButton,Period,pct,query} from './reportParts';

function useBatches(inst,uid){
 const [list,setList]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>{setError('');api(`/institutes/${inst.id}/setup`).then(s=>{const mine=new Set(s.assignments.filter(a=>a.teacher_ids.includes(uid)).map(a=>a.batch_id));
  const ok=s.batches.filter(b=>['active','archived'].includes(b.status)&&(inst.role!=='teacher'||mine.has(b.id)));
  setList([...ok.filter(b=>b.status==='active'),...ok.filter(b=>b.status!=='active')]);}).catch(e=>setError(e.message));},[inst.id,inst.role,uid]);
 useEffect(()=>{load();},[load]);
 return [list,error,load];
}

function Row({iid,r,fees,range,bid}){
 const w=r.work,h=r.homework,low=r.attendance.percent!=null&&r.attendance.percent<75;
 return <tr data-testid={'rp-row-'+r.id}><td><strong>{r.name}</strong><small className="inst-muted"> {r.code}</small></td>
  <td className={low?'rp-low':''} data-testid={'rp-att-'+r.id}>{pct(r.attendance.percent)}</td>
  <td data-testid={'rp-work-'+r.id}>{w.given?`${w.done}/${w.given} · ${pct(w.average)}`:'–'}</td>
  <td data-testid={'rp-off-'+r.id}>{r.offline.count?pct(r.offline.average):'–'}</td>
  <td data-testid={'rp-hw-'+r.id}>{h.given?`${h.handed}/${h.given}${h.average!=null?' · '+pct(h.average):''}`:'–'}</td>
  {fees&&<td data-testid={'rp-fee-'+r.id}>{r.fees.net||r.fees.paid?(r.fees.balance?rs(r.fees.balance):'Paid'):'–'}</td>}
  <td><CardButton iid={iid} sid={r.id} name={r.name} range={range} batch={bid} testId={'rp-card-'+r.id}/></td></tr>;
}

function Table({iid,d,range}){
 const a=d.batch_average;
 if(!d.rows.length)return <p className="inst-muted dv-empty" data-testid="rp-empty">No students in this batch yet.</p>;
 return <div className="at-table-wrap"><table className="at-table rp-table" data-testid="rp-table"><thead><tr><th>Student</th><th>Attendance</th><th>DPPs and tests</th><th>Offline tests</th><th>Homework</th>{d.fees&&<th>Fees left</th>}<th></th></tr></thead>
  <tbody>{d.rows.map(r=><Row key={r.id} iid={iid} r={r} fees={d.fees} range={range} bid={d.batch.id}/>)}
   <tr className="rp-avg" data-testid="rp-average"><td>Batch average</td><td>{pct(a.attendance)}</td><td>{pct(a.work)}</td><td>{pct(a.offline)}</td><td>{pct(a.homework)}</td>{d.fees&&<td/>}<td/></tr></tbody></table></div>;
}

function StaffReports({inst}){
 const {user}=useAuth();const [batches,bError,reloadBatches]=useBatches(inst,user?.id);
 const [bid,setBid]=useState(''),[range,setRange]=useState(null),[d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState('');
 useEffect(()=>{if(batches?.length&&!bid)setBid(batches[0].id);},[batches,bid]);
 const load=useCallback(()=>{if(!bid||!range)return;setD(null);setError('');api(`/institutes/${inst.id}/reports/batches/${bid}?${query(range)}`).then(setD).catch(e=>setError(e.message));},[inst.id,bid,range]);
 useEffect(()=>{load();},[load]);
 async function file(kind){setBusy(kind);const name=batches.find(b=>b.id===bid)?.name||'Batch';
  try{await downloadFile(`/institutes/${inst.id}/reports/batches/${bid}/${kind}?${query(range)}`,kind==='excel'?`${name} report.xlsx`:`${name} report cards.pdf`);}catch(e){toast.error(e.message);}setBusy('');}
 if(bError)return <ErrorBox error={bError} retry={reloadBatches}/>;
 if(!batches)return <Loading/>;
 if(!batches.length)return <p className="inst-muted dv-empty" data-testid="rp-no-batch">{inst.role==='teacher'?'You do not teach a batch yet.':'Add a batch in Setup first.'}</p>;
 return <div className="wk-page" data-testid="rp-page">
  <div className="dv-top"><h2 className="dv-h">Reports</h2>
   <div className="wk-actions"><Button variant="outline" disabled={!d||!!busy} onClick={()=>file('excel')} data-testid="rp-excel"><FileSpreadsheet size={15}/>{busy==='excel'?'Making…':'Excel'}</Button>
    <Button className="btn btn-primary" disabled={!d?.rows.length||!!busy} onClick={()=>file('cards')} data-testid="rp-cards"><Files size={15}/>{busy==='cards'?'Making…':'All report cards (PDF)'}</Button></div></div>
  <div className="rp-filters" data-testid="rp-filters"><Select value={bid} onValueChange={setBid}><SelectTrigger className="inst-select" aria-label="Batch" data-testid="rp-batch"><SelectValue/></SelectTrigger>
   <SelectContent>{batches.map(b=><SelectItem key={b.id} value={b.id} data-testid={'rp-batch-'+b.id}>{b.name}{b.status!=='active'?' (archived)':''}</SelectItem>)}</SelectContent></Select>
   <Period value={range} onChange={setRange} testId="rp-period"/></div>
  <p className="inst-muted inst-small dv-rules">Counts DPPs, tests and homework whose time is over in this period, and published offline tests. Attendance below 75% is marked.</p>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&<Table iid={inst.id} d={d} range={range}/>}
 </div>;
}

function MyReport({inst}){
 const {user}=useAuth();const [range,setRange]=useState(null);
 return <div className="wk-page" data-testid="rp-mine"><h2 className="dv-h">My report card</h2>
  <p className="inst-muted">Your attendance, DPPs, tests, offline tests and homework for a period, as a PDF to keep or print.</p>
  <Period value={range} onChange={setRange} initial="year" testId="rp-mine-period"/>
  <CardButton iid={inst.id} sid={user?.id} name="My" range={range} label="Download my report card" variant="default" testId="rp-mine-card"/>
 </div>;
}

export default function ReportsPage(){
 const {inst}=useInstitute();
 return inst.role==='student'?<MyReport inst={inst}/>:<StaffReports inst={inst}/>;
}
