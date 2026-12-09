import React,{useCallback,useEffect,useState} from 'react';
import {Archive,Plus,Trash2} from 'lucide-react';
import {api,patch,post,put} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {run} from '../people/peopleParts';
import {DAY,rs} from './feeParts';

const ROW=()=>({label:'',due_on:'',amount:''});

function NewPlan({iid,onMade}){
 const [open,setOpen]=useState(false),[f,setF]=useState({name:'',scope:'batch',scope_id:''}),[rows,setRows]=useState([{...ROW(),label:'Instalment 1'}]),[opts,setOpts]=useState(null);
 useEffect(()=>{if(open&&!opts)api(`/institutes/${iid}/setup`).then(s=>setOpts({course:s.courses.filter(c=>c.status==='active'),batch:s.batches.filter(b=>b.status==='active')})).catch(()=>setOpts({course:[],batch:[]}));},[iid,open,opts]);
 const set=(i,v)=>setRows(r=>r.map((x,j)=>j===i?{...x,...v}:x));
 const total=rows.reduce((s,r)=>s+(Number(r.amount)||0),0);
 const ready=f.name.trim().length>=2&&f.scope_id&&rows.every(r=>r.label.trim()&&r.due_on&&Number(r.amount)>0);
 const save=()=>run(()=>post(`/institutes/${iid}/fees/plans`,{...f,name:f.name.trim(),instalments:rows.map(r=>({label:r.label.trim(),due_on:r.due_on,amount:Number(r.amount)}))}),()=>{setOpen(false);setF({name:'',scope:'batch',scope_id:''});setRows([{...ROW(),label:'Instalment 1'}]);onMade();});
 if(!open)return <div><Button className="btn btn-primary" onClick={()=>setOpen(true)} data-testid="fee-plan-new"><Plus size={15}/>New fee plan</Button></div>;
 return <div className="inst-card fe-plan-form" data-testid="fee-plan-form">
  <div className="inst-field"><Label htmlFor="fee-plan-name">Plan name</Label><Input id="fee-plan-name" maxLength={80} value={f.name} placeholder="e.g. JEE 2027 two-year" onChange={e=>setF(o=>({...o,name:e.target.value}))} data-testid="fee-plan-name"/></div>
  <div className="inst-subnav" role="group" aria-label="For">{['batch','course'].map(k=><button type="button" key={k} className={f.scope===k?'is-on':''} aria-pressed={f.scope===k} onClick={()=>setF(o=>({...o,scope:k,scope_id:''}))} data-testid={'fee-plan-scope-'+k}>For a {k}</button>)}</div>
  <select className="fe-select" value={f.scope_id} onChange={e=>setF(o=>({...o,scope_id:e.target.value}))} aria-label={'Choose a '+f.scope} data-testid="fee-plan-scope-id"><option value="">Choose a {f.scope}…</option>{(opts?.[f.scope]||[]).map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select>
  <ul className="fe-rows">{rows.map((r,i)=><li key={i} className="fe-pay-grid fe-row3" data-testid={'fee-plan-row-'+i}>
   <Input aria-label="Instalment name" maxLength={60} value={r.label} onChange={e=>set(i,{label:e.target.value})} data-testid={'fee-plan-row-label-'+i}/>
   <Input aria-label="Due date" type="date" value={r.due_on} onChange={e=>set(i,{due_on:e.target.value})} data-testid={'fee-plan-row-date-'+i}/>
   <Input aria-label="Amount in rupees" inputMode="decimal" placeholder="₹" value={r.amount} onChange={e=>set(i,{amount:e.target.value.replace(/[^0-9.]/g,'')})} data-testid={'fee-plan-row-amount-'+i}/>
   {rows.length>1&&<Button size="icon" variant="ghost" aria-label="Remove instalment" onClick={()=>setRows(x=>x.filter((_,j)=>j!==i))} data-testid={'fee-plan-row-remove-'+i}><Trash2 size={15}/></Button>}</li>)}</ul>
  <div className="inst-people-actions"><Button variant="outline" disabled={rows.length>=24} onClick={()=>setRows(x=>[...x,{...ROW(),label:'Instalment '+(x.length+1)}])} data-testid="fee-plan-row-add"><Plus size={15}/>Instalment</Button>
   <strong className="fe-big" data-testid="fee-plan-total">{rs(Math.round(total*100))}</strong></div>
  <div className="inst-people-actions"><Button className="btn btn-primary" disabled={!ready} onClick={save} data-testid="fee-plan-save">Save plan</Button><Button variant="ghost" onClick={()=>setOpen(false)} data-testid="fee-plan-cancel">Close</Button></div>
 </div>;
}

export function PlansPanel({iid}){
 const [d,setD]=useState(null),[err,setErr]=useState(null);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/plans`).then(v=>{setD(v);setErr(null);}).catch(setErr),[iid]);
 useEffect(()=>{load();},[load]);
 const archive=p=>run(()=>patch(`/institutes/${iid}/fees/plans/${p.id}`,{archived:p.status==='active',revision:p.revision}),load);
 if(err)return <ErrorBox error={err.message} retry={load}/>;
 if(!d)return <Loading/>;
 return <div className="fe-panel" data-testid="fee-plans">
  <NewPlan iid={iid} onMade={load}/>
  <p className="inst-muted inst-small">Add a plan to a student from People, then Fees. A student keeps his own copy, so changing a plan later never changes what he owes.</p>
  {d.items.length?<ul className="fe-plans">{d.items.map(p=><li key={p.id} className={'inst-card fe-plan'+(p.status!=='active'?' is-archived':'')} data-testid={'fee-plan-'+p.id}>
   <span><strong>{p.name}</strong><small>{p.scope==='course'?'Course':'Batch'}: {p.scope_name} · {p.instalments.length} instalments · {p.students} student{p.students===1?'':'s'}{p.status!=='active'?' · archived':''}</small>
    <small>{p.instalments.map(i=>`${i.label} ${rs(i.amount)} by ${DAY(i.due_on)}`).join(' · ')}</small></span>
   <strong className="fe-big">{rs(p.total)}</strong>
   <Button size="sm" variant="ghost" onClick={()=>archive(p)} data-testid={'fee-plan-archive-'+p.id}><Archive size={14}/>{p.status==='active'?'Archive':'Bring back'}</Button></li>)}</ul>
   :<p className="inst-card inst-muted fe-none" data-testid="fee-plans-none">No fee plans yet.</p>}
 </div>;
}

export function SettingsPanel({iid}){
 const [f,setF]=useState(null),[err,setErr]=useState(null),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/settings`).then(v=>{setF(v);setErr(null);}).catch(setErr),[iid]);
 useEffect(()=>{load();},[load]);
 if(err)return <ErrorBox error={err.message} retry={load}/>;
 if(!f)return <Loading/>;
 const set=v=>setF(o=>({...o,...v}));
 async function save(){setBusy(true);await run(()=>put(`/institutes/${iid}/fees/settings`,{prefix:f.prefix,gst_on:f.gst_on,gstin:f.gstin,gst_rate:Number(f.gst_rate)||0,gst_inclusive:f.gst_inclusive,address:f.address}),load);setBusy(false);}
 return <div className="inst-card fe-panel fe-settings" data-testid="fee-settings">
  <div className="inst-field"><Label htmlFor="fee-prefix">Receipt code</Label><Input id="fee-prefix" maxLength={8} value={f.prefix} onChange={e=>set({prefix:e.target.value.replace(/[^A-Za-z0-9]/g,'').toUpperCase()})} data-testid="fee-settings-prefix"/>
   <small className="inst-muted" data-testid="fee-settings-next">Next receipt: {f.prefix}/{f.year}/{String(f.next_number).padStart(4,'0')}. Numbers start again at 0001 each April.</small></div>
  <div className="inst-field"><Label htmlFor="fee-address">Address on receipts (optional)</Label><Input id="fee-address" maxLength={200} value={f.address} onChange={e=>set({address:e.target.value})} data-testid="fee-settings-address"/></div>
  <div className="inst-subnav" role="group" aria-label="Receipts">{[[false,'Plain receipts'],[true,'GST receipts']].map(([v,l])=><button type="button" key={l} className={f.gst_on===v?'is-on':''} aria-pressed={f.gst_on===v} onClick={()=>set({gst_on:v})} data-testid={'fee-settings-gst-'+(v?'on':'off')}>{l}</button>)}</div>
  {f.gst_on&&<><div className="fe-pay-grid"><div className="inst-field"><Label htmlFor="fee-gstin">GSTIN</Label><Input id="fee-gstin" maxLength={15} value={f.gstin} onChange={e=>set({gstin:e.target.value.toUpperCase()})} data-testid="fee-settings-gstin"/></div>
    <div className="inst-field"><Label htmlFor="fee-rate">GST rate %</Label><Input id="fee-rate" inputMode="decimal" value={f.gst_rate} onChange={e=>set({gst_rate:e.target.value.replace(/[^0-9.]/g,'')})} data-testid="fee-settings-rate"/></div></div>
   <div className="inst-subnav" role="group" aria-label="Fee amounts">{[[true,'Fees include GST'],[false,'GST is added on top']].map(([v,l])=><button type="button" key={l} className={f.gst_inclusive===v?'is-on':''} aria-pressed={f.gst_inclusive===v} onClick={()=>set({gst_inclusive:v})} data-testid={'fee-settings-inclusive-'+(v?'yes':'no')}>{l}</button>)}</div>
   <p className="inst-muted inst-small">Your institute is responsible for its tax figures. Receipts show CGST and SGST, half each.</p></>}
  <Button className="btn btn-primary" disabled={busy||f.prefix.length<2} onClick={save} data-testid="fee-settings-save">Save</Button>
 </div>;
}
