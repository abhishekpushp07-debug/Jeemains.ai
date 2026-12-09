import React,{useCallback,useEffect,useRef,useState} from 'react';
import {FileText,Upload} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {openFile} from '../drive/driveParts';
import {run} from '../people/peopleParts';
import {istAt} from '../work/workParts';
import {ACCEPT,HwFiles,StateTag,refuse,sendHomeworkFile} from './hwFiles';

function Picker({iid,hid,room,onSent}){
 const input=useRef(null);const [sending,setSending]=useState('');
 async function pick(list){
  const chosen=Array.from(list||[]).slice(0,room);
  for(const f of chosen){
   const why=refuse(f);if(why){toast.error(why);continue;}
   try{setSending(`Sending ${f.name}…`);await sendHomeworkFile(iid,hid,f,p=>setSending(`Sending ${f.name}… ${Math.round(p*100)}%`));}
   catch(e){toast.error(e.message);}
  }
  setSending('');if(input.current)input.current.value='';onSent();
 }
 return <div className="hw-picker">
  <input ref={input} type="file" accept={ACCEPT} multiple hidden onChange={e=>pick(e.target.files)} data-testid="hw-pick-input"/>
  <Button variant="outline" disabled={!!sending||room<1} onClick={()=>input.current?.click()} data-testid="hw-pick"><Upload size={15}/>Add photos or a PDF</Button>
  <small className="inst-muted" data-testid="hw-pick-status" aria-live="polite">{sending||(room<1?'10 files is the most at a time.':'Photos are made lighter before they go. Up to 10 files, 15 MB each.')}</small>
 </div>;
}

function HandIn({iid,hid,onClose,onDone}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[keep,setKeep]=useState(null),[note,setNote]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/homework/mine/${hid}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,hid]);
 useEffect(()=>{load();},[load]);
 useEffect(()=>{if(d&&keep===null){setKeep(d.hand_in?.status==='handed'?d.hand_in.files.map(f=>f.id):[]);setNote(d.hand_in?.status==='handed'?d.hand_in.note||'':'');}},[d,keep]);
 const h=d?.item,s=d?.hand_in,kept=(s?.files||[]).filter(f=>(keep||[]).includes(f.id)),all=[...kept,...(d?.drafts||[])];
 const remove=f=>kept.some(k=>k.id===f.id)?setKeep(k=>k.filter(i=>i!==f.id)):run(()=>post(`/institutes/${iid}/homework/mine/${hid}/files/${f.id}/remove`),load);
 async function go(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/homework/mine/${hid}/hand-in`,{file_ids:all.map(f=>f.id),note}),onDone);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="hw-hand-dialog">
  <DialogHeader><DialogTitle>{h?.title||'Homework'}</DialogTitle><DialogDescription>{h?`Due ${istAt(h.due_at)}${h.out_of?` · out of ${h.out_of}`:''}`:''}</DialogDescription></DialogHeader>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&<>
   {h.note&&<p className="wk-note" data-testid="hw-hand-note">{h.note}</p>}
   {h.file&&<Button variant="outline" onClick={()=>openFile(iid,h.file)} data-testid="hw-hand-question"><FileText size={15}/>Open {h.file.name}</Button>}
   {s&&s.status!=='handed'&&<div className="hw-result" data-testid="hw-hand-result"><StateTag s={s.status} late={s.late} testId="hw-hand-state"/>
    {s.marks!=null&&<strong data-testid="hw-hand-marks">{s.marks} / {h.out_of}</strong>}{s.comment&&<p className="wk-note" data-testid="hw-hand-comment">{s.comment}</p>}
    <HwFiles iid={iid} items={s.files} testId="hw-hand-old"/></div>}
   {d.why_not?<p className="inst-muted" data-testid="hw-hand-closed">{d.why_not}</p>:<>
    <h4 className="hw-h">{s?.status==='handed'?'Your hand-in (you can change it until it is checked)':s?.status==='redo'?'Your redo':'Your work'}</h4>
    <HwFiles iid={iid} items={all} onRemove={remove} testId="hw-hand-files"/>
    <Picker iid={iid} hid={hid} room={d.files_max-all.length} onSent={load}/>
    <Textarea rows={2} maxLength={500} value={note} onChange={e=>setNote(e.target.value)} placeholder="A note for your teacher (optional)" aria-label="A note for your teacher" data-testid="hw-hand-text"/>
   </>}
  </>}
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="hw-hand-close">Close</Button>
   {d&&!d.why_not&&<Button className="btn btn-primary" onClick={go} disabled={busy||!all.length} data-testid="hw-hand-save">Hand in {all.length?`${all.length} file${all.length===1?'':'s'}`:''}</Button>}</DialogFooter>
 </DialogContent></Dialog>;
}

function Card({r,onOpen}){
 const act=r.state==='to_do'||r.state==='late'?'Hand in':r.state==='redo'?'Redo':r.state==='handed'?'Change':'Open';
 return <li className="wk-card" data-testid={'hw-item-'+r.id}>
  <div className="wk-card-head"><span className="wk-kind">Homework</span><StateTag s={r.state} late={r.handed_late} testId={'hw-state-'+r.id}/></div>
  <strong className="wk-title">{r.title}</strong>
  <span className="wk-sub">Due {istAt(r.due_at)}{r.out_of?` · out of ${r.out_of}`:''}</span>
  {r.marks!=null&&<p className="wk-score" data-testid={'hw-marks-'+r.id}>{r.marks}<small> / {r.out_of}</small></p>}
  {r.comment&&<p className="wk-note" data-testid={'hw-comment-'+r.id}>{r.comment}</p>}
  <div className="wk-actions"><Button className={r.state==='checked'||r.state==='missed'?'':'btn btn-primary'} variant={r.state==='checked'||r.state==='missed'?'outline':'default'} onClick={()=>onOpen(r.id)} data-testid={'hw-act-'+r.id}>{act}</Button></div>
 </li>;
}

export function MyHomework({iid}){
 const [data,setData]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null);
 const load=useCallback(()=>api(`/institutes/${iid}/homework/mine`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{load();},[load]);
 return <div className="wk-page" data-testid="hw-mine">
  <h2 className="dv-h">Your homework</h2>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="hw-mine-empty">No homework for your batch yet.</p>}
  {data?.items.length>0&&<ul className="wk-cards" data-testid="hw-mine-list">{data.items.map(r=><Card key={r.id} r={r} onOpen={setOpen}/>)}</ul>}
  {open&&<HandIn iid={iid} hid={open} onClose={()=>setOpen(null)} onDone={load}/>}
 </div>;
}
