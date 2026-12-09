import React,{useEffect,useState} from 'react';
import {Paperclip} from 'lucide-react';
import {api} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';
import {Browser} from '../drive/driveDialogs';
import {SOLUTIONS} from './workParts';

export function Box({label,id,children,hint}){
 return <div className="inst-field"><Label htmlFor={id}>{label}</Label>{children}{hint&&<small>{hint}</small>}</div>;
}

export function FileChoice({iid,value,onChange,worksheet,label,hint,testId='wk-file'}){
 const [open,setOpen]=useState(!value),[at,setAt]=useState(null);
 if(value&&!open)return <div className="wk-chosen" data-testid={testId+'-chosen'}><Paperclip size={15}/><span>{value.name}</span>
  <Button size="sm" variant="ghost" onClick={()=>setOpen(true)} data-testid={testId+'-change'}>Change</Button></div>;
 const note=hint??'It is shared with the batches you pick.';
 return <div className="inst-field" data-testid={testId+'-pick'}><Label>{label||(worksheet?'The PDF from your Drive':'The file from your Drive')}</Label>
  <Browser iid={iid} at={at} setAt={setAt} pickFiles picked={value?[value]:[]} flip={f=>{onChange({id:f.id,name:f.name});setOpen(false);}}/>
  {note&&<small>{note}</small>}</div>;
}

export function PaperChoice({iid,value,onChange}){
 const [list,setList]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/papers`).then(d=>setList(d.items)).catch(()=>setList([]));},[iid]);
 if(list&&!list.length)return <p className="inst-muted inst-small" data-testid="wk-no-papers">Make a paper in Papers first.</p>;
 return <Box label="Paper"><Select value={value||''} onValueChange={onChange}>
  <SelectTrigger className="inst-select" aria-label="Paper" data-testid="wk-paper"><SelectValue placeholder={list?'Choose a paper':'Loading…'}/></SelectTrigger>
  <SelectContent>{(list||[]).map(p=>{const why=!p.questions?'no questions yet':p.to_fix?p.to_fix+' to fix':'';
   return <SelectItem key={p.id} value={p.id} disabled={!!why} data-testid={'wk-paper-'+p.id}>{p.title} · {p.questions} Q{why?` (${why})`:''}</SelectItem>;})}</SelectContent>
 </Select></Box>;
}

const num=(set,k)=>e=>set({[k]:e.target.value});

export function PaperFields({f,set,plan,count}){
 const dpp=f.kind==='dpp';
 return <>
  {plan&&<p className="inst-muted inst-small" data-testid="wk-suggested">Suggested time for these {count} questions: {plan.minutes} minutes.{Number(f.minutes)!==plan.minutes&&<> <button type="button" className="inst-link" onClick={()=>set({minutes:plan.minutes})} data-testid="wk-use-suggested">Use {plan.minutes}</button></>}</p>}
  {dpp?<div className="wk-grid">
    <Box label="Due (IST)" id="wk-due"><Input id="wk-due" type="datetime-local" value={f.due} onChange={num(set,'due')} data-testid="wk-due"/></Box>
    <Box label="Time limit (minutes)" id="wk-min" hint="0 means no time limit."><Input id="wk-min" type="number" min="0" max="600" value={f.minutes} onChange={num(set,'minutes')} data-testid="wk-minutes"/></Box></div>
   :<div className="wk-grid">
    <Box label="Starts (IST)" id="wk-start"><Input id="wk-start" type="datetime-local" value={f.start} onChange={num(set,'start')} data-testid="wk-start"/></Box>
    <Box label="Start within (minutes)" id="wk-win" hint="Late students cannot start after this."><Input id="wk-win" type="number" min="1" max="720" value={f.start_window} onChange={num(set,'start_window')} data-testid="wk-window"/></Box>
    <Box label="Duration (minutes)" id="wk-dur"><Input id="wk-dur" type="number" min="1" max="600" value={f.minutes} onChange={num(set,'minutes')} data-testid="wk-minutes"/></Box></div>}
  <div className="wk-grid">
   <Box label="Marks for correct" id="wk-c"><Input id="wk-c" type="number" min="0.5" max="100" step="0.5" value={f.correct} onChange={num(set,'correct')} data-testid="wk-correct"/></Box>
   <Box label="Marks for wrong" id="wk-w"><Input id="wk-w" type="number" min="-100" max="0" step="0.5" value={f.wrong} onChange={num(set,'wrong')} data-testid="wk-wrong"/></Box></div>
  {plan&&<p className="inst-muted inst-small" data-testid="wk-full-marks">Full marks: {count} × {Number(f.correct)||0} = {Math.round(count*(Number(f.correct)||0)*100)/100}</p>}
  <Box label="Answers and solutions show"><Select value={f.solutions} onValueChange={v=>set({solutions:v})}>
   <SelectTrigger className="inst-select" aria-label="Answers and solutions show" data-testid="wk-solutions"><SelectValue/></SelectTrigger>
   <SelectContent>{SOLUTIONS[f.kind].map(([k,l])=><SelectItem key={k} value={k} data-testid={'wk-solutions-'+k}>{l}</SelectItem>)}</SelectContent></Select></Box>
  {f.solutions==='at_time'&&<Box label="Show them at (IST)" id="wk-rel"><Input id="wk-rel" type="datetime-local" value={f.release} onChange={num(set,'release')} data-testid="wk-release"/></Box>}
  <p className="inst-muted inst-small">Scores show at once. Answers, solutions and ranks stay sealed until the time above. There is no Solution button inside the paper.</p>
 </>;
}
