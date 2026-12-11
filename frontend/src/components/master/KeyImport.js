import React,{useState} from 'react';
import {KeyRound,Loader2,Check} from 'lucide-react';
import {post} from '../../lib/api';
import {Button} from '../ui/button';
import {Textarea} from '../ui/textarea';
import {toast} from 'sonner';

// Phase 37: import an answer key; rows that are not A–D are refused; every difference waits for the owner's pick. Never auto-picked.
function Refused({rows}){
 if(!rows.length)return null;
 return <div className="admin-note warn" data-testid="key-refused"><strong>{rows.length} row{rows.length>1?'s':''} not used</strong>
  <ul>{rows.map(r=><li key={r.row} data-testid={'key-refused-'+r.row}>Row {r.row}{r.text?` (“${r.text}”)`:''}: {r.reason}</li>)}</ul></div>;
}

function Mismatches({rows,pick,setPick}){
 return <div className="master-key-table" data-testid="key-mismatches"><table><thead><tr><th>Q</th><th>Subject</th><th>Printed</th><th>Imported</th><th>Use</th></tr></thead>
  <tbody>{rows.map(m=><tr key={m.number} data-testid={'key-mismatch-'+m.number}><td>{m.number}</td><td>{m.subject}</td><td>{m.printed}</td><td>{m.imported}</td>
   <td><div className="button-row">{['printed','imported'].map(u=><Button key={u} size="sm" variant={pick[m.number]===u?'default':'outline'} onClick={()=>setPick(p=>({...p,[m.number]:u}))} data-testid={`key-use-${u}-${m.number}`}>{pick[m.number]===u&&<Check size={14}/>}{u==='printed'?`Printed ${m.printed}`:`Imported ${m.imported}`}</Button>)}</div></td></tr>)}</tbody></table></div>;
}

export function KeyImport({mock,disabled,onDone}){
 const [text,setText]=useState(''),[busy,setBusy]=useState(false),[report,setReport]=useState(mock.key_import||null),[pick,setPick]=useState({});
 const open=report?.mismatches||[],chosen=open.filter(m=>pick[m.number]);
 async function check(){setBusy(true);try{const r=await post(`/admin/master/written/${mock.id}/key-import`,{text});setReport(r);setPick({});toast.success(`${r.rows} keys read: ${r.same} agree, ${r.filled.length} filled, ${r.mismatches.length} to decide.`);onDone();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 async function decide(){setBusy(true);try{const r=await post(`/admin/master/written/${mock.id}/key-import/decide`,{choices:chosen.map(m=>({number:m.number,use:pick[m.number]}))});setReport(r);setPick({});toast.success('Your choices are saved.');onDone();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <section className="admin-panel" data-testid="key-panel">
  <h2>Import the answer key</h2>
  <p className="master-hint">One question a line: its number and key, like “12, B”. Keys are A, B, C or D. Where the key differs from the paper’s own key, you choose which one wins. A new check replaces the last report.</p>
  <Textarea rows={8} value={text} onChange={e=>setText(e.target.value)} placeholder={'1, B\n2, D\n3, A'} disabled={disabled} data-testid="key-text"/>
  <div className="button-row"><Button disabled={busy||disabled||text.trim().length<3} onClick={check} data-testid="key-check">{busy?<Loader2 size={16} className="spin"/>:<KeyRound size={16}/>}Check the key</Button></div>
  {disabled&&<p className="admin-note" data-testid="key-live-note">This paper is Live. Change a Live key with Key sudhaaro, so results are re-graded.</p>}
  {report&&<div className="master-key-report" data-testid="key-report">
   <p data-testid="key-summary">{report.rows} keys read · {report.same} agree · {report.filled.length} filled · {open.length} to decide{report.decided?.length?` · ${report.decided.length} decided`:''}</p>
   <Refused rows={report.rejected||[]}/>
   {open.length>0&&<><Mismatches rows={open} pick={pick} setPick={setPick}/>
    <div className="button-row"><Button disabled={busy||!chosen.length} onClick={decide} data-testid="key-decide">Save my choices ({chosen.length} of {open.length})</Button></div></>}
  </div>}
 </section>;
}
