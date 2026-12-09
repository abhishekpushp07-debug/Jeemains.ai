import React,{useCallback,useEffect,useState} from 'react';
import {FileSpreadsheet} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {Period,query} from '../reports/reportParts';
import {addDays,mondayOf} from '../timetable/ttParts';

const monthEnd=d=>{const [y,m]=d.split('-').map(Number);return new Date(Date.UTC(y,m,0)).toISOString().slice(0,10);};
const lastMonth=d=>{const [y,m]=d.split('-').map(Number);const p=new Date(Date.UTC(y,m-2,1)).toISOString().slice(0,10);return [p,monthEnd(p)];};
const SPANS={week:['This week',d=>[mondayOf(d),addDays(mondayOf(d),6)]],month:['This month',d=>[d.slice(0,8)+'01',monthEnd(d)]],last:['Last month',lastMonth]};

const COLS=[['held','Classes held'],['hours','Hours'],['ahead','Ahead'],['took_for_others','Took for others'],['covered_by_others','Covered by others'],
 ['leave_days','Leave days'],['cancelled','Cancelled'],['uncovered','Left uncovered'],['unmarked','Attendance not marked']];
const WARN=new Set(['uncovered','unmarked']);

function Cell({k,v,id}){return <td className={WARN.has(k)&&v?'rp-low':''} data-testid={`wl-${k}-${id}`}>{v}</td>;}

function Detail({r}){
 if(!r.subjects.length)return <span className="inst-muted">No classes held in this period.</span>;
 return <span data-testid={'wl-detail-'+r.id}>{r.subjects.map(s=>`${s.name} ${s.hours} h`).join(' · ')}<br/><small className="inst-muted">{r.batches.map(b=>`${b.name} ${b.classes}`).join(' · ')}</small></span>;
}

function Table({d}){
 const [open,setOpen]=useState('');
 return <div className="at-table-wrap"><table className="at-table wl-table" data-testid="wl-table"><thead><tr><th>Teacher</th>{COLS.map(([k,l])=><th key={k}>{l}</th>)}</tr></thead>
  <tbody>{d.rows.map(r=><React.Fragment key={r.id}><tr data-testid={'wl-row-'+r.id}>
   <td><button type="button" className="wl-name" aria-expanded={open===r.id} onClick={()=>setOpen(open===r.id?'':r.id)} data-testid={'wl-open-'+r.id}>{r.name}</button></td>
   {COLS.map(([k])=><Cell key={k} k={k} v={r[k]} id={r.id}/>)}</tr>
   {open===r.id&&<tr className="wl-more"><td colSpan={COLS.length+1}><Detail r={r}/></td></tr>}</React.Fragment>)}
   {d.all&&<tr className="rp-avg" data-testid="wl-totals"><td>All teachers</td>{COLS.map(([k])=><td key={k}>{d.totals[k]}</td>)}</tr>}</tbody></table></div>;
}

export default function WorkloadPage(){
 const {inst}=useInstitute();const manage=['owner','manager'].includes(inst.role);
 const [range,setRange]=useState(null),[d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>{if(!range)return;setD(null);setError('');api(`/institutes/${inst.id}/workload?${query(range)}`).then(setD).catch(e=>setError(e.message));},[inst.id,range]);
 useEffect(()=>{load();},[load]);
 async function excel(){setBusy(true);try{await downloadFile(`/institutes/${inst.id}/workload/excel?${query(range)}`,'Teacher workload.xlsx');}catch(e){toast.error(e.message);}setBusy(false);}
 return <div className="wk-page" data-testid="wl-page">
  <div className="dv-top"><h2 className="dv-h">{manage?'Teacher workload':'My workload'}</h2>
   {manage&&<Button variant="outline" disabled={!d||busy} onClick={excel} data-testid="wl-excel"><FileSpreadsheet size={15}/>{busy?'Making…':'Excel'}</Button>}</div>
  <Period value={range} onChange={setRange} initial="month" presets={SPANS} future testId="wl-period"/>
  <p className="inst-muted inst-small dv-rules">Held classes and hours count classes whose time is over; Ahead counts the rest of the period. Classes hidden by a holiday are left out. Substitute columns count every cover in the period. Tap a name for hours by subject and batch.</p>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&(d.rows.length?<Table d={d}/>:<p className="inst-muted dv-empty" data-testid="wl-empty">No teachers yet.</p>)}
 </div>;
}
