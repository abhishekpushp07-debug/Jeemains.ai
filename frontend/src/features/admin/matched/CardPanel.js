// One Matched card in a side panel. Each value shows its source (owner, A, B); the owner edits any editable field or marks it Unknown / Not applicable.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Pencil,RotateCcw,X} from 'lucide-react';
import {nl} from '../../../lib/examProfile';
import {toast} from 'sonner';
import {api,put,del,post} from '../../../lib/api';
import {Sheet,SheetContent,SheetHeader,SheetTitle} from '../../../components/ui/sheet';
import {LevelChip} from '../../../components/LevelChip';

const SHOW=['subject','format','printed_answer','path1_chapter','path1_topic','path1_subtopic','path2_chapter','path2_topic','path2_subtopic','path3_chapter','path3_topic','path3_subtopic',
 'concept_depth','reasoning_load','execution_load','recall_demand','interpretation','trap_risk','expected_seconds','asked_target','givens','decisive_concept','solution_route','decisive_step','shortcut','traps'];
const SRC={owner:'Aapka','owner:unknown':'Aapka: pata nahi','owner:not_applicable':'Aapka: lagu nahi',A:'A',B:'B'};
const show=v=>v==null?'—':typeof v==='object'?JSON.stringify(v):String(v);

function Field({k,d,save,drop}){
 const [edit,setEdit]=useState(false),[v,setV]=useState('');
 const can=d.editable.includes(k),mine=!!d.overrides?.[k],num=typeof d.fields[k]==='number'||/_(depth|load|demand|risk)$|interpretation|seconds/.test(k);
 const send=clear=>save(k,clear?{clear}:{value:num?parseInt(v,10):v}).then(ok=>ok&&setEdit(false));
 return <tr data-testid={'matched-field-'+k}><td>{k}</td><td className="mt-val">{edit?<div className="mt-edit">
   {num?<input inputMode="numeric" value={v} onChange={e=>setV(e.target.value.replace(/\D/g,'').slice(0,4))} data-testid={'matched-edit-input-'+k}/>:<textarea value={v} onChange={e=>setV(e.target.value)} rows={3} data-testid={'matched-edit-input-'+k}/>}
   <button type="button" onClick={()=>send()} data-testid={'matched-edit-save-'+k}>Save</button><button type="button" onClick={()=>send('unknown')} data-testid={'matched-edit-unknown-'+k}>Pata nahi</button>
   <button type="button" onClick={()=>send('not_applicable')} data-testid={'matched-edit-na-'+k}>Lagu nahi</button><button type="button" onClick={()=>setEdit(false)}>Chhodo</button></div>:show(d.fields[k])}</td>
  <td><span className={'mt-src src-'+(d.where[k]||'none').split(':')[0]}>{SRC[d.where[k]]||'—'}</span></td>
  <td>{can&&!edit&&<button type="button" className="mt-icon" onClick={()=>{setV(d.fields[k]==null?'':String(d.fields[k]));setEdit(true);}} aria-label={'Edit '+k} data-testid={'matched-edit-'+k}><Pencil size={14}/></button>}
   {mine&&!edit&&<button type="button" className="mt-icon" onClick={()=>drop(k)} aria-label={'Remove my edit '+k} data-testid={'matched-unedit-'+k}><RotateCcw size={14}/></button>}</td></tr>;
}

function Side({d}){
 const fp=d.read?.fingerprint;
 return <>
  <h3>A aur B saath</h3><table className="mt-table"><tbody>{['subject','format','printed_answer','path1_chapter','path1_topic'].map(k=><tr key={k}><td>{k}</td><td>{show(d.a?.[k])}</td><td>{show(d.b?.[k])}</td></tr>)}
   <tr data-testid="matched-card-ab-level"><td>Level</td>
    <td>{d.difficulty.imported_a??'—'} {d.difficulty.level_a&&<LevelChip level={d.difficulty.level_a} testId="matched-card-level-a"/>}<br/><small className="mt-excel" data-testid="matched-card-excel-a">Excel mein likha: {d.difficulty.band_a||'—'}</small></td>
    <td>{d.b?.b_level??'—'} {d.difficulty.level_b&&<LevelChip level={d.difficulty.level_b} testId="matched-card-level-b"/>}<br/><small className="mt-excel" data-testid="matched-card-excel-b">Excel mein likha: {d.b?.b_band||'—'}</small></td></tr></tbody></table>
  {d.difficulty.gap>=2&&<p className="mt-say" data-testid="matched-card-gap">A aur B ke level mein {d.difficulty.gap} level ka farq hai. Yeh card Issues › Level A vs B mein hai.</p>}
  <h3>AI ne padha</h3>{fp?<ul className="mt-fp" data-testid="matched-fingerprint">{Object.entries(fp).map(([k,v])=><li key={k}><b>{k}</b> {v}</li>)}</ul>:<p className="ch-muted">{d.link?.state==='attached'?'Line mein hai.':d.link?.state==='held'?'Card ruka hai (neeche wajah): AI ise nahi padhega.':'Mock website par aane ke baad AI padhega.'}{d.read?.state==='failed'?' AI nahi padh saka.':''}</p>}
  <h3>Real sawaalon se jodi</h3>{d.pairs.length?<ul className="mt-list">{d.pairs.map(p=><li key={p.id}>{p.owner_grade||p.machine_grade} · {p.model1?.score} · {p.status} · {p.why}</li>)}</ul>:<p className="ch-muted">Abhi koi nahi.</p>}
  <h3>Issues</h3>{d.issues.length?<ul className="mt-list">{d.issues.map(i=><li key={i.id}>{i.kind}: {i.say} ({i.state})</li>)}</ul>:<p className="ch-muted">Koi nahi.</p>}
  <h3>History</h3><ul className="mt-list">{d.history.map((h,i)=><li key={i}>{new Date(h.at*1000).toLocaleString('en-IN')} · {h.kind} {h.detail?.field||h.detail?.role||''} {h.detail?.change||h.detail?.state||''}{h.detail?.note?' · '+h.detail.note:''}</li>)}</ul>
 </>;
}

export default function CardPanel({id,onClose}){
 const [d,setD]=useState(null);
 const load=useCallback(()=>api('/admin/matched/cards/'+id).then(setD).catch(e=>toast.error(e.message)),[id]);
 useEffect(()=>{load();},[load]);
 const save=async(k,body)=>{try{setD(await put(`/admin/matched/cards/${id}/fields/${k}`,{...body,expected_revision:d.revision}));toast.success('Save');return true;}catch(e){toast.error(e.message);if(e.status===409)load();return false;}};
 const drop=async k=>{try{setD(await del(`/admin/matched/cards/${id}/fields/${k}?expected_revision=${d.revision}`));}catch(e){toast.error(e.message);}};
 const reread=async()=>{try{await post(`/admin/matched/cards/${id}/reread`);toast.success('Line mein laga');load();}catch(e){toast.error(e.message);}};
 return <Sheet open onOpenChange={v=>{if(!v)onClose();}}><SheetContent side="right" className="mt-panel" data-testid="matched-card-panel">
  <SheetHeader><SheetTitle>{nl(d?.aits_id||id)}</SheetTitle></SheetHeader>
  <button type="button" className="mt-icon mt-close" onClick={onClose} aria-label="Band" data-testid="matched-card-close"><X size={16}/></button>
  {!d?<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>:<div className="mt-panel-body">
   <p className="ch-muted" data-testid="matched-card-summary">{d.family?.family||'—'} · Difficulty <b>{d.difficulty.value??'baaki'}</b> {d.difficulty.level&&<LevelChip level={d.difficulty.level} name={d.difficulty.band} testId="matched-card-level"/>}{d.difficulty.level_from==='B'?' (B ke score se)':''} · website: {d.link?.state==='held'?'Sawaal badla, card ruka':d.link?.state||'waiting'}{d.flags.length?' · '+d.flags.join(', '):''}</p>
   {d.link?.problems?.map(p=><p key={p.code} className="mt-say">{p.say}</p>)}
   <button type="button" className="ch-btn ghost" onClick={reread} disabled={d.link?.state!=='attached'} data-testid="matched-card-reread"><RotateCcw size={15}/>AI dobara padhe</button>
   <table className="mt-table"><thead><tr><th>Field</th><th>Value</th><th>Kahan se</th><th/></tr></thead><tbody>{SHOW.map(k=><Field key={k} k={k} d={d} save={save} drop={drop}/>)}</tbody></table>
   <Side d={d}/>
  </div>}
 </SheetContent></Sheet>;
}
