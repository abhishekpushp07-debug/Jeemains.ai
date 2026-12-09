import React,{useState} from 'react';
import {Link} from 'react-router-dom';
import {Check,Dumbbell,FileQuestion,RotateCcw,X} from 'lucide-react';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';

export const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});
export const DAY=d=>new Date(d+'T00:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short'});

function Practice({iid,it,onDone}){
 const [busy,setBusy]=useState(false);
 if(it.practice_paper_id)return <Link className="btn btn-outline fu-practice" to={`/institute/${iid}/papers?paper=${it.practice_paper_id}`} data-testid="fu-practice-open"><FileQuestion size={15}/>Open the practice paper</Link>;
 if(!it.can_practice||it.status!=='open')return null;
 async function make(){setBusy(true);await run(()=>post(`/institutes/${iid}/followups/${it.id}/practice`),onDone);setBusy(false);}
 return <Button variant="outline" className="fu-practice" disabled={busy} onClick={make} data-testid="fu-practice"><Dumbbell size={15}/>Make extra practice on {it.chapter}</Button>;
}

function History({it}){
 return <details className="fu-history" data-testid="fu-history"><summary>History</summary><ul>{it.history.map((h,i)=><li key={i}><small>{AT(h.at)} · {h.by}</small>{h.what}</li>)}</ul></details>;
}

export function FollowupDialog({iid,it,actions,onClose,onSaved}){
 const [f,setF]=useState({action:it.action||'',note:it.note||'',review_on:it.review_on||''}),[busy,setBusy]=useState(false);
 const set=v=>setF(o=>({...o,...v}));const shut=it.status!=='open';
 async function save(status){setBusy(true);
  const body={note:f.note,review_on:f.review_on,revision:it.revision,...(f.action?{action:f.action}:{}),...(status?{status}:{})};
  const ok=await run(()=>post(`/institutes/${iid}/followups/${it.id}`,body),onSaved);setBusy(false);if(ok&&status)onClose();}
 return <Dialog open onOpenChange={v=>{if(!v&&!busy)onClose();}}><DialogContent className="fu-dialog" data-testid="fu-dialog">
  <DialogHeader><DialogTitle data-testid="fu-dialog-title">{it.student.name}: {it.title}</DialogTitle>
   <DialogDescription>{[it.kind_name,it.batch,it.mine?'Yours':'Owner: '+it.owner].filter(Boolean).join(' · ')}</DialogDescription></DialogHeader>
  <ul className="fu-lines" data-testid="fu-lines">{it.lines.map((l,i)=><li key={i}>{l}</li>)}</ul>
  {!shut&&<div className="inst-subnav fu-actions" role="group" aria-label="Next action">{Object.entries(actions).map(([k,l])=>
   <button type="button" key={k} className={f.action===k?'is-on':''} aria-pressed={f.action===k} onClick={()=>set({action:k})} data-testid={'fu-action-'+k}>{l}</button>)}</div>}
  <div className="inst-field"><Label htmlFor="fu-note">Note</Label><Textarea id="fu-note" rows={2} maxLength={500} value={f.note} disabled={shut} placeholder="e.g. Called his mother; he was unwell." onChange={e=>set({note:e.target.value})} data-testid="fu-note"/></div>
  {!shut&&<div className="inst-field"><Label htmlFor="fu-review">Review on (optional)</Label><Input id="fu-review" type="date" value={f.review_on} onChange={e=>set({review_on:e.target.value})} data-testid="fu-review"/></div>}
  <Practice iid={iid} it={it} onDone={onSaved}/>
  <div className="inst-people-actions fu-buttons">{shut?<Button variant="outline" disabled={busy} onClick={()=>save('open')} data-testid="fu-reopen"><RotateCcw size={15}/>Open again</Button>:<>
   <Button className="btn btn-primary" disabled={busy} onClick={()=>save()} data-testid="fu-save">Save</Button>
   <Button variant="outline" disabled={busy||!f.note.trim()} onClick={()=>save('done')} data-testid="fu-done"><Check size={15}/>Mark done</Button>
   <Button variant="ghost" disabled={busy||!f.note.trim()} onClick={()=>save('dismissed')} data-testid="fu-dismiss"><X size={15}/>Dismiss</Button></>}</div>
  {!shut&&!f.note.trim()&&<p className="inst-muted inst-small" data-testid="fu-note-hint">Write a short note to mark it done or dismiss it.</p>}
  <History it={it}/>
 </DialogContent></Dialog>;
}
