import React,{useCallback,useEffect,useRef,useState} from 'react';
import {FileUp,Loader2,Save,Trash2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Switch} from '../../../components/ui/switch';
import {PrivateBookImage} from '../../../components/books/BookShared';
import {run} from '../people/peopleParts';
import {Pick} from '../timetable/ttParts';
import {Box,FileChoice} from '../work/giveFields';

const BUSY=['queued','reading'];

function PdfGuide(){
 return <details className="pp-guide" data-testid="pp-pdf-guide"><summary data-testid="pp-pdf-guide-open">How to make a PDF the machine reads well</summary>
  <div className="pp-guide-body">
   <ul data-testid="pp-pdf-guide-rules">
    <li>Put each subject's name as a heading: Physics, Chemistry, Maths.</li>
    <li>Number every question "1." or "Q1."</li>
    <li>Start each option on its own line, as (A) to (D).</li>
    <li>End with the heading "Answer Key", then lines like "1. B" or "Q4. 60".</li>
    <li>Make the PDF from Word or Google Docs (Download as PDF). Scanned photos have no text, so the free machine cannot read them.</li>
   </ul>
   <div className="pp-guide-pics">
    <figure><img src="/downloads/institute-sample-dpp-page1.png" alt="Sample question page: subject headings, numbered questions and options (A) to (D), each on its own line" loading="lazy" data-testid="pp-pdf-guide-page1"/><figcaption>Questions</figcaption></figure>
    <figure><img src="/downloads/institute-sample-dpp-page2.png" alt="Sample answer key page: the heading Answer Key, then one line per question" loading="lazy" data-testid="pp-pdf-guide-page2"/><figcaption>Answer Key</figcaption></figure>
   </div>
   <a className="btn btn-secondary" href="/downloads/institute-sample-dpp.pdf" download="JeeLive sample DPP.pdf" data-testid="pp-pdf-sample">Download the sample PDF</a>
  </div></details>;
}

function ReadStatus({item}){
 if(!item)return null;
 const busy=BUSY.includes(item.state);
 return <div className={'pp-read is-'+item.state} data-testid="pp-pdf-status" role="status">
  {busy&&<Loader2 size={16} className="spin" aria-hidden="true"/>}
  <span><strong data-testid="pp-pdf-message">{item.state==='stopped'?'Reading stopped (the server restarted). Read it again.':item.message}</strong>
   <small>{item.files.map(f=>f.name).join(' + ')}{item.pages?` · ${item.pages} pages`:''}{item.ai_pages?` · ${item.ai_pages} read by AI`:''}</small></span>
  {item.notes?.length>0&&!busy&&<details><summary data-testid="pp-pdf-notes">What the machine noticed ({item.notes.length})</summary><ul>{item.notes.map((n,i)=><li key={i}>{n}</li>)}</ul></details>}
 </div>;
}

export function PdfPanel({iid,base,subjects,onDone}){
 const [last,setLast]=useState(null),[q,setQ]=useState(null),[key,setKey]=useState(null),[sol,setSol]=useState(null),[apart,setApart]=useState(false),[ai,setAi]=useState(false),[subject,setSubject]=useState(subjects[0]||''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(base+'/pdf').then(setLast).catch(()=>{}),[base]);
 const reading=BUSY.includes(last?.item?.state),finished=useRef(onDone),left=last?.ai_pages_left||0;finished.current=onDone;
 useEffect(()=>{load();},[load]);
 useEffect(()=>{if(!reading)return undefined;const t=setInterval(()=>{api(base+'/pdf').then(v=>{setLast(v);if(!BUSY.includes(v.item?.state))finished.current(v.item);}).catch(()=>{});},2500);return()=>clearInterval(t);},[reading,base]);
 async function go(){setBusy(true);const ok=await run(()=>post(base+'/pdf',{question_file:q.id,...(apart&&key?{key_file:key.id}:{}),...(apart&&sol?{solution_file:sol.id}:{}),subject,use_ai:ai&&left>0}),load);setBusy(false);if(ok)setQ(null);}
 return <section className="admin-panel" data-testid="pp-pdf">
  <h2>Questions from a PDF</h2>
  <p className="master-hint">JeeLive's own PDF machine reads a typed PDF for free: it finds each numbered question, its options and its key, and cuts the question and every option into pictures, exactly as JeeLive's papers show them. Upload the PDF to your Drive first. Check every question before giving the paper.</p>
  <PdfGuide/>
  <ReadStatus item={last?.item}/>
  {!reading&&<>
   <FileChoice iid={iid} value={q} onChange={setQ} label="The question PDF" hint="Its answer key can be at the end of the same PDF." testId="pp-pdf-q"/>
   <label className="inst-switch-row" data-testid="pp-pdf-apart"><Switch checked={apart} onCheckedChange={setApart} aria-label="Key or solutions in separate files"/>
    <span><strong>The key or solutions are separate PDFs</strong><small>Pick them too, so each answer finds its question by its number.</small></span></label>
   {apart&&<div className="wk-grid"><FileChoice iid={iid} value={key} onChange={setKey} label="Answer key PDF (optional)" hint="" testId="pp-pdf-key"/>
    <FileChoice iid={iid} value={sol} onChange={setSol} label="Solutions PDF (optional)" hint="" testId="pp-pdf-sol"/></div>}
   {subjects.length>0&&<Pick label="Subject when the PDF has no heading" value={subject} onChange={setSubject} items={subjects.map(s=>({id:s,label:s}))} testId="pp-pdf-subject"/>}
   {left>0?<label className="inst-switch-row" data-testid="pp-pdf-ai"><Switch checked={ai} onCheckedChange={setAi} aria-label="Read scanned pages with AI"/>
    <span><strong>Read scanned pages with AI</strong><small>Only pages with no text use it, one AI page each. {left} of {last.ai_pages_month} left this month. Every AI-read question is marked for you to check.</small></span></label>
    :last&&<p className="inst-muted inst-small" data-testid="pp-pdf-ai-none">Scanned PDFs (pictures with no text) need AI reading. {last.ai_pages_month?`This month's ${last.ai_pages_month} AI pages are used up.`:'Your institute has no AI pages; JeeLive can set a monthly limit.'}</p>}
   <div className="button-row"><Button disabled={!q||busy} onClick={go} data-testid="pp-pdf-read">{busy?<Loader2 size={16} className="spin"/>:<FileUp size={16}/>}Read the PDF</Button></div>
  </>}
 </section>;
}

export function PdfQuestion({base,q,subjects,revision,edit,onSaved,onRemove}){
 const [type,setType]=useState(q.type),[answer,setAnswer]=useState(q.answer),[subject,setSubject]=useState(q.subject),[busy,setBusy]=useState(false);
 const mcq=type==='mcq',labels=q.labels||[];
 const ok=mcq?labels.includes(answer):/^[+-]?\d{1,20}$/.test(answer.trim());
 async function save(){setBusy(true);await run(()=>post(`${base}/questions/${q.id}/fix`,{type,answer:answer.trim(),subject,revision}),onSaved);setBusy(false);}
 return <section className="admin-panel master-qform" data-testid="pp-pdf-question">
  <div className="admin-panel-head"><h2>Question {q.number} <small className="inst-muted">· from the PDF</small></h2>
   {edit&&<Button type="button" variant="ghost" size="sm" onClick={onRemove} data-testid="pp-pdf-remove"><Trash2 size={15}/>Delete</Button>}</div>
  {q.flag&&<p className="admin-note warn" data-testid="pp-pdf-flag">{q.flag}</p>}
  <div className="pp-pictures" data-testid="pp-pdf-pictures">{q.pictures.map(f=><PrivateBookImage key={f} path={`${base}/photos/${f}`} alt={'Question '+q.number} testId={'pp-pic-'+f}/>)}</div>
  <p className="inst-muted inst-small" data-testid="pp-pdf-cut">{q.cut>1?`Students see it cut into the question and ${q.cut-1} option pictures.`:q.cut?'Students see its trimmed picture.':'Students see this whole picture.'}</p>
  <div className="master-field-row">
   <Pick label="Subject" value={subject} onChange={setSubject} items={[...new Set([...subjects,q.subject])].map(s=>({id:s,label:s}))} testId="pp-pdf-subject-pick"/>
  </div>
  <fieldset className="master-answer-type"><legend>Answer type</legend>{[['mcq','Options'],['integer','Numerical']].map(([k,l])=><button type="button" key={k} disabled={!edit||(k==='mcq'&&labels.length<2)} className={'admin-pill'+(type===k?' is-picked':'')} aria-pressed={type===k} onClick={()=>{setType(k);setAnswer('');}} data-testid={'pp-pdf-type-'+k}>{l}</button>)}</fieldset>
  {mcq?<div className="inst-chips" role="group" aria-label="Correct option">{labels.map(x=><button type="button" key={x} disabled={!edit} className={'inst-chip'+(answer===x?' is-on':'')} aria-pressed={answer===x} onClick={()=>setAnswer(x)} data-testid={'pp-pdf-answer-'+x}>{x}</button>)}</div>
   :<Box label="Correct answer (whole number)" id="pp-pdf-num"><Input id="pp-pdf-num" inputMode="numeric" value={answer} maxLength={20} disabled={!edit} onChange={e=>setAnswer(e.target.value)} data-testid="pp-pdf-answer-input"/></Box>}
  {q.solution_pictures.length>0&&<div className="pp-pictures" data-testid="pp-pdf-solution">{q.solution_pictures.map(f=><PrivateBookImage key={f} path={`${base}/photos/${f}`} alt={'Solution '+q.number} testId={'pp-sol-'+f}/>)}</div>}
  {edit&&<div className="button-row"><Button disabled={!ok||busy} onClick={save} data-testid="pp-pdf-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}{q.flag?'Save and mark checked':'Save'}</Button></div>}
 </section>;
}
