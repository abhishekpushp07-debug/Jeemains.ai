import React,{useCallback,useEffect,useRef,useState} from 'react';
import {ArrowLeft,Download,Eye,EyeOff,FileSpreadsheet,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile,post,put} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {Checkbox} from '../../../components/ui/checkbox';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';

const DAY=d=>new Date(d+'T00:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'});
const WHY={not_found:'No such student in these batches',repeat:'Same student twice',empty:'No marks',bad_marks:'Marks not right'};

function SheetDialog({iid,t,pv,onClose,onSaved}){
 const ok=pv.rows.filter(r=>r.status==='ok'),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);const done=await run(()=>put(`/institutes/${iid}/offline/${t.id}/marks`,{rows:ok.map(r=>({user_id:r.user_id,marks:r.marks||[],absent:r.absent}))}),onSaved);setBusy(false);if(done)onClose();}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="inst-import-dialog" data-testid="of-sheet-dialog">
  <DialogHeader><DialogTitle>Check the sheet</DialogTitle><DialogDescription>{pv.summary.ok} ready ({pv.summary.absent} absent) · {pv.summary.problems} with a problem · {pv.summary.missing} students not in the sheet. Nothing is saved yet.</DialogDescription></DialogHeader>
  <div className="at-table-wrap of-sheet"><table className="at-table" data-testid="of-sheet-rows"><thead><tr><th>Row</th><th>Student</th><th className="of-why">Marks</th><th className="of-why"></th></tr></thead>
   <tbody>{pv.rows.map(r=>{const why=r.status==='ok'?(r.absent?'Absent':r.blank_as_zero?'Blank counted as 0':'Ready'):(r.why||WHY[r.status]);
    const mk=r.status!=='ok'||r.absent?'':r.marks.join(' + ');
    return <tr key={r.row} className={r.status==='ok'?'':'is-bad'} data-testid={'of-sheet-row-'+r.row}><td>{r.row}</td><td>{r.name||'–'}<small className="of-why-sm" data-testid={'of-sheet-status-sm-'+r.row}>{[mk,why].filter(Boolean).join(' · ')}</small></td>
    <td className="of-why">{mk||'–'}</td><td className="of-why" data-testid={'of-sheet-status-'+r.row}>{why}</td></tr>;})}</tbody></table></div>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="of-sheet-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={save} disabled={busy||!ok.length} data-testid="of-sheet-save">Save {ok.length} row{ok.length===1?'':'s'}</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function MarksTable({t,rows,edit,setEdit,canChange}){
 const val=(s,i)=>edit[s.id]?.marks?.[i]??(s.marks?.[i]??'');
 const absent=s=>edit[s.id]?.absent??s.absent;
 const change=(s,v)=>setEdit(e=>({...e,[s.id]:{marks:t.subjects.map((_,i)=>val(s,i)),absent:absent(s),...e[s.id],...v}}));
 if(!rows.length)return <p className="inst-muted" data-testid="of-no-students">No students in these batches yet.</p>;
 return <div className="at-table-wrap"><table className="at-table of-table" data-testid="of-students"><thead><tr><th>Rank</th><th>Name</th><th>Batch</th>
  {t.subjects.map(s=><th key={s.name}>{s.name}<small> /{s.max}</small></th>)}<th>Total</th><th>Absent</th></tr></thead>
  <tbody>{rows.map(s=><tr key={s.id} data-testid={'of-student-'+s.id}><td data-testid={'of-rank-'+s.id}>{s.rank??'–'}</td>
   <td>{s.name}<small className="inst-muted"> {s.code}</small>{s.makeup&&<small className="wk-state is-open"> makeup</small>}</td><td>{s.batch}</td>
   {t.subjects.map((sub,i)=><td key={sub.name}>{canChange?<Input className="of-mark" inputMode="decimal" disabled={absent(s)} value={absent(s)?'':val(s,i)}
    onChange={e=>change(s,{marks:t.subjects.map((_,j)=>j===i?e.target.value.replace(/[^0-9.-]/g,''):val(s,j))})} aria-label={`${sub.name} for ${s.name}`} data-testid={`of-mark-${s.id}-${i}`}/>:(s.marks?.[i]??'–')}</td>)}
   <td data-testid={'of-total-'+s.id}>{s.absent?'–':s.total??'–'}</td>
   <td>{canChange?<Checkbox checked={!!absent(s)} onCheckedChange={v=>change(s,{absent:!!v})} aria-label={'Absent: '+s.name} data-testid={'of-absent-'+s.id}/>:s.absent?'Yes':''}</td></tr>)}</tbody></table></div>;
}

export function OfflineDetail({iid,id,onBack}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[edit,setEdit]=useState({}),[pv,setPv]=useState(null),[ask,setAsk]=useState(false),[busy,setBusy]=useState(false);
 const file=useRef(null);
 const load=useCallback(()=>api(`/institutes/${iid}/offline/${id}`).then(v=>{setD(v);setEdit({});setError('');}).catch(e=>setError(e.message)),[iid,id]);
 useEffect(()=>{load();},[load]);
 const back=<Button variant="ghost" className="wk-back" onClick={onBack} data-testid="of-back"><ArrowLeft size={16}/>All offline tests</Button>;
 if(!d)return <div className="wk-page">{back}<ErrorBox error={error} retry={load}/>{!error&&<Loading/>}</div>;
 const t=d.item,changed=Object.entries(edit);
 async function read(e){const f=e.target.files?.[0];e.target.value='';if(!f)return;const form=new FormData();form.append('file',f);
  try{setPv(await api(`/institutes/${iid}/offline/${id}/sheet`,{method:'POST',body:form}));}catch(err){toast.error(err.message);}}
 async function save(){setBusy(true);await run(()=>put(`/institutes/${iid}/offline/${id}/marks`,{rows:changed.map(([uid,v])=>({user_id:uid,absent:!!v.absent,marks:v.absent?[]:v.marks.map(x=>x===''?null:Number(x))}))}),load);setBusy(false);}
 async function remove(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/offline/${id}/take-back`));setBusy(false);setAsk(false);if(ok)onBack();}
 return <div className="wk-page" data-testid="of-detail">
  {back}
  <div className="wk-head"><h2 data-testid="of-detail-title">{t.title}</h2><p className="wk-sub">{[t.batches.join(', '),DAY(t.held_on),t.subjects.map(s=>`${s.name} ${s.max}`).join(' + ')+' = '+t.out_of].join(' · ')}</p></div>
  <div className="wk-actions">
   <Button variant="outline" onClick={()=>downloadFile(`/institutes/${iid}/offline/${id}/template`,`${t.title} marks.xlsx`).catch(e=>toast.error(e.message))} data-testid="of-template"><Download size={15}/>Marks sheet</Button>
   {d.can_change&&<><input ref={file} type="file" accept=".xlsx,.csv" hidden onChange={read} data-testid="of-sheet-input"/>
    <Button variant="outline" onClick={()=>file.current?.click()} data-testid="of-sheet"><FileSpreadsheet size={15}/>Read a filled sheet</Button>
    <Button className={t.published?'':'btn btn-primary'} variant={t.published?'outline':'default'} disabled={busy} onClick={()=>run(()=>post(`/institutes/${iid}/offline/${id}/publish`,{on:!t.published}),load)} data-testid="of-publish">
     {t.published?<><EyeOff size={15}/>Hide from students</>:<><Eye size={15}/>Publish to students</>}</Button>
    <Button variant="ghost" onClick={()=>setAsk(true)} data-testid="of-remove"><Trash2 size={15}/>Remove</Button></>}
  </div>
  <div className="wk-stats" data-testid="of-stats"><span><b>{d.stats.entered}</b> marks in</span><span><b>{d.stats.absent}</b> absent</span><span><b>{d.stats.average??'–'}</b> average</span><span><b>{d.stats.top??'–'}</b> top</span>
   <span className={'wk-state '+(t.published?'is-done':'')} data-testid="of-detail-state">{t.published?'Published':'Not published'}</span></div>
  <MarksTable t={t} rows={d.students} edit={edit} setEdit={setEdit} canChange={d.can_change}/>
  {changed.length>0&&<div className="of-savebar" data-testid="of-savebar"><span>{changed.length} changed</span><Button variant="ghost" onClick={()=>setEdit({})} data-testid="of-undo">Undo</Button>
   <Button className="btn btn-primary" disabled={busy} onClick={save} data-testid="of-save">Save marks</Button></div>}
  {pv&&<SheetDialog iid={iid} t={t} pv={pv} onClose={()=>setPv(null)} onSaved={load}/>}
  <Confirm open={ask} onClose={()=>setAsk(false)} busy={busy} onConfirm={remove} title={`Remove "${t.title}"?`} button="Remove">Students and parents stop seeing it. Its marks stay saved in your records.</Confirm>
 </div>;
}
