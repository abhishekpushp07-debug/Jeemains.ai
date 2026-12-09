import React,{useState} from 'react';
import {Send} from 'lucide-react';
import {post} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {BatchPicks,run} from '../people/peopleParts';
import {useBatchesFor} from '../drive/driveDialogs';
import {addDays,istToday} from '../timetable/ttParts';
import {Box,FileChoice,PaperChoice,PaperFields} from './giveFields';
import {KIND,PAPER,fromInput,toInput} from './workParts';

const KINDS=['notes','worksheet','dpp','test'];
const nextHalfHour=()=>toInput(Math.ceil(Date.now()/1800000)*1800+3600);
const defaults=(kind,plan)=>({minutes:kind==='test'?(plan?.minutes||60):0,solutions:kind==='test'?'after_close':'after_submit'});

function body(f){
 const b={kind:f.kind,title:f.title.trim(),note:f.note.trim(),batch_ids:f.batch_ids};
 if(!PAPER(f.kind))return {...b,file_id:f.file?.id};
 const p={...b,paper_id:f.paper_id,correct:Number(f.correct),wrong:Number(f.wrong),solutions:f.solutions,minutes:Number(f.minutes)||0};
 if(f.kind==='dpp')return {...p,due_at:fromInput(f.due)};
 return {...p,start_at:fromInput(f.start),start_window:Number(f.start_window)||15,...(f.solutions==='at_time'?{release_at:fromInput(f.release)}:{})};
}

export function GiveDialog({iid,role,paper,onClose,onGiven}){
 const batches=useBatchesFor(iid,role);
 const [f,setF]=useState({kind:paper?'dpp':'notes',title:paper?.title||'',note:'',batch_ids:[],file:null,paper_id:paper?.id||'',
  due:addDays(istToday(),1)+'T21:00',start:nextHalfHour(),start_window:15,correct:4,wrong:-1,release:'',...defaults(paper?'dpp':'notes',paper?.plan)});
 const [busy,setBusy]=useState(false);
 const set=v=>setF(p=>({...p,...v}));
 const ready=f.title.trim().length>=2&&f.batch_ids.length&&(PAPER(f.kind)?f.paper_id:f.file);
 async function go(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/releases`,body(f)),onGiven);setBusy(false);if(ok)onClose();}
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="wk-give-dialog">
  <DialogHeader><DialogTitle>Give work to batches</DialogTitle><DialogDescription>Students of these batches see it under Work.</DialogDescription></DialogHeader>
  <div className="inst-chips" role="group" aria-label="What to give">{KINDS.filter(k=>!paper||PAPER(k)).map(k=><button type="button" key={k} className={'inst-chip'+(f.kind===k?' is-on':'')} aria-pressed={f.kind===k}
   onClick={()=>set({kind:k,...defaults(k,paper?.plan)})} data-testid={'wk-kind-'+k}>{KIND[k].label}</button>)}</div>
  <Box label="Title" id="wk-title"><Input id="wk-title" value={f.title} maxLength={120} onChange={e=>set({title:e.target.value})} placeholder="e.g. Kinematics DPP 3" data-testid="wk-title"/></Box>
  <Box label="Batches">{batches?<BatchPicks batches={batches} value={f.batch_ids} onChange={v=>set({batch_ids:v})} testId="wk-batch"/>:<Loading/>}</Box>
  {PAPER(f.kind)?<>{!paper&&<PaperChoice iid={iid} value={f.paper_id} onChange={v=>set({paper_id:v})}/>}<PaperFields f={f} set={set} plan={paper?.plan} count={paper?.questions?.length}/></>
   :<FileChoice key={f.kind} iid={iid} value={f.file} onChange={v=>set({file:v})} worksheet={f.kind==='worksheet'}/>}
  <Box label="Note for students (optional)" id="wk-note"><Textarea id="wk-note" rows={2} maxLength={500} value={f.note} onChange={e=>set({note:e.target.value})} data-testid="wk-note"/></Box>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="wk-give-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={!ready||busy} data-testid="wk-give-save"><Send size={15}/>Give</Button></DialogFooter>
 </DialogContent></Dialog>;
}
