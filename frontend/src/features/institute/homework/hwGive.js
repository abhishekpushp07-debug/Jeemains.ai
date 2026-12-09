import React,{useState} from 'react';
import {Paperclip,Send} from 'lucide-react';
import {post} from '../../../lib/api';
import {Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Checkbox} from '../../../components/ui/checkbox';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {BatchPicks,run} from '../people/peopleParts';
import {useBatchesFor} from '../drive/driveDialogs';
import {addDays,istToday} from '../timetable/ttParts';
import {Box,FileChoice} from '../work/giveFields';
import {fromInput} from '../work/workParts';

export function GiveHomework({iid,role,onClose,onGiven}){
 const batches=useBatchesFor(iid,role);
 const [f,setF]=useState({title:'',note:'',batch_ids:[],due:addDays(istToday(),1)+'T21:00',out_of:10,late:true,file:null,attach:false});
 const [busy,setBusy]=useState(false);
 const set=v=>setF(p=>({...p,...v}));
 const out=Number(f.out_of);
 const ready=f.title.trim().length>=2&&f.batch_ids.length&&f.due&&Number.isInteger(out)&&out>=0&&out<=100;
 async function go(){
  setBusy(true);
  const ok=await run(()=>post(`/institutes/${iid}/homework`,{title:f.title.trim(),note:f.note.trim(),batch_ids:f.batch_ids,due_at:fromInput(f.due),out_of:out,late:f.late,file_id:f.file?.id||null}),onGiven);
  setBusy(false);if(ok)onClose();
 }
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="hw-give-dialog">
  <DialogHeader><DialogTitle>Give homework</DialogTitle><DialogDescription>Students of these batches hand in photos or a PDF under Homework.</DialogDescription></DialogHeader>
  <Box label="Title" id="hw-title"><Input id="hw-title" value={f.title} maxLength={120} onChange={e=>set({title:e.target.value})} placeholder="e.g. NLM exercise 4.2, Q 1-15" data-testid="hw-title"/></Box>
  <Box label="Batches">{batches?<BatchPicks batches={batches} value={f.batch_ids} onChange={v=>set({batch_ids:v})} testId="hw-batch"/>:<Loading/>}</Box>
  <div className="wk-grid">
   <Box label="Due (IST)" id="hw-due"><Input id="hw-due" type="datetime-local" value={f.due} onChange={e=>set({due:e.target.value})} data-testid="hw-due"/></Box>
   <Box label="Marks out of" id="hw-out" hint="0 means you only mark it checked."><Input id="hw-out" type="number" min="0" max="100" value={f.out_of} onChange={e=>set({out_of:e.target.value})} data-testid="hw-out-of"/></Box>
  </div>
  <label className="hw-late-row" data-testid="hw-late"><Checkbox checked={f.late} onCheckedChange={v=>set({late:!!v})} aria-label="Take late hand-ins"/>Take late hand-ins (they show as late)</label>
  {f.attach?<FileChoice iid={iid} value={f.file} onChange={v=>set({file:v})} label="Question file from your Drive" testId="hw-file"/>
   :<Button variant="outline" className="hw-attach" onClick={()=>set({attach:true})} data-testid="hw-attach"><Paperclip size={15}/>Attach a question file from the Drive (optional)</Button>}
  <Box label="Note for students (optional)" id="hw-note"><Textarea id="hw-note" rows={2} maxLength={1000} value={f.note} onChange={e=>set({note:e.target.value})} data-testid="hw-note"/></Box>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="hw-give-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={!ready||busy} data-testid="hw-give-save"><Send size={15}/>Give</Button></DialogFooter>
 </DialogContent></Dialog>;
}
