import React,{useEffect,useState} from 'react';
import {Building2,Search,PauseCircle,PlayCircle,RotateCcw,SlidersHorizontal} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../lib/api';
import {Button} from '../../components/ui/button';
import {Input} from '../../components/ui/input';
import {Label} from '../../components/ui/label';
import {Switch} from '../../components/ui/switch';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../components/ui/dialog';
import {ErrorBox,Loading} from '../../components/Shared';
import {AdminCrumbs,AdminHeading,StatusChip} from '../../components/admin/AdminShared';
import {forgetInstituteState} from '../../lib/institute';
import '../../institute.css';

const MODES=[['off','Off','Nobody sees it. JeeLive looks exactly as today.'],['test','Test accounts','Only JeeLive test accounts can open it.'],
 ['chosen','Chosen numbers','Only the phone numbers below see the top bar item and can open it.'],['all','Everyone','The top bar item and the Home section show for everyone.']];
const phonesOf=t=>[...new Set((t.match(/[0-9]+/g)||[]).map(x=>x.slice(-10)))];
const gb=b=>(b/1024**3).toFixed(1)+' GB';
const num=v=>v===''||v===null||v===undefined?null:Number(v);

function SettingsPanel({value,onSaved}){
 const [f,setF]=useState({...value,students_max:value.students_max??'',phones:(value.phones||[]).join(', ')}),[busy,setBusy]=useState(false);
 const set=(k,v)=>setF(x=>({...x,[k]:v}));
 async function save(){setBusy(true);try{const r=await put('/admin/institutes/settings',{mode:f.mode,drive_gb:Number(f.drive_gb),ai_pages_month:Number(f.ai_pages_month),students_max:num(f.students_max),phones:phonesOf(f.phones)});forgetInstituteState();toast.success(r.message);onSaved();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <div className="admin-panel inst-admin-settings" data-testid="institutes-settings">
  <div className="inst-mode" role="radiogroup" aria-label="Run Your Institute switch">{MODES.map(([k,label,text])=><button key={k} type="button" role="radio" aria-checked={f.mode===k} className={'inst-mode-option'+(f.mode===k?' is-on':'')} onClick={()=>set('mode',k)} data-testid={'institutes-mode-'+k}><strong>{label}</strong><small>{text}</small></button>)}</div>
  {f.mode==='chosen'&&<div className="inst-field"><Label htmlFor="def-phones">Phone numbers that can see it (10 digits, comma between)</Label>
   <Input id="def-phones" inputMode="numeric" value={f.phones} onChange={e=>set('phones',e.target.value)} placeholder="7004186276" data-testid="institutes-phones"/>
   <small>Everyone else: no top bar item, no Home section, and every institute page answers “Not found”. Nothing is deleted.</small></div>}
  <div className="inst-admin-grid">
   <div className="inst-field"><Label htmlFor="def-drive">Drive space per institute (GB)</Label><Input id="def-drive" type="number" min="0.1" step="0.1" value={f.drive_gb} onChange={e=>set('drive_gb',e.target.value)} data-testid="institutes-default-drive"/></div>
   <div className="inst-field"><Label htmlFor="def-ai">AI pages per institute each month</Label><Input id="def-ai" type="number" min="0" step="1" value={f.ai_pages_month} onChange={e=>set('ai_pages_month',e.target.value)} data-testid="institutes-default-ai"/><small>0 = no AI spend. Machine cutting is always free.</small></div>
   <div className="inst-field"><Label htmlFor="def-students">Students per institute</Label><Input id="def-students" type="number" min="1" step="1" placeholder="No limit" value={f.students_max} onChange={e=>set('students_max',e.target.value)} data-testid="institutes-default-students"/></div>
  </div>
  <Button className="btn btn-primary" disabled={busy||!(Number(f.drive_gb)>0)} onClick={save} data-testid="institutes-settings-save">{busy?'Saving…':'Save'}</Button>
 </div>;
}

function PartsPanel({value,onSaved}){
 const [busy,setBusy]=useState('');
 async function flip(part,on){setBusy(part);try{const r=await put('/admin/institutes/parts',{part,on});forgetInstituteState();toast.success(r.message);onSaved();}catch(e){toast.error(e.message);}finally{setBusy('');}}
 return <div className="admin-panel" data-testid="institutes-parts">
  <h2>New parts</h2>
  <p className="master-hint">Each part stays Off until you turn it On. Off hides it from every institute; nothing they made is lost.</p>
  <div className="inst-parts">{Object.entries(value.part_names).map(([k,label])=><label key={k} className="inst-switch-row" data-testid={'institutes-part-'+k}>
   <Switch checked={!!value.parts[k]} disabled={busy===k} onCheckedChange={on=>flip(k,on)} aria-label={label} data-testid={'institutes-part-switch-'+k}/>
   <span><strong>{label}</strong><small data-testid={'institutes-part-state-'+k}>{value.parts[k]?'On':'Off'}</small></span></label>)}</div>
 </div>;
}

function LimitsDialog({inst,onClose,onSaved}){
 const own=inst.own_limits;
 const [f,setF]=useState({drive_gb:own.drive_bytes!=null?(own.drive_bytes/1024**3).toFixed(1):'',ai_pages_month:own.ai_pages_month??'',students_max:own.students_max??'',bank_papers_day:own.bank_papers_day??''}),[busy,setBusy]=useState(false);
 const set=(k,v)=>setF(x=>({...x,[k]:v}));
 async function save(){
  const use_default=[['drive_gb','drive_bytes'],['ai_pages_month','ai_pages_month'],['students_max','students_max'],['bank_papers_day','bank_papers_day']].filter(([k])=>f[k]==='').map(([,key])=>key);
  setBusy(true);try{const r=await put('/admin/institutes/'+inst.id+'/limits',{drive_gb:num(f.drive_gb),ai_pages_month:num(f.ai_pages_month),students_max:num(f.students_max),bank_papers_day:num(f.bank_papers_day),use_default});toast.success(r.message);onSaved();onClose();}catch(e){toast.error(e.message);}finally{setBusy(false);}
 }
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="institute-limits-dialog">
  <DialogHeader><DialogTitle>Limits for {inst.name}</DialogTitle><DialogDescription>Leave a box empty to use the default.</DialogDescription></DialogHeader>
  <div className="inst-field"><Label htmlFor="lim-drive">Drive space (GB)</Label><Input id="lim-drive" type="number" min="0.1" step="0.1" value={f.drive_gb} onChange={e=>set('drive_gb',e.target.value)} data-testid="institute-limit-drive"/></div>
  <div className="inst-field"><Label htmlFor="lim-ai">AI pages each month</Label><Input id="lim-ai" type="number" min="0" value={f.ai_pages_month} onChange={e=>set('ai_pages_month',e.target.value)} data-testid="institute-limit-ai"/></div>
  <div className="inst-field"><Label htmlFor="lim-students">Students</Label><Input id="lim-students" type="number" min="1" value={f.students_max} onChange={e=>set('students_max',e.target.value)} data-testid="institute-limit-students"/></div>
  <div className="inst-field"><Label htmlFor="lim-bank">Papers with JeeLive's questions a day</Label><Input id="lim-bank" type="number" min="0" placeholder={'Default '+inst.limits.bank_papers_day} value={f.bank_papers_day} onChange={e=>set('bank_papers_day',e.target.value)} data-testid="institute-limit-bank"/></div>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="institute-limits-cancel">Cancel</Button><Button className="btn btn-primary" onClick={save} disabled={busy} data-testid="institute-limits-save">Save limits</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function PauseDialog({inst,onClose,onSaved}){
 const [reason,setReason]=useState(''),[busy,setBusy]=useState(false);
 async function run(){setBusy(true);try{const r=await post('/admin/institutes/'+inst.id+'/suspend',{reason:reason.trim()});toast.success(r.message);onSaved();onClose();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent data-testid="institute-pause-dialog">
  <DialogHeader><DialogTitle>Pause {inst.name}?</DialogTitle><DialogDescription>Its members see a pause note until you open it again. Nothing is deleted.</DialogDescription></DialogHeader>
  <div className="inst-field"><Label htmlFor="pause-reason">Reason (kept in the audit)</Label><Input id="pause-reason" value={reason} maxLength={300} onChange={e=>setReason(e.target.value)} data-testid="institute-pause-reason"/></div>
  <DialogFooter><Button variant="outline" onClick={onClose} disabled={busy} data-testid="institute-pause-cancel">Cancel</Button><Button className="inst-danger-solid" onClick={run} disabled={busy||reason.trim().length<3} data-testid="institute-pause-confirm">Pause</Button></DialogFooter>
 </DialogContent></Dialog>;
}

const TONE={active:['live','Active'],suspended:['held','Paused'],deleted:['removed','Deleted']};
function Row({i,onChanged,onLimits,onPause}){
 const day=t=>new Date(t*1000).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'});
 async function run(path){try{const r=await post('/admin/institutes/'+i.id+path);toast.success(r.message);onChanged();}catch(e){toast.error(e.message);}}
 return <div className="inst-admin-row" data-testid={'institute-row-'+i.id}>
  <div className="inst-admin-main"><strong data-testid={'institute-row-name-'+i.id}>{i.name}</strong><StatusChip state={TONE[i.status][0]} label={TONE[i.status][1]} testId={'institute-row-status-'+i.id}/>
   <small>{i.city} · started {day(i.created_at)} · owner {i.owner.name}{i.owner.phone_last4?' ••'+i.owner.phone_last4:''}</small>
   {i.suspended&&<small className="inst-admin-reason">Paused: {i.suspended.reason}</small>}
   {i.deleted&&<small className="inst-admin-reason">Deleted by its owner · restorable until {day(i.deleted.purge_after)}</small>}</div>
  <div className="inst-admin-stats" data-testid={'institute-row-stats-'+i.id}><span><b>{i.counts.students||0}</b> students</span><span><b>{i.counts.staff||0}</b> staff</span><span><b>{i.stats.classes_week??'—'}</b> classes this week</span><span><b>{gb(i.usage.drive_bytes)}</b> of {gb(i.limits.drive_bytes)}</span><span><b>{i.usage.ai_pages_month}</b> of {i.limits.ai_pages_month} AI pages</span></div>
  <div className="inst-admin-actions">
   <Button variant="ghost" size="sm" onClick={()=>onLimits(i)} data-testid={'institute-limits-'+i.id}><SlidersHorizontal size={15}/>Limits</Button>
   {i.status==='active'&&<Button variant="ghost" size="sm" onClick={()=>onPause(i)} data-testid={'institute-pause-'+i.id}><PauseCircle size={15}/>Pause</Button>}
   {i.status==='suspended'&&<Button variant="ghost" size="sm" onClick={()=>run('/unsuspend')} data-testid={'institute-unpause-'+i.id}><PlayCircle size={15}/>Open again</Button>}
   {i.status==='deleted'&&<Button variant="ghost" size="sm" onClick={()=>run('/restore')} data-testid={'institute-admin-restore-'+i.id}><RotateCcw size={15}/>Restore</Button>}
  </div>
 </div>;
}

export default function AdminInstitutes(){
 const [over,setOver]=useState(null),[list,setList]=useState(null),[q,setQ]=useState(''),[status,setStatus]=useState('all'),[page,setPage]=useState(1),[error,setError]=useState(''),[reload,setReload]=useState(0),[limits,setLimits]=useState(null),[pause,setPause]=useState(null);
 const refresh=()=>setReload(v=>v+1);
 useEffect(()=>{api('/admin/institutes/overview').then(setOver).catch(e=>setError(e.message));},[reload]);
 useEffect(()=>{const c=new AbortController();const t=setTimeout(()=>api('/admin/institutes?'+new URLSearchParams({q,status,page:String(page)}),{signal:c.signal}).then(setList).catch(e=>{if(!c.signal.aborted)setError(e.message);}),250);return()=>{clearTimeout(t);c.abort();};},[q,status,page,reload]);
 const tot=over?.totals;
 return <div className="admin-page" data-testid="admin-institutes-page">
  <AdminCrumbs items={[{label:'Master',to:'/super-admin'},{label:'Institutes'}]}/>
  <AdminHeading testId="admin-institutes-title" title="Institutes" text="Run Your Institute for free: the switch, the default limits, and every institute with its usage. Institutes' papers, files and students' answers are never shown here." action={tot&&<span className="badge" data-testid="institutes-total"><Building2 size={15}/>{tot.institutes} institutes</span>}/>
  <ErrorBox error={error} retry={refresh}/>
  {!over?<Loading/>:<SettingsPanel key={JSON.stringify(over.settings)} value={over.settings} onSaved={refresh}/>}
  {over&&<PartsPanel value={over.settings} onSaved={refresh}/>}
  {tot&&<div className="inst-admin-totals" data-testid="institutes-totals"><span><b>{tot.active}</b> active</span><span><b>{tot.suspended}</b> paused</span><span><b>{tot.deleted}</b> deleted</span><span><b>{tot.students}</b> students</span><span><b>{tot.staff}</b> staff</span></div>}
  <div className="inst-admin-filters"><label className="student-search"><Search size={18} aria-hidden="true"/><Input type="search" placeholder="Search by name or city" maxLength={60} value={q} onChange={e=>{setQ(e.target.value);setPage(1);}} data-testid="institutes-search"/></label>
   <div className="inst-admin-status">{['all','active','suspended','deleted'].map(s=><Button key={s} size="sm" variant={status===s?'default':'outline'} onClick={()=>{setStatus(s);setPage(1);}} data-testid={'institutes-filter-'+s}>{s==='suspended'?'paused':s}</Button>)}</div></div>
  {!list?<Loading/>:<div className="admin-panel p-0 overflow-hidden" data-testid="institutes-list">{list.items.length?list.items.map(i=><Row key={i.id} i={i} onChanged={refresh} onLimits={setLimits} onPause={setPause}/>):<p className="inst-admin-empty" data-testid="institutes-empty">No institutes yet.</p>}</div>}
  {list?.pages>1&&<div className="flex items-center justify-between gap-3 mt-6"><Button variant="outline" disabled={page===1} onClick={()=>setPage(v=>v-1)} data-testid="institutes-prev">Previous</Button><span data-testid="institutes-page">{page} / {list.pages}</span><Button variant="outline" disabled={page>=list.pages} onClick={()=>setPage(v=>v+1)} data-testid="institutes-next">Next</Button></div>}
  {limits&&<LimitsDialog inst={limits} onClose={()=>setLimits(null)} onSaved={refresh}/>}
  {pause&&<PauseDialog inst={pause} onClose={()=>setPause(null)} onSaved={refresh}/>}
 </div>;
}
