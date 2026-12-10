// Level aur Tags › Class 11 / 12: every Live JEE Main chapter-wise test with its class, by the app's list; the owner can change one.
import React,{useEffect,useState} from 'react';
import {ChevronDown} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {HOME_EXAM} from '../../../lib/exams';

const VALUE={'11':11,'12':12,'':null};

function Row({x,onSaved}){
 const [busy,setBusy]=useState(false);
 const save=v=>{setBusy(true);put(`/admin/levels/${HOME_EXAM}/classes/`+x.id,{class_level:VALUE[v]}).then(r=>{onSaved({...x,...r});toast.success(`${x.title}: ${r.class_level?'Class '+r.class_level:'khaali'}`);}).catch(e=>toast.error(e.message)).finally(()=>setBusy(false));};
 return <li data-testid={'class-row-'+x.id}><span><b>{x.title}</b><small>{x.subject}{x.number?' · '+x.number:''}{x.chapter?' · '+x.chapter:''}{x.changed&&x.class_level!==x.default?' · aapne badla':''}</small></span>
  <select value={x.class_level?String(x.class_level):''} disabled={busy} onChange={e=>save(e.target.value)} aria-label={x.title+' ki class'} data-testid={'class-select-'+x.id}>
   <option value="11">Class 11</option><option value="12">Class 12</option><option value="">Khaali</option></select></li>;
}

export function ClassLevels(){
 const [open,setOpen]=useState(false),[items,setItems]=useState(null),[error,setError]=useState('');
 useEffect(()=>{if(!open||items)return undefined;let live=true;
  api(`/admin/levels/${HOME_EXAM}/classes`).then(d=>{if(live)setItems(d.items);}).catch(e=>{if(live)setError(e.message);});
  return()=>{live=false;};},[open,items]);
 const saved=x=>setItems(list=>list.map(y=>y.id===x.id?x:y));
 return <section className="lt-panel" data-testid="class-levels">
  <button type="button" className="lt-more" aria-expanded={open} onClick={()=>setOpen(v=>!v)} data-testid="class-levels-toggle"><ChevronDown size={15} aria-hidden="true"/>Class 11 / 12: har chapter-wise test</button>
  <p className="lt-sub">App ki list ke mutabiq. Kisi chapter ki class badalni ho to yahan badliye; test, attempt aur score nahi badalte.</p>
  {open&&error&&<p className="admin-note error" data-testid="class-levels-error">{error}</p>}
  {open&&items&&(items.length?<ul className="lt-classes" data-testid="class-levels-list">{items.map(x=><Row key={x.id} x={x} onSaved={saved}/>)}</ul>
   :<p className="lt-line" data-testid="class-levels-empty">Abhi koi Live chapter-wise test nahi hai.</p>)}
 </section>;
}
