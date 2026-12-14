// Matched › Yaad › one card › "Badlo": the owner's own chapter path, 10 tags, scores and level. His value beats every sheet and AI
// reading; "Mera hatao" gives a part back to them. Only what he changed is sent.
import React,{useEffect,useState} from 'react';
import {Loader2,Save,Undo2} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';

const same=(a,b)=>JSON.stringify(a??null)===JSON.stringify(b??null);

function Clear({part,mine,send}){
 return mine[part]?<button type="button" onClick={()=>send({clear:[part]})} data-testid={'yaad-edit-clear-'+part}><Undo2 size={13}/>Mera hatao</button>:null;
}

export default function YaadCardEdit({d,onSaved,onCancel}){
 const [o,setO]=useState(null),[f,setF]=useState(null),[busy,setBusy]=useState(false);
 const c=d.card||{},n=d.names;
 useEffect(()=>{api(`/admin/matched/card/${d.id}/edit`).then(x=>{setO(x);const m=x.mine||{};
  setF({path:m.path||{chapter:'',topic:'',subtopic:'',...((c.path||{}).value||{})},tags:m.tags||{...((c.tags||{}).value||{})},scores:{...(m.scores||{})},level:m.level||''});})
  .catch(e=>toast.error(e.message));},[d.id]);// eslint-disable-line react-hooks/exhaustive-deps
 if(!o||!f)return <p className="ch-muted"><Loader2 size={14} className="spin"/>Khul raha hai…</p>;
 const m=o.mine||{},start={path:m.path||{chapter:'',topic:'',subtopic:'',...((c.path||{}).value||{})},tags:m.tags||((c.tags||{}).value||{}),scores:m.scores||{},level:m.level||''};
 const send=async body=>{setBusy(true);try{const r=await put(`/admin/matched/card/${d.id}/edit`,body);toast.success(r.message);onSaved(r.card);}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 const save=()=>{const b={};
  if(!same(f.path,start.path))b.path=f.path;
  if(!same(f.tags,start.tags))b.tags=f.tags;
  const sc={};n.scores.forEach(k=>{const v=f.scores[k];const was=start.scores[k];const nv=v===''||v==null?null:Number(v);if(nv!==(was??null))sc[k]=Number.isInteger(nv)||nv===null?nv:v;});
  if(Object.keys(sc).length)b.scores=sc;
  if(f.level!==start.level)b.level=f.level;
  if(!Object.keys(b).length){toast('Kuch nahi badla.');return;}send(b);};
 const set=(part,k,v)=>setF(x=>({...x,[part]:{...x[part],[k]:v}}));
 const topics=(o.chapters||{})[f.path.chapter]||[],cur=(c.scores||{}).value||{};
 return <div className="yc-edit" data-testid="yaad-card-edit">
  <datalist id="yc-chapters">{Object.keys(o.chapters||{}).map(x=><option key={x} value={x}/>)}</datalist>
  <datalist id="yc-topics">{topics.map(x=><option key={x} value={x}/>)}</datalist>
  <div className="yc-edit-h"><b>Raasta</b><Clear part="path" mine={m} send={send}/></div>
  {['chapter','topic','subtopic'].map(k=><label key={k} className="yc-edit-row"><span>{k[0].toUpperCase()+k.slice(1)}</span>
   <input value={f.path[k]||''} list={k==='chapter'?'yc-chapters':k==='topic'?'yc-topics':undefined} maxLength={k==='subtopic'?300:200} onChange={e=>set('path',k,e.target.value)} data-testid={'yaad-edit-'+k}/></label>)}
  <div className="yc-edit-h"><b>Tags</b> <small className="ch-muted">zaroori: {o.required.join(', ')}</small><Clear part="tags" mine={m} send={send}/></div>
  {Object.entries(n.tags).map(([k,name])=><label key={k} className="yc-edit-row"><span>{k} · {name}</span>
   {o.choices[k]?<select value={f.tags[k]||''} onChange={e=>set('tags',k,e.target.value)} data-testid={'yaad-edit-'+k.toLowerCase()}><option value="">—</option>{o.choices[k].map(x=><option key={x} value={x}>{x}</option>)}</select>
    :<input value={f.tags[k]||''} maxLength={400} onChange={e=>set('tags',k,e.target.value)} data-testid={'yaad-edit-'+k.toLowerCase()}/>}</label>)}
  <div className="yc-edit-h"><b>Level</b><Clear part="level" mine={m} send={send}/></div>
  <select value={f.level} onChange={e=>setF(x=>({...x,level:e.target.value}))} data-testid="yaad-edit-level"><option value="">Score se apne aap</option>{Object.entries(n.levels).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select>
  <div className="yc-edit-h"><b>Score</b> <small className="ch-muted">{o.scale[0]}–{o.scale[1]}; khaali = sheet ya AI wala</small><Clear part="scores" mine={m} send={send}/></div>
  <div className="yc-edit-scores">{n.scores.map(k=><label key={k}><span>{k.replace(/_/g,' ')}</span><input type="number" min={o.scale[0]} max={o.scale[1]} step="1" value={f.scores[k]??''}
   placeholder={cur[k]!=null?String(cur[k]):''} onChange={e=>set('scores',k,e.target.value)} data-testid={'yaad-edit-score-'+k}/></label>)}</div>
  <div className="mt-row" style={{marginTop:10}}><button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="yaad-edit-save">{busy?<Loader2 size={14} className="spin"/>:<Save size={14}/>}Save</button>
   <button type="button" onClick={onCancel} data-testid="yaad-edit-cancel">Band karo</button></div>
 </div>;
}
