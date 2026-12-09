import React,{useState} from 'react';
import {ArrowDown,ArrowUp,Dices,Loader2,Rows3} from 'lucide-react';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {run} from '../people/peopleParts';

const SUBJECTS=['Physics','Chemistry','Mathematics'];
const SHORT={Physics:'Physics',Chemistry:'Chemistry',Mathematics:'Maths'};
const name=s=>SHORT[s]||s;
const whole=v=>Math.max(0,Math.min(100,parseInt(v,10)||0));

function Counts({rows,value,set,max,testId}){
 return <div className="bd-counts">{rows.map(r=><label key={r.id} className="bd-count" data-testid={`${testId}-row-${r.id}`}>
  <span>{r.label}<small>{r.have} available</small></span>
  <Input type="number" min="0" max={Math.min(100,r.have)} inputMode="numeric" value={value[r.id]??''} placeholder="0" disabled={!r.have} aria-label={'How many from '+r.label}
   onChange={e=>set({...value,[r.id]:Math.min(whole(e.target.value),r.have,max)})} data-testid={`${testId}-${r.id}`}/></label>)}</div>;
}

export function DrawPanel({base,revision,over,f,onDone}){
 const [by,setBy]=useState('subject'),[subj,setSubj]=useState({}),[units,setUnits]=useState({}),[busy,setBusy]=useState(false);
 const src=over.sources.find(s=>s.id===f.source);
 const subjectRows=SUBJECTS.map(s=>({id:s,label:SHORT[s],have:src.subjects[s]||0}));
 const unitRows=src.units.filter(u=>!f.subject||u.subjects[f.subject]).map(u=>({id:u.id,label:u.title,have:Object.values(u.subjects).reduce((a,b)=>a+b,0)}));
 const rules=by==='subject'?Object.entries(subj).filter(([,n])=>n>0).map(([subject,count])=>({subject,count}))
  :Object.entries(units).filter(([,n])=>n>0).slice(0,30).map(([unit,count])=>({unit,count,...(f.subject?{subject:f.subject}:{})}));
 const total=rules.reduce((a,r)=>a+r.count,0);
 async function go(){setBusy(true);await run(()=>post(base+'/bank/draw',{source:f.source,rules,type:f.type,level:f.level,...(f.batch?{batch:f.batch}:{}),revision}),onDone);setBusy(false);}
 return <div className="bd-draw" data-testid="bd-draw">
  <p className="master-hint">Random questions from {src.name}{f.type?(f.type==='mcq'?', single correct only':', numerical only'):''}{f.batch?', none already given to the chosen batch':''}. Questions already in this paper are never drawn again.</p>
  <div className="inst-chips" role="group" aria-label="Draw by">{[['subject','By subject'],['unit',f.source==='aits'?'By paper':'By chapter']].map(([k,l])=>
   <button type="button" key={k} className={'inst-chip'+(by===k?' is-on':'')} aria-pressed={by===k} onClick={()=>setBy(k)} data-testid={'bd-by-'+k}>{l}</button>)}</div>
  {by==='subject'?<Counts rows={subjectRows} value={subj} set={setSubj} max={100} testId="bd-subject"/>
   :unitRows.length?<Counts rows={unitRows} value={units} set={setUnits} max={100} testId="bd-unit"/>:<p className="inst-muted" data-testid="bd-no-units">No chapters here yet.</p>}
  {total>100&&<p className="admin-note warn" data-testid="bd-too-many">Draw up to 100 at a time.</p>}
  <div className="button-row"><Button className="btn btn-primary" disabled={!total||total>100||busy} onClick={go} data-testid="bd-go">{busy?<Loader2 size={16} className="spin"/>:<Dices size={16}/>}Draw {total||''} at random</Button></div>
 </div>;
}

function Arrange({base,revision,plan,onDone,close}){
 const present=plan.subjects.map(s=>s.subject);
 const [order,setOrder]=useState([...SUBJECTS.filter(s=>present.includes(s)),...present.filter(s=>!SUBJECTS.includes(s))]),[busy,setBusy]=useState(false);
 const move=(i,d)=>setOrder(o=>{const n=[...o];[n[i],n[i+d]]=[n[i+d],n[i]];return n;});
 async function go(){setBusy(true);const ok=await run(()=>post(base+'/arrange',{order,revision}),onDone);setBusy(false);if(ok)close();}
 return <div className="bd-arrange" data-testid="bd-arrange"><ol>{order.map((s,i)=><li key={s} data-testid={'bd-order-'+i}><span>{i+1}. {name(s)}</span>
   <Button size="sm" variant="ghost" disabled={i===0} onClick={()=>move(i,-1)} aria-label={'Move '+name(s)+' up'} data-testid={'bd-order-up-'+i}><ArrowUp size={14}/></Button>
   <Button size="sm" variant="ghost" disabled={i===order.length-1} onClick={()=>move(i,1)} aria-label={'Move '+name(s)+' down'} data-testid={'bd-order-down-'+i}><ArrowDown size={14}/></Button></li>)}</ol>
  <div className="button-row"><Button variant="outline" onClick={close} data-testid="bd-arrange-cancel">Cancel</Button>
   <Button className="btn btn-primary" disabled={busy} onClick={go} data-testid="bd-arrange-go">{busy?<Loader2 size={16} className="spin"/>:<Rows3 size={16}/>}Arrange</Button></div></div>;
}

export function PlanStrip({plan,base,revision,edit,onDone}){
 const [open,setOpen]=useState(false);
 if(!plan||!plan.subjects.length)return null;
 return <div className="bd-plan" data-testid="bd-plan">
  <div className="bd-plan-row">{plan.subjects.map(s=><span key={s.subject} className="bd-plan-chip" data-testid={'bd-plan-'+s.subject}><b>{s.count}</b> {name(s.subject)}{s.jeelive?<small> · {s.jeelive} JeeLive</small>:null}</span>)}
   <span className="bd-plan-chip is-time" data-testid="bd-plan-minutes">Suggested time <b>{plan.minutes} min</b></span>
   {edit&&plan.subjects.length>1&&!open&&<Button size="sm" variant="outline" onClick={()=>setOpen(true)} data-testid="bd-arrange-open"><Rows3 size={14}/>Arrange by subject</Button>}</div>
  <small className="inst-muted">Time per question: Physics {plan.per_question.Physics}, Chemistry {plan.per_question.Chemistry}, Maths {plan.per_question.Mathematics} minutes. Change it when you give the paper.</small>
  {open&&<Arrange base={base} revision={revision} plan={plan} onDone={onDone} close={()=>setOpen(false)}/>}
 </div>;
}
