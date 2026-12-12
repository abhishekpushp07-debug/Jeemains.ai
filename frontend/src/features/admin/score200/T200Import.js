// Score 200 › PDF aur Dry run: upload the files, read them (nothing reaches students), see every ID accounted for, then "Lagao".
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Upload} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,downloadFile} from '../../../lib/api';
import {PROFILE} from '../../../lib/examProfile';
import {sendFile} from './upload';

const ROLES={bloodline:[['pdf','Bloodline Question Bank PDF','.pdf'],['xlsx','Bloodline DNA Excel','.xlsx']],
 wingfire:[['pdf','Wing Fire Question Bank PDF','.pdf'],['text','Wing Fire Source Text','.txt']]};

function FileBox({s,role,label,accept,onDone}){
 const [line,setLine]=useState(''),[busy,setBusy]=useState(false);
 async function pick(e){const file=e.target.files?.[0];if(!file)return;setBusy(true);
  try{const f=await sendFile(s,role,file,(t)=>setLine(t));setLine(f.state==='kept'?'Rakh li gayi.':f.say||'');onDone();}
  catch(err){setLine(err.message);toast.error(err.message,{duration:10000});}finally{setBusy(false);e.target.value='';}}
 return <label className="s2a-file" data-testid={'s2a-file-'+role}><b>{label}</b><br/>
  <input type="file" accept={accept} disabled={busy} onChange={pick} data-testid={'s2a-file-input-'+role}/>
  {line&&<small style={{display:'block',marginTop:6}}>{busy&&<Loader2 size={12} className="spin"/>} {line}</small>}</label>;
}

const Checks=({sm})=><ul className="s2a-checks" data-testid="s2a-checks">{(sm.checks||[]).map(c=><li key={c.name}>{c.ok?'✓':'✗'} <b>{c.name}</b> — <small>{typeof c.value==='object'?JSON.stringify(c.value):String(c.value)}</small></li>)}</ul>;

// The main upload machine's own cutting engine cut every question again; where the two cuts differ the question is Held.
const Machine=({m})=>m===undefined?null:<p data-testid="s2a-report-machine"><small>{m===null?'Original upload machine ka cut is baar nahi chala, isliye yeh check fail hai.'
 :`Original upload machine ne ${m.cut} sawaal alag se dobara kaate: ${m.agree} dono cut mile, ${m.differ} alag${m.differ?' (woh Held hain, gallery mein dekh kar release kijiye)':''}.`}</small></p>;

function Items({iid}){
 const [f,setF]=useState(''),[page,setPage]=useState(1),[d,setD]=useState(null);
 useEffect(()=>{api(`/admin/score200/imports/${iid}?status=${f}&page=${page}`).then(setD).catch(()=>{});},[iid,f,page]);
 if(!d)return null;
 const pages=Math.max(1,Math.ceil(d.items_total/d.per_page));
 return <div className="s2a-card" data-testid="s2a-items">
  <div className="s2a-tabs">{[['','Sab'],['matched','Matched'],['held','Held'],['unresolved','Unresolved'],['noted','Note wale']].map(([k,l])=><button key={k} type="button" className={f===k?'on':''} onClick={()=>{setF(k);setPage(1);}} data-testid={'s2a-items-filter-'+(k||'all')}>{l}</button>)}</div>
  <p><small>{d.items_total} sawaal · page {page}/{pages}</small></p>
  <table className="s2a-table"><thead><tr><th>ID</th><th>Subject</th><th>Key</th><th>Chapter · level</th><th>Haal</th><th>Kyun / note</th></tr></thead>
   <tbody>{d.items.map(x=><tr key={x.qid}><td>{x.qid}</td><td>{x.subject} {x.format==='integer'?'(num)':''}</td><td>{x.key}</td><td>{x.alloc} · {x.bin}{x.credited?' · fig':''}</td>
    <td><span className={'s2a-chip '+(x.status==='matched'?'ok':x.status==='held'?'wait':'bad')}>{x.status}</span></td>
    <td><small>{[...x.reasons,...x.notes].map(r=>r.text).join(' · ')}</small></td></tr>)}</tbody></table>
  <div className="s2a-row"><button type="button" className="ch-btn" disabled={page<=1} onClick={()=>setPage(p=>p-1)}>Pichhla</button><button type="button" className="ch-btn" disabled={page>=pages} onClick={()=>setPage(p=>p+1)} data-testid="s2a-items-next">Agla</button></div>
 </div>;
}

function Report({imp,onApplied}){
 const [busy,setBusy]=useState(false);const sm=imp.report?.summary||{};
 async function apply(){setBusy(true);try{const r=await post(`/admin/score200/imports/${imp.id}/apply`);toast.success(r.message);onApplied();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 if(imp.state==='reading')return <div className="s2a-card" data-testid="s2a-import-reading"><Loader2 size={15} className="spin"/> Padh rahe hain… {imp.step}</div>;
 if(imp.state==='failed')return <div className="s2a-card" data-testid="s2a-import-failed"><span className="s2a-chip bad">Ruk gaya</span> {imp.say}</div>;
 return <><div className="s2a-card" data-testid="s2a-report">
  <h3>Dry run report <span className={'s2a-chip '+(imp.state==='applied'?'ok':'wait')}>{imp.state==='applied'?'Lag chuka (v'+imp.version+')':'Taiyaar'}</span></h3>
  <p><b data-testid="s2a-report-matched">{sm.matched}</b> matched · <b data-testid="s2a-report-held">{sm.held}</b> held · <b data-testid="s2a-report-unresolved">{sm.unresolved}</b> unresolved · {sm.pages} pages · figure {sm.supplied} diye / {sm.credited} credited</p>
  <Machine m={sm.machine}/>
  <Checks sm={sm}/>
  {Object.keys(sm.notes||{}).length>0&&<p><small>Notes: {Object.entries(sm.notes).map(([k,v])=>`${k} ${v}`).join(' · ')}</small></p>}
  {(imp.report?.mocks||[]).some(m=>m.issues.length)&&<ul>{imp.report.mocks.filter(m=>m.issues.length).map(m=><li key={m.mock}>Mock {m.mock}: {m.issues.join('; ')}</li>)}</ul>}
  {imp.state==='ready'&&<button type="button" className="ch-btn" disabled={busy} onClick={apply} data-testid="s2a-apply">{busy&&<Loader2 size={15} className="spin"/>}Lagao (naya version)</button>}
  <p><small>Lagao se pehle kuch bhi students tak nahi jaata. Lagane ke baad bhi koi mock tab tak Live nahi hota jab tak aap uska crop check Pass karke Live na karein.</small></p>
 </div><Items iid={imp.id}/></>;
}

// "Format aur sample" (owner only, NeetLive): the NEET bank format and a synthetic TEST bank + DNA Excel to copy (Phase 66).
function FormatSample(){
 const [busy,setBusy]=useState('');
 async function get(name,file){setBusy(name);try{await downloadFile(`/admin/score200/format/${name}`,file);}catch(e){toast.error(e.message);}finally{setBusy('');}}
 return <div className="s2a-card" data-testid="s2a-format"><b>Format aur sample</b>
  <p className="ch-muted">Asli NEET bank isi shape mein banwaiye: {PROFILE.paper} sawaal ka mock, har subject {PROFILE.per_subject}, sirf MCQ, ID BL-01-001.</p>
  <span className="s2a-row">{[['format.pdf','NEET_Score650_bank_format.pdf','Format (PDF)'],['sample_bank.pdf','TEST_NEET_Bloodline_Question_Bank.pdf','TEST bank PDF'],['dna_template.xlsx','TEST_NEET_Bloodline_DNA.xlsx','DNA Excel template']].map(([n,f,l])=>
   <button key={n} type="button" className="ch-btn" disabled={!!busy} onClick={()=>get(n,f)} data-testid={'s2a-format-'+n.replace('.','-')}>{busy===n?<Loader2 size={14} className="spin"/>:null}{l}</button>)}</span></div>;
}

export default function T200Import({s,ov,refresh}){
 const [iid,setIid]=useState(ov.imports[0]?.id||null),[imp,setImp]=useState(null),[busy,setBusy]=useState(false);
 const load=useCallback(()=>iid&&api(`/admin/score200/imports/${iid}?page=1`).then(setImp).catch(()=>{}),[iid]);
 useEffect(()=>{load();},[load]);
 useEffect(()=>{if(imp?.state!=='reading')return;const t=setTimeout(load,2500);return()=>clearTimeout(t);},[imp,load]);
 const kept=r=>ov.files.find(f=>f.role===r&&f.state==='kept');
 const pdf=kept('pdf'),meta=kept(s==='wingfire'?'text':'xlsx');
 async function run(){setBusy(true);try{const r=await post('/admin/score200/imports',{series:s,pdf:pdf.id,...(meta?{meta:meta.id}:{})});toast.success(r.message);setIid(r.id);setImp(null);refresh();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 return <div className="s2a" data-testid="s2a-import">
  {PROFILE.paper>100&&<FormatSample/>}
  <div className="s2a-files">{ROLES[s].map(([role,label,accept])=><FileBox key={role} s={s} role={role} label={label} accept={accept} onDone={refresh}/>)}</div>
  <div className="s2a-card"><p><small>PDF: {pdf?pdf.filename+' · '+(pdf.pages||'?')+' pages':'abhi nahi'} · {s==='wingfire'?'Text':'Excel'}: {meta?meta.filename:'abhi nahi'}</small></p>
   <button type="button" className="ch-btn" disabled={!pdf||busy||(s==='wingfire'&&!meta)} onClick={run} data-testid="s2a-dry-run"><Upload size={15}/>Dry run chalao</button></div>
  {imp&&<Report imp={imp} onApplied={()=>{load();refresh();}}/>}
 </div>;
}
