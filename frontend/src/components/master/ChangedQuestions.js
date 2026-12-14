import React,{useRef,useState} from 'react';
import {FileSpreadsheet,GitBranch,Loader2,Undo2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {Button} from '../ui/button';

const LV={easy:'Easy',medium:'Medium',hard:'Hard',extremely_hard:'Extremely hard',none:'Score nahi (Medium)'};

function Offers({b,busy,mark}){
 const [ask,setAsk]=useState(false);
 if(!b.offers.length)return null;
 return <div className="link-block" data-testid="badle-offers"><h3>Ek pate par purana aur naya sawaal ({b.offers_total})</h3>
  <p className="admin-note">In pate par AITS paper ka (naya) sawaal aur purane chapter-wise test ka sawaal alag hain, isliye abhi dono “Medium” dikhte hain. “Inhe purana version maano” dabane par purana sawaal apne alag record par chala jata hai aur apne purane score se level leta hai; naya sawaal 150 wali sheet se. Koi test, attempt ya score nahi badalta.</p>
  <ul className="link-review" data-testid="badle-offer-list">{b.offers.map((r,i)=><li key={r.id} data-testid={'badle-offer-'+i}>
   <strong>{r.address}{r.subject?' · '+r.subject:''}</strong><small>{r.say}</small>
   <small><em>Naya:</em> {r.new_at.join(' | ')||'—'}</small><small><em>Purana:</em> {r.old_at.join(' | ')}</small></li>)}</ul>
  {ask?<div className="badle-ask" data-testid="badle-mark-confirm"><span>{b.offers.length} pate par purane sawaal ko “purana version” maanein?</span>
    <Button onClick={()=>{setAsk(false);mark();}} disabled={busy} data-testid="badle-mark-yes">Haan, maano</Button><Button variant="outline" onClick={()=>setAsk(false)} disabled={busy} data-testid="badle-mark-no">Nahi</Button></div>
   :<Button onClick={()=>setAsk(true)} disabled={busy} data-testid="badle-mark">{busy?<Loader2 size={16} className="spin" aria-hidden="true"/>:<GitBranch size={16} aria-hidden="true"/>}Inhe purana version maano ({b.offers.length})</Button>}
 </div>;
}

function Done({b,busy,undo}){
 if(!b.done.length)return null;
 return <div className="link-block" data-testid="badle-done"><h3>Alag kiye hue ({b.done_total})</h3>
  <ul className="link-books badle-done" data-testid="badle-done-list">{b.done.map((d,i)=><li key={d.id} data-testid={'badle-done-'+i}>
   <div><strong>{d.address}{d.subject?' · '+d.subject:''}</strong>
    <small><em>Naya:</em> {d.new_at.join(' | ')||'—'} · <span data-testid={'badle-done-level-'+i}>{d.level?'Level '+LV[d.level]:'Medium ('+d.reason+')'}</span></small>
    <small><em>Purana (apna record):</em> {d.old_at.join(' | ')||'—'}</small></div>
   <Button variant="outline" size="sm" onClick={()=>undo(d)} disabled={busy} data-testid={'badle-undo-'+i}><Undo2 size={14} aria-hidden="true"/>Wapas lo</Button></li>)}</ul></div>;
}

// The 150-row sheet: a dry run first (what would change, nothing written), then "Lagao".
function Sheet({b,slug,onData,busy,setBusy,dry,setDry}){
 const ref=useRef(null);
 async function send(f,apply){if(!f)return;setBusy(true);const form=new FormData();form.append('file',f);
  try{const r=await api(`/admin/links/${slug}/new-sheet${apply?'':'?dry=true'}`,{method:'POST',body:form});
   if(apply){toast.success(r.message,{duration:10000});setDry(null);onData(r);}else setDry({file:f,r});}
  catch(e){toast.error(e.message,{duration:15000});setDry(null);}finally{setBusy(false);if(ref.current)ref.current.value='';}}
 return <div className="link-block" data-testid="badle-sheet"><h3><FileSpreadsheet size={16} aria-hidden="true"/>150 wali sheet: naye sawaalon ka level aur tag</h3>
  <p className="admin-note" data-testid="badle-sheet-state">{b.sheet?`Lagi hui: ${b.sheet.filename} (${b.sheet.rows} rows, ${b.sheet.by_name}). Kul ${b.cards} naye card.`:'Abhi koi sheet nahi lagi. Tab tak naye sawaal “Medium” dikhte hain.'} Format wahi AITS card wali workbook (Mock, Question ke saath). Pehle dry run; saari rows sahi hon tabhi lagti hai.</p>
  <label className="badle-file">Sheet chuniye (.xlsx)<input ref={ref} type="file" accept=".xlsx" disabled={busy} onChange={e=>send(e.target.files?.[0],false)} data-testid="badle-sheet-file"/>{busy&&<Loader2 size={16} className="spin" aria-hidden="true"/>}</label>
  {dry&&<div className="badle-dry" data-testid="badle-sheet-dry"><p data-testid="badle-sheet-dry-message">{dry.r.message}</p>
   <small data-testid="badle-sheet-dry-levels">{Object.entries(dry.r.levels).filter(([,n])=>n).map(([k,n])=>`${LV[k]} ${n}`).join(' · ')}</small>
   <span><Button onClick={()=>send(dry.file,true)} disabled={busy} data-testid="badle-sheet-apply">Lagao</Button><Button variant="outline" onClick={()=>setDry(null)} disabled={busy} data-testid="badle-sheet-cancel">Chhodo</Button></span></div>}
 </div>;
}

// Charan 8, "Badle hue sawaal": 3 Chemistry questions in each AITS mock changed; old chapter tests keep the old ones, "Organic Mix 1 / 2 / 3" carry the new.
export function ChangedQuestions({b,slug,onData}){
 const [busy,setBusy]=useState(false),[dry,setDry]=useState(null);
 async function run(job){setBusy(true);setDry(null);try{const d=await job();onData(d);toast.success(d.message,{duration:10000});}catch(e){toast.error(e.message,{duration:15000});}finally{setBusy(false);}}
 const mark=()=>run(()=>post(`/admin/links/${slug}/old-versions`,{items:b.offers.map(r=>({id:r.id,old:r.old}))}));
 const undo=d=>run(()=>post(`/admin/links/${slug}/old-versions/undo`,{id:d.id}));
 const total=b.offers_total+b.done_total;
 return <section className="link-block badle" data-testid="badle-panel">
  <h3>Badle hue sawaal</h3>
  <p className="admin-note" data-testid="badle-count">Mile: <strong>{total}</strong> (ummeed: {b.expected}, har mock mein 3). Alag kiye: {b.done_total}. Baaki: {b.offers_total}.</p>
  {b.per_mock.length>0&&<ol className="badle-mocks" data-testid="badle-per-mock">{b.per_mock.map(m=><li key={m.mock} className={m.n===3?'':'is-odd'} data-testid={'badle-mock-'+m.mock}>Mock {m.mock}: <b>{m.n}</b></li>)}</ol>}
  <Offers b={b} busy={busy} mark={mark}/>
  <Done b={b} busy={busy} undo={undo}/>
  {slug==='jee-main'&&<Sheet b={b} slug={slug} onData={onData} busy={busy} setBusy={setBusy} dry={dry} setDry={setDry}/>}
 </section>;
}
