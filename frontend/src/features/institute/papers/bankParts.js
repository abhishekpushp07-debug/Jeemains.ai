import React,{useCallback,useEffect,useState} from 'react';
import {Check,Library,Loader2,Plus,Trash2} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {PrivateBookImage} from '../../../components/books/BookShared';
import {run} from '../people/peopleParts';
import {Pick} from '../timetable/ttParts';
import {DrawPanel} from './buildParts';

const TYPES=[['','All types'],['mcq','Single correct'],['integer','Numerical']];
const SHORT={Physics:'Physics',Chemistry:'Chemistry',Mathematics:'Maths'};
const SOURCE_NAME={chapters:'Chapter tests',aits:'All India (AITS)',high_chance:'High Chance',bloodline:'Bloodline',wingfire:'Wing Fire'};
const all=v=>v==='none'?'':v;

function Chips({items,value,onChange,testId}){
 return <div className="inst-chips" role="group">{items.map(([k,l])=><button type="button" key={k||'all'} className={'inst-chip'+(value===k?' is-on':'')} aria-pressed={value===k} onClick={()=>onChange(k)} data-testid={testId+'-'+(k||'all')}>{l}</button>)}</div>;
}

function BankCard({iid,item,on,toggle}){
 return <li className={'bk-card'+(on?' is-on':'')} data-testid={'bk-card-'+item.token}>
  <button type="button" className="bk-pick" aria-pressed={on} onClick={toggle} data-testid={'bk-pick-'+item.token}>{on?<Check size={16}/>:<Plus size={16}/>}<span className="sr-only">{on?'Chosen':'Choose'}</span></button>
  <div className="bk-body">
   <p className="bk-meta"><strong>Q{item.number}</strong> · {SHORT[item.subject]} · {item.type==='mcq'?'Single correct':'Numerical'}{item.level?' · '+item.level.replace('_',' '):''}<span> · {item.unit}</span></p>
   {item.pictures>0?<div className="pp-pictures">{Array.from({length:Math.min(item.pictures,2)},(_,i)=><PrivateBookImage key={i} path={`/institutes/${iid}/bank/pictures/${item.token}/${i}`} alt={'Question '+item.number} testId={`bk-pic-${item.token}-${i}`}/>)}</div>
    :<p className="bk-text">{item.text||'This question shows as a picture to students.'}</p>}
   <p className="bk-foot">{item.given_to.length>0&&<span className="bk-given" data-testid={'bk-given-'+item.token}>Given to {item.given_to.join(', ')}</span>}{!item.has_solution&&<span>No worked solution</span>}</p>
  </div></li>;
}

function Filters({over,f,set}){
 const src=over.sources.find(s=>s.id===f.source),units=src.units.filter(u=>!f.subject||u.subjects[f.subject]);
 return <div className="bk-filters">
  <Chips items={over.sources.map(s=>[s.id,`${s.name} (${s.count})`])} value={f.source} onChange={v=>set({source:v,unit:'',level:''})} testId="bk-source"/>
  <Chips items={[['','All subjects'],...Object.entries(SHORT).map(([k,l])=>[k,`${l} (${src.subjects[k]||0})`])]} value={f.subject} onChange={v=>set({subject:v,unit:''})} testId="bk-subject"/>
  <div className="wk-grid">
   <Pick label={f.source==='aits'?'Paper':'Chapter'} value={f.unit||'none'} onChange={v=>set({unit:all(v)})} none={f.source==='aits'?'All papers':'All chapters'} items={units.map(u=>({id:u.id,label:u.title}))} testId="bk-unit"/>
   {src.levels&&<Pick label="Level" value={f.level||'none'} onChange={v=>set({level:all(v)})} none="All levels" items={Object.entries(over.levels).map(([id,label])=>({id,label}))} testId="bk-level"/>}
   {over.batches.length>0&&<Pick label="Not yet given to" value={f.batch||'none'} onChange={v=>set({batch:all(v)})} none="Any batch" items={over.batches.map(b=>({id:b.id,label:b.name}))} testId="bk-batch"/>}
  </div>
  <Chips items={TYPES} value={f.type} onChange={v=>set({type:v})} testId="bk-type"/>
 </div>;
}

export function BankPanel({iid,base,revision,onDone}){
 const [over,setOver]=useState(null),[error,setError]=useState(''),[f,setF]=useState({source:'chapters',subject:'',unit:'',type:'',level:'',batch:''});
 const [list,setList]=useState(null),[chosen,setChosen]=useState([]),[busy,setBusy]=useState(false),[mode,setMode]=useState('pick');
 const loadOver=useCallback(()=>api(`/institutes/${iid}/bank`).then(o=>{setOver(o);setError('');setF(x=>({...x,source:o.sources.find(s=>s.count)?.id||x.source}));}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{loadOver();},[loadOver]);
 const fetchPage=useCallback(page=>{const q=new URLSearchParams({...f,fresh:f.batch?'true':'false',page:String(page)});
  return api(`/institutes/${iid}/bank/questions?${q}`).then(r=>setList(l=>page>1&&l?{...r,items:[...l.items,...r.items]}:r)).catch(e=>setError(e.message));},[iid,f]);
 useEffect(()=>{if(over){setList(null);fetchPage(1);}},[over,fetchPage]);
 const set=v=>setF(x=>({...x,...v}));
 const toggle=t=>setChosen(c=>c.includes(t)?c.filter(x=>x!==t):c.length>=100?c:[...c,t]);
 async function add(){setBusy(true);const ok=await run(()=>post(base+'/bank',{tokens:chosen,revision}),onDone);setBusy(false);if(ok)setChosen([]);}
 if(!over)return <section className="admin-panel" data-testid="bk-panel"><ErrorBox error={error} retry={loadOver}/>{!error&&<Loading/>}</section>;
 return <section className="admin-panel bk-panel" data-testid="bk-panel">
  <h2><Library size={18} aria-hidden="true"/> JeeLive's questions</h2>
  <p className="master-hint">Published JeeLive questions with their keys and solutions. They come into your paper exactly as JeeLive made them; you cannot change them. An All India paper's questions show only after its day has passed.</p>
  <p className="inst-muted inst-small" data-testid="bk-today">Papers started with JeeLive's questions today: {over.today.papers} of {over.today.cap}</p>
  <Filters over={over} f={f} set={set}/>
  <div className="inst-chips bd-modes" role="group" aria-label="How to choose">{[['pick','Pick one by one'],['draw','Random']].map(([k,l])=>
   <button type="button" key={k} className={'inst-chip'+(mode===k?' is-on':'')} aria-pressed={mode===k} onClick={()=>setMode(k)} data-testid={'bk-mode-'+k}>{l}</button>)}</div>
  {mode==='draw'?<DrawPanel key={f.source+f.subject} base={base} revision={revision} over={over} f={f} onDone={onDone}/>:<>
  <ErrorBox error={list?null:error} retry={()=>fetchPage(1)}/>
  {!list?<Loading/>:<>
   <p className="inst-small" data-testid="bk-total">{list.total} question{list.total===1?'':'s'}</p>
   {list.items.length?<ul className="bk-list" data-testid="bk-list">{list.items.map(it=><BankCard key={it.token} iid={iid} item={it} on={chosen.includes(it.token)} toggle={()=>toggle(it.token)}/>)}</ul>
    :<p className="inst-muted" data-testid="bk-empty">No questions here yet. Try another source or filter.</p>}
   {list.page<list.pages&&<Button variant="outline" onClick={()=>fetchPage(list.page+1)} data-testid="bk-more">Show more</Button>}</>}
  {chosen.length>0&&<div className="bk-bar" data-testid="bk-bar"><span data-testid="bk-chosen">{chosen.length} chosen</span>
   <Button variant="ghost" size="sm" onClick={()=>setChosen([])} data-testid="bk-clear">Clear</Button>
   <Button className="btn btn-primary" disabled={busy} onClick={add} data-testid="bk-add">{busy?<Loader2 size={16} className="spin"/>:<Plus size={16}/>}Add to the paper</Button></div>}</>}
 </section>;
}

export function JeeliveQuestion({base,q,edit,onRemove}){
 const j=q.jeelive;
 return <section className="admin-panel master-qform" data-testid="pp-jeelive-question">
  <div className="admin-panel-head"><h2>Question {q.number} <small className="inst-muted">· from JeeLive</small></h2>
   {edit&&<Button type="button" variant="ghost" size="sm" onClick={onRemove} data-testid="pp-jeelive-remove"><Trash2 size={15}/>Remove</Button>}</div>
  <p className="inst-muted inst-small" data-testid="pp-jeelive-origin">{SOURCE_NAME[j.source]} · {j.unit}{j.number?` · Q${j.number} there`:''}{j.level?' · '+j.level.replace('_',' '):''}</p>
  {j.pictures>0?<div className="pp-pictures" data-testid="pp-jeelive-pictures">{Array.from({length:j.pictures},(_,i)=><PrivateBookImage key={i} path={`${base}/questions/${q.id}/jeelive/${i}`} alt={'Question '+q.number} testId={`pp-jeelive-pic-${i}`}/>)}</div>
   :<p className="bk-text" data-testid="pp-jeelive-words">{j.words}</p>}
  <p data-testid="pp-jeelive-answer"><strong>{SHORT[q.subject]||q.subject} · {q.type==='mcq'?'Single correct':'Numerical'}</strong> · Key: {Array.isArray(q.answer)?q.answer.join(', '):String(q.answer??'')}</p>
  <p className="inst-muted inst-small">JeeLive's questions cannot be changed here; students see it exactly as JeeLive made it, with its solution.</p>
 </section>;
}

export function BankToggle({on,open,toggle}){
 if(!on)return null;
 return <Button variant="outline" onClick={toggle} data-testid="pp-bank-toggle"><Library size={15}/>{open?'One question at a time':"JeeLive's questions"}</Button>;
}
