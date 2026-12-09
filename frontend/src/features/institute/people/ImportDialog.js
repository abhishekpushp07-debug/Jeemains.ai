import React,{useState} from 'react';
import {FileSpreadsheet} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Label} from '../../../components/ui/label';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';

const WHAT={new:['Will be added','is-good'],already_invited:['Already waiting (batch updated)','is-good'],already_in:['Already in your institute','is-skip'],
 repeat:['Same number twice','is-skip'],bad_number:['Not a mobile number','is-bad'],no_batch:['No such batch','is-bad']};

function Preview({pv}){
 return <div className="inst-preview" data-testid="import-preview">
  <div className="inst-preview-counts">{Object.entries(pv.counts).map(([k,n])=><span key={k} className={'inst-preview-count '+WHAT[k][1]} data-testid={'import-count-'+k}><b>{n}</b> {WHAT[k][0]}</span>)}</div>
  <div className="inst-preview-table"><table><thead><tr><th>Row</th><th>Number</th><th>Name</th><th>Batch</th><th>Result</th></tr></thead>
   <tbody>{pv.rows.map(r=><tr key={r.row} className={WHAT[r.status][1]}><td>{r.row}</td><td>{r.phone}</td><td>{r.name}</td><td>{r.batch||''}</td><td>{WHAT[r.status][0]}</td></tr>)}</tbody></table></div>
  {pv.total_rows>pv.rows.length&&<p className="inst-muted">Showing the first {pv.rows.length} of {pv.total_rows} rows.</p>}
 </div>;
}

// Excel or CSV list of students: read and checked first (duplicates, bad numbers, unknown batches); nothing is saved until "Add".
export function ImportDialog({iid,batches,onClose,onSaved}){
 const [batch,setBatch]=useState(batches.length===1?batches[0].id:''),[pv,setPv]=useState(null),[busy,setBusy]=useState(false);
 async function read(e){const f=e.target.files?.[0];e.target.value='';if(!f)return;setBusy(true);
  const form=new FormData();form.append('file',f);if(batch)form.append('batch_id',batch);
  try{setPv(await api(`/institutes/${iid}/people/import`,{method:'POST',body:form}));}catch(err){toast.error(err.message);}finally{setBusy(false);}}
 async function apply(){setBusy(true);try{const r=await post(`/institutes/${iid}/people/import/${pv.token}/apply`);toast.success(r.message);onSaved();onClose();}catch(err){toast.error(err.message);setBusy(false);}}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent className="inst-import-dialog" data-testid="import-dialog">
  <DialogHeader><DialogTitle>Add students from Excel</DialogTitle><DialogDescription>One student per row: mobile number, then name (optional), then batch name or join code (optional). A header row is fine.</DialogDescription></DialogHeader>
  {!pv&&<div className="inst-field"><Label>Batch for rows without one</Label>
   <Select value={batch} onValueChange={setBatch}><SelectTrigger aria-label="Batch for rows without one" data-testid="import-batch"><SelectValue placeholder="Choose a batch"/></SelectTrigger>
    <SelectContent>{batches.map(b=><SelectItem key={b.id} value={b.id} data-testid={'import-batch-'+b.id}>{b.name} · {b.course}</SelectItem>)}</SelectContent></Select></div>}
  {!pv&&<label className="inst-file" htmlFor="import-file"><FileSpreadsheet size={18} aria-hidden="true"/>{busy?'Reading…':'Choose .xlsx or .csv'}</label>}
  <input id="import-file" type="file" accept=".xlsx,.csv" className="sr-only" disabled={busy} onChange={read} data-testid="import-file"/>
  {pv&&<Preview pv={pv}/>}
  <DialogFooter>{pv&&<Button variant="outline" onClick={()=>setPv(null)} disabled={busy} data-testid="import-again">Choose another file</Button>}
   <Button className="btn btn-primary" onClick={apply} disabled={busy||!pv?.will_add} data-testid="import-apply">{pv?`Add ${pv.will_add} students`:'Add'}</Button></DialogFooter>
 </DialogContent></Dialog>;
}
