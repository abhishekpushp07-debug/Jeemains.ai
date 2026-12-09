import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Plus} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {useInstitute} from '../instituteContext';
import {run} from '../people/peopleParts';
import {Box} from '../work/giveFields';
import {PaperEditor} from './PaperEditor';

function NewPaper({iid,onClose,onMade}){
 const [title,setTitle]=useState(''),[busy,setBusy]=useState(false);
 async function go(e){e.preventDefault();setBusy(true);let made=null;
  const ok=await run(async()=>{made=await post(`/institutes/${iid}/papers`,{title:title.trim()});return made;});setBusy(false);if(ok)onMade(made.item.id);}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="dv-dialog" data-testid="pp-new-dialog">
  <DialogHeader><DialogTitle>New paper</DialogTitle><DialogDescription>Only your institute's staff see it. Give it to batches as a DPP or a timed test when it is ready.</DialogDescription></DialogHeader>
  <form id="pp-new-form" onSubmit={go}><Box label="Name" id="pp-new-title"><Input id="pp-new-title" autoFocus value={title} maxLength={120} onChange={e=>setTitle(e.target.value)} placeholder="e.g. Kinematics DPP 3" data-testid="pp-new-title"/></Box></form>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="pp-new-cancel">Cancel</Button>
   <Button className="btn btn-primary" type="submit" form="pp-new-form" disabled={title.trim().length<2||busy} data-testid="pp-new-save">Make paper</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function PaperRow({p,onOpen}){
 const bits=[`${p.questions} question${p.questions===1?'':'s'}`,p.subjects.join(', '),p.mine?'By you':'By '+p.by.name,p.released?`Given ${p.released} time${p.released===1?'':'s'}`:''];
 return <li><button type="button" className="wk-row" onClick={()=>onOpen(p.id)} data-testid={'pp-paper-'+p.id}>
  <span className="wk-row-main"><strong>{p.title}</strong><small>{bits.filter(Boolean).join(' · ')}</small></span>
  {p.to_fix>0&&<span className="wk-state is-missed" data-testid={'pp-paper-fix-'+p.id}>{p.to_fix} to fix</span>}
 </button></li>;
}

export default function PapersPage(){
 const {inst}=useInstitute();const [params,setParams]=useSearchParams();const pid=params.get('paper');
 const [data,setData]=useState(null),[error,setError]=useState(''),[make,setMake]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/papers`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id]);
 useEffect(()=>{if(!pid)load();},[load,pid]);
 if(pid)return <PaperEditor iid={inst.id} role={inst.role} pid={pid} onBack={()=>setParams({})}/>;
 return <div className="wk-page" data-testid="papers-page">
  <div className="dv-top"><h2 className="dv-h">Papers</h2><Button className="btn btn-primary" onClick={()=>setMake(true)} data-testid="pp-new"><Plus size={16}/>New paper</Button></div>
  <p className="inst-muted inst-small dv-rules">Write questions one by one or paste a whole typed paper. Single-correct options and whole-number answers, with pictures. Papers stay private to your institute.</p>
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="pp-empty">No papers yet.</p>}
  {data?.items.length>0&&<ul className="wk-list" data-testid="pp-list">{data.items.map(p=><PaperRow key={p.id} p={p} onOpen={id=>setParams({paper:id})}/>)}</ul>}
  {make&&<NewPaper iid={inst.id} onClose={()=>setMake(false)} onMade={id=>{setMake(false);setParams({paper:id});}}/>}
 </div>;
}
