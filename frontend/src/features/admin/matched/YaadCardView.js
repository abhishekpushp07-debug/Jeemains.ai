// Matched › Yaad › one card: the paper's fixed facts, every field with where it came from, and every place the question sits.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,X,Check,RotateCcw,Pencil} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {say,MISSING,AI} from './yaadSay';
import YaadCardEdit from './YaadCardEdit';
import YaadCardJoin from './YaadCardJoin';

const Row=({k,v,from,id})=><div className="yc-kv" data-testid={'yaad-card-field-'+id}><span className="yc-k">{k}</span><span className="yc-v">{v||<i className="ch-muted">khaali</i>}</span>
 <span className="yc-from">{v?say(from):''}</span></div>;

function Fields({c,names}){
 const p=c?.path||{},pv=p.value||{},pf=p.from||{},t=c?.tags||{},d=c?.difficulty||{},lv=c?.level;
 const sc=(c?.scores||{}).value||{},sf=(c?.scores||{}).from||{};
 return <div data-testid="yaad-card-fields">
  <Row id="chapter" k="Chapter" v={pv.chapter} from={pf.chapter}/><Row id="topic" k="Topic" v={pv.topic} from={pf.topic}/><Row id="subtopic" k="Subtopic" v={pv.subtopic} from={pf.subtopic}/>
  {Object.entries(names.tags).map(([f,n])=><Row key={f} id={f.toLowerCase()} k={`${f} · ${n}`} v={(t.value||{})[f]} from={t.from}/>)}
  <Row id="difficulty" k="Difficulty" v={d.value!=null?String(d.value):''} from={d.from}/>
  <Row id="level" k="Level" v={lv?names.levels[lv.value]||lv.value:''} from={lv?.from}/>
  <div className="yc-kv" data-testid="yaad-card-field-scores"><span className="yc-k">Score</span><span className="yc-v">{names.scores.filter(k=>sc[k]!=null).map(k=><span key={k} className="yc-chip">{k.replace(/_/g,' ')} {sc[k]} · {say(sf[k])}</span>)}
   {!names.scores.some(k=>sc[k]!=null)&&<i className="ch-muted">khaali</i>}</span><span className="yc-from"/></div>
 </div>;
}

function Reading({d,reload,onChanged}){
 const a=d.ai_read;
 if(!a)return null;
 const send=async(path,body)=>{try{const r=await post(path,body);toast.success(r.message);await reload();onChanged&&onChanged();}catch(e){toast.error(e.message);}};
 return <div className="mt-row" data-testid="yaad-card-reading"><span className="ch-muted">AI padhai: {AI[a.state]||a.state}{a.why?` (${a.why})`:''}{a.key_agrees===false?' · AI ke hisaab se key alag':''}
  {d.review?` · aapne ${d.review.ok?'theek':'galat'} kaha`:''}</span>
  {a.state==='done'&&<><button type="button" onClick={()=>send(`/admin/matched/yaad/cards/${d.id}/review`,{ok:true})} data-testid="yaad-card-ok"><Check size={14}/>Theek</button>
   <button type="button" onClick={()=>send(`/admin/matched/yaad/cards/${d.id}/review`,{ok:false})} data-testid="yaad-card-bad"><X size={14}/>Galat</button></>}
  {(a.state==='failed'||a.state==='held')&&<button type="button" onClick={()=>send('/admin/matched/yaad/padhai/retry',{ids:[d.id]})} data-testid="yaad-card-retry"><RotateCcw size={14}/>Dobara padho</button>}
 </div>;
}

export default function YaadCardView({id,onClose,onChanged}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[edit,setEdit]=useState(false);
 const load=useCallback(()=>api('/admin/matched/yaad/cards/'+id).then(setD).catch(e=>setError(e.message)),[id]);
 useEffect(()=>{setD(null);setError('');setEdit(false);load();},[load]);
 if(error)return <div className="yc-view" data-testid="yaad-card-error">{error}</div>;
 if(!d)return <div className="yc-view"><Loader2 size={14} className="spin"/>Card khul raha hai…</div>;
 const c=d.card;
 return <div className="yc-view" data-testid="yaad-card-view">
  <div className="mt-row"><b data-testid="yaad-card-id">{d.id}</b>{!d.gone&&!edit&&<button type="button" onClick={()=>setEdit(true)} data-testid="yaad-card-edit-open"><Pencil size={14}/>Badlo</button>}
   <button type="button" onClick={onClose} aria-label="Band karo" data-testid="yaad-card-close"><X size={14}/></button></div>
  <p className="ch-muted" data-testid="yaad-card-facts">{d.facts.subject} · {d.facts.type==='integer'?'Numerical':'MCQ'} · Answer {d.facts.answer.join(', ')||'—'}{d.facts.pictures?' · picture wala':''}
   {' · '}{c?(c.state==='full'?'sab khaane bhare':'baaki: '+c.missing.map(m=>MISSING[m]||m).join(', ')):'khaane abhi bane nahi'} · padhai {d.read.state||'—'}{d.read.reused?` (${d.read.reused} se)`:''}</p>
  <p className="yc-text" data-testid="yaad-card-text">{d.text}</p>
  <Reading d={d} reload={load} onChanged={onChanged}/>
  {d.options.some(Boolean)&&<ul className="yc-opts" data-testid="yaad-card-options">{d.options.map((o,i)=><li key={i}><b>{'ABCD'[i]}.</b> {o||'—'}</li>)}</ul>}
  {edit?<YaadCardEdit d={d} onCancel={()=>setEdit(false)} onSaved={x=>{setD(x);setEdit(false);onChanged&&onChanged();}}/>:<Fields c={c} names={d.names}/>}
  <h4 className="yc-h">Kahan-kahan hai ({d.locations.length})</h4>
  <ul className="yc-locs" data-testid="yaad-card-locations">{d.locations.map((l,i)=><li key={i}>{l.section} · {l.label}</li>)}</ul>
  <YaadCardJoin yid={d.id} onChanged={()=>{load();onChanged&&onChanged();}}/>
 </div>;
}
