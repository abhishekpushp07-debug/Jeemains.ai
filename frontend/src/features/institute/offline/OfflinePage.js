import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Plus,Trash2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {useInstitute} from '../instituteContext';
import {BatchPicks,run} from '../people/peopleParts';
import {useBatchesFor} from '../drive/driveDialogs';
import {istToday} from '../timetable/ttParts';
import {Box} from '../work/giveFields';
import {OfflineDetail} from './offlineDetail';

export const DAY=d=>new Date(d+'T00:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'});

function AddTest({iid,role,onClose,onAdded}){
 const batches=useBatchesFor(iid,role);
 const [f,setF]=useState({title:'',held_on:istToday(),batch_ids:[],subjects:[{name:'Physics',max:100},{name:'Chemistry',max:100},{name:'Maths',max:100}]});
 const [busy,setBusy]=useState(false);const set=v=>setF(p=>({...p,...v}));
 const sub=(i,v)=>set({subjects:f.subjects.map((s,j)=>j===i?{...s,...v}:s)});
 const ready=f.title.trim().length>=2&&f.batch_ids.length&&f.subjects.length&&f.subjects.every(s=>s.name.trim()&&Number(s.max)>0);
 async function go(){setBusy(true);let id=null;
  const ok=await run(async()=>{const r=await post(`/institutes/${iid}/offline`,{...f,title:f.title.trim(),subjects:f.subjects.map(s=>({name:s.name.trim(),max:Number(s.max)}))});id=r.item.id;return r;});
  setBusy(false);if(ok){onClose();onAdded(id);}}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="of-add-dialog">
  <DialogHeader><DialogTitle>Add an offline test</DialogTitle><DialogDescription>A test taken on paper or OMR. Fill its marks next; students see nothing until you publish.</DialogDescription></DialogHeader>
  <Box label="Title" id="of-title"><Input id="of-title" value={f.title} maxLength={120} onChange={e=>set({title:e.target.value})} placeholder="e.g. Unit test 3 (OMR)" data-testid="of-title"/></Box>
  <Box label="Held on" id="of-date"><Input id="of-date" type="date" max={istToday()} value={f.held_on} onChange={e=>set({held_on:e.target.value})} data-testid="of-date"/></Box>
  <Box label="Batches">{batches?<BatchPicks batches={batches} value={f.batch_ids} onChange={v=>set({batch_ids:v})} testId="of-batch"/>:<Loading/>}</Box>
  <div className="inst-field"><span className="of-label">Subjects and full marks</span>
   {f.subjects.map((s,i)=><div key={i} className="of-sub-row" data-testid={'of-sub-'+i}>
    <Input value={s.name} maxLength={40} onChange={e=>sub(i,{name:e.target.value})} aria-label={'Subject '+(i+1)} data-testid={'of-sub-name-'+i}/>
    <Input type="number" min="1" max="1000" value={s.max} onChange={e=>sub(i,{max:e.target.value})} aria-label={'Full marks '+(i+1)} data-testid={'of-sub-max-'+i}/>
    <Button size="icon" variant="ghost" disabled={f.subjects.length<2} onClick={()=>set({subjects:f.subjects.filter((_,j)=>j!==i)})} aria-label="Remove subject" data-testid={'of-sub-remove-'+i}><Trash2 size={15}/></Button></div>)}
   {f.subjects.length<8&&<Button size="sm" variant="outline" className="hw-attach" onClick={()=>set({subjects:[...f.subjects,{name:'',max:100}]})} data-testid="of-sub-add"><Plus size={14}/>Subject</Button>}
   <small>For an OMR sheet with one score, keep one subject named Total.</small></div>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="of-add-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={!ready||busy} data-testid="of-add-save">Add test</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function StaffOffline({inst}){
 const [params,setParams]=useSearchParams();const item=params.get('item');
 const [data,setData]=useState(null),[error,setError]=useState(''),[add,setAdd]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/offline`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id]);
 useEffect(()=>{if(!item)load();},[load,item]);
 if(item)return <OfflineDetail iid={inst.id} id={item} onBack={()=>setParams({})}/>;
 return <div className="wk-page" data-testid="of-page">
  <div className="dv-top"><h2 className="dv-h">Offline tests</h2><Button className="btn btn-primary" onClick={()=>setAdd(true)} data-testid="of-add"><Plus size={16}/>Add a test</Button></div>
  <p className="inst-muted inst-small dv-rules">Marks of paper and OMR tests: from an Excel sheet or typed in. Ranks stay inside your institute. Makeup tests for online DPPs and tests are under Work.</p>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="of-empty">No offline tests yet.</p>}
  {data?.items.length>0&&<ul className="wk-list" data-testid="of-list">{data.items.map(t=><li key={t.id}><button type="button" className="wk-row" onClick={()=>setParams({item:t.id})} data-testid={'of-row-'+t.id}>
   <span className="wk-row-main"><strong>{t.title}</strong><small>{[t.batches.join(', '),DAY(t.held_on),'out of '+t.out_of].join(' · ')}</small></span>
   <span className={'wk-state '+(t.published?'is-done':'')} data-testid={'of-row-state-'+t.id}>{t.published?'Published':'Not published'}</span>
   <span className="wk-count"><b>{t.entered}/{t.students}</b><small>marks in</small></span></button></li>)}</ul>}
  {add&&<AddTest iid={inst.id} role={inst.role} onClose={()=>setAdd(false)} onAdded={id=>setParams({item:id})}/>}
 </div>;
}

export function OfflineResults({items,testId}){
 if(!items.length)return <p className="inst-muted" data-testid={testId+'-none'}>No offline test results yet.</p>;
 return <ul className="pc-list" data-testid={testId}>{items.map(r=><li key={r.id} data-testid={testId+'-'+r.id}><span><strong>{r.title}</strong>
  <small>{DAY(r.held_on)}{r.absent?' · absent':r.subjects.length>1?' · '+r.subjects.map((s,i)=>`${s.name} ${r.marks[i]}`).join(', '):''}{r.makeup?' · makeup':''}</small></span>
  <span className="pc-score">{r.absent?<b>Absent</b>:<><b data-testid={testId+'-total-'+r.id}>{r.total} / {r.out_of}</b>
   <small data-testid={testId+'-rank-'+r.id}>Rank {r.rank} of {r.of}{r.batch_of>1&&r.batch_of!==r.of?` · ${r.batch_rank} of ${r.batch_of} in batch`:''}</small></>}</span></li>)}</ul>;
}

function MyOffline({iid}){
 const [data,setData]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/offline/mine`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{load();},[load]);
 return <div className="wk-page" data-testid="of-mine"><h2 className="dv-h">Offline test results</h2>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&<section className="inst-card cv-card"><OfflineResults items={data.items} testId="of-mine-list"/></section>}</div>;
}

export default function OfflinePage(){
 const {inst}=useInstitute();
 return inst.role==='student'?<MyOffline iid={inst.id}/>:<StaffOffline inst={inst}/>;
}
