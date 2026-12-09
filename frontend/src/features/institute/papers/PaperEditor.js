import React,{useCallback,useEffect,useState} from 'react';
import {ArrowDown,ArrowLeft,ArrowUp,ClipboardPaste,FileUp,Loader2,Plus,Send,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Confirm} from '../../../components/SharedHeavy';
import {Button} from '../../../components/ui/button';
import {Textarea} from '../../../components/ui/textarea';
import {QuestionForm} from '../../../components/master/QuestionForm';
import {run} from '../people/peopleParts';
import {GiveDialog} from '../work/GiveDialog';
import {Pick} from '../timetable/ttParts';
import {PdfPanel,PdfQuestion} from './pdfParts';
import {BankPanel,BankToggle,JeeliveQuestion} from './bankParts';
import {PlanStrip} from './buildParts';
import {PrintMenu} from './printParts';
import {useInstitute} from '../instituteContext';

function PastePanel({base,revision,subjects,onDone}){
 const [text,setText]=useState(''),[busy,setBusy]=useState(false),[subject,setSubject]=useState(subjects[0]||'');
 async function send(){setBusy(true);const ok=await run(()=>post(base+'/paste',{text,revision,subject}),onDone);setBusy(false);if(ok)setText('');}
 return <section className="admin-panel" data-testid="pp-paste">
  <h2>Paste the whole paper</h2>
  <p className="master-hint">Number each question (1. or Q1.), options as (A)–(D), and either “Answer: B” under a question or an “Answer Key” list at the end. A “Solutions” part is optional. Subject headings like Physics split the paper. Anything unclear is marked to fix.</p>
  {subjects.length>0&&<Pick label="Subject when the paper has no heading" value={subject} onChange={setSubject} items={subjects.map(s=>({id:s,label:s}))} testId="pp-paste-subject"/>}
  <Textarea rows={12} value={text} onChange={e=>setText(e.target.value)} placeholder={'Physics\n1. A ball is thrown…\n(A) 2 m/s (B) 4 m/s (C) 6 m/s (D) 8 m/s\nAnswer: B\n\nAnswer Key\n1. B  2. 14'} data-testid="pp-paste-text"/>
  <div className="button-row"><Button disabled={busy||text.trim().length<10} onClick={send} data-testid="pp-paste-send">{busy?<Loader2 size={16} className="spin"/>:<ClipboardPaste size={16}/>}Split into questions</Button></div>
 </section>;
}

function List({data,pick,setPick}){
 const flagged=data.questions.filter(x=>x.flag).length;
 return <aside className="master-qlist" data-testid="pp-question-list">
  {data.can_change&&<Button variant={pick==='new'?'default':'outline'} size="sm" onClick={()=>setPick('new')} data-testid="pp-question-new"><Plus size={15}/>New question</Button>}
  {flagged>0&&<small className="master-flag-count" data-testid="pp-flag-count">{flagged} to fix</small>}
  <ol>{data.questions.map(x=><li key={x.id}><button type="button" className={(pick===x.id?'is-picked ':'')+(x.flag?'is-flagged':'')} onClick={()=>setPick(x.id)} data-testid={'pp-question-'+x.number}><span>Q{x.number}</span><small>{x.subject}</small></button></li>)}</ol>
 </aside>;
}

export function PaperEditor({iid,role,pid,onBack}){
 const base=`/institutes/${iid}/papers/${pid}`,parts=useInstitute()?.inst?.parts||{},bankOn=!!parts.bank;
 const [data,setData]=useState(null),[error,setError]=useState(''),[pick,setPick]=useState('new'),[mode,setMode]=useState('one'),[subjects,setSubjects]=useState([]),[open,setOpen]=useState('');
 const load=useCallback(()=>api(base).then(d=>{setData(d);setError('');}).catch(e=>setError(e.message)),[base]);
 useEffect(()=>{load();},[load]);
 useEffect(()=>{api(`/institutes/${iid}/setup`).then(s=>setSubjects(s.subjects.filter(x=>x.status==='active').map(x=>x.name))).catch(()=>{});},[iid]);
 if(!data)return <div className="wk-page"><Button variant="ghost" className="wk-back" onClick={onBack} data-testid="pp-back"><ArrowLeft size={16}/>All papers</Button><ErrorBox error={error} retry={load}/>{!error&&<Loading/>}</div>;
 const q=data.questions.find(x=>x.id===pick),edit=data.can_change;
 const move=to=>run(()=>post(`${base}/questions/${q.id}/move`,{to,revision:data.revision}),load);
 const remove=()=>run(()=>post(`${base}/questions/${q.id}/remove`,{revision:data.revision}),()=>{setPick('new');load();});
 const removePaper=()=>run(()=>post(base+'/remove',{revision:data.revision}),onBack);
 const next=()=>{if(!q)return;const i=data.questions.findIndex(x=>x.id===q.id);setPick(data.questions.slice(i+1).find(x=>x.flag)?.id||data.questions[i+1]?.id||'new');};
 return <div className="wk-page pp-editor" data-testid="pp-editor">
  <div className="dv-top"><Button variant="ghost" className="wk-back" onClick={onBack} data-testid="pp-back"><ArrowLeft size={16}/>All papers</Button>
   <div className="dv-tools">
    {edit&&<BankToggle on={bankOn} open={mode==='bank'} toggle={()=>setMode(v=>v==='bank'?'one':'bank')}/>}
    {edit&&<Button variant="outline" onClick={()=>setMode(v=>v==='pdf'?'one':'pdf')} data-testid="pp-pdf-toggle"><FileUp size={15}/>{mode==='pdf'?'One question at a time':'From a PDF'}</Button>}
    {edit&&<Button variant="outline" onClick={()=>setMode(v=>v==='paste'?'one':'paste')} data-testid="pp-paste-toggle"><ClipboardPaste size={15}/>{mode==='paste'?'One question at a time':'Paste whole paper'}</Button>}
    {data.questions.length>0&&<PrintMenu on={!!parts.print} base={base} title={data.title}/>}
    <Button className="btn btn-primary" disabled={!!data.problems.length} onClick={()=>setOpen('give')} data-testid="pp-give"><Send size={15}/>Give to batches</Button>
    {edit&&<Button variant="ghost" onClick={()=>setOpen('remove')} aria-label="Remove paper" data-testid="pp-remove"><Trash2 size={15}/></Button>}</div></div>
  <div className="wk-head"><h2 data-testid="pp-title">{data.title}</h2>
   <p className="wk-sub">{data.questions.length} question{data.questions.length===1?'':'s'} · {data.mine?'By you':'By '+data.by.name}{data.released?` · given ${data.released} time${data.released===1?'':'s'}`:''}</p>
   {data.problems.length>0&&<p className="admin-note warn" data-testid="pp-problems">{data.problems[0]}</p>}
   <PlanStrip key={data.revision} plan={data.plan} base={base} revision={data.revision} edit={edit} onDone={load}/>
   {!edit&&<p className="inst-muted inst-small" data-testid="pp-readonly">Only {data.by.name} or a manager changes this paper. You can still give it to your batches.</p>}
   <p className="inst-muted inst-small">Changes here never touch work already given: each DPP or test keeps the copy it was given with.</p></div>
  {mode==='bank'&&edit&&bankOn?<BankPanel iid={iid} base={base} revision={data.revision} onDone={()=>{setMode('one');load();}}/>
  :mode==='pdf'&&edit?<PdfPanel key={subjects.length} iid={iid} base={base} subjects={subjects} onDone={done=>{if(done?.state==='done'){toast.success(done.message);setMode('one');}load();}}/>
  :mode==='paste'&&edit?<PastePanel key={subjects.length} base={base} revision={data.revision} subjects={subjects} onDone={()=>{setMode('one');load();}}/>:<div className="master-write">
   <List data={data} pick={pick} setPick={setPick}/>
   <div className="pp-form">
    {q&&edit&&<div className="wk-actions" data-testid="pp-question-tools"><Button size="sm" variant="outline" disabled={q.number===1} onClick={()=>move(q.number-1)} data-testid="pp-move-up"><ArrowUp size={14}/>Earlier</Button>
     <Button size="sm" variant="outline" disabled={q.number===data.questions.length} onClick={()=>move(q.number+1)} data-testid="pp-move-down"><ArrowDown size={14}/>Later</Button></div>}
    {q?.jeelive?<JeeliveQuestion key={q.id} base={base} q={q} edit={edit} onRemove={remove}/>
    :q?.pdf?<PdfQuestion key={q.id+':'+data.revision} base={base} q={q} subjects={subjects} revision={data.revision} edit={edit} onRemove={remove} onSaved={()=>{next();load();}}/>
    :(edit||q)&&<QuestionForm key={pick+':'+data.revision+':'+subjects.length} mock={{id:pid,test_kind:'chapter',chapter_subject:subjects[0]||''}} question={q} subjects={subjects} disabled={!edit}
     onDelete={edit?remove:null} photoBase={base+'/photos'} send={body=>post(base+'/questions',{...body,revision:data.revision})} onSaved={()=>{next();load();}}/>}
    {!edit&&!q&&<p className="inst-muted" data-testid="pp-pick-hint">Pick a question to read it.</p>}
   </div></div>}
  {open==='give'&&<GiveDialog iid={iid} role={role} paper={data} onClose={()=>setOpen('')} onGiven={load}/>}
  <Confirm open={open==='remove'} onClose={()=>setOpen('')} onConfirm={()=>{setOpen('');removePaper();}} title={`Remove "${data.title}"?`} button="Remove paper">Work already given from it stays as it was, with its results.</Confirm>
 </div>;
}
