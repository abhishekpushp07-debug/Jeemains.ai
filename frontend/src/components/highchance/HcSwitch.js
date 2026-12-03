// Super Admin › High chance: the chapter-wise switch, three states (Off as it starts / only the owner's test account / all students).
import React,{useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {put} from '../../lib/api';

const STATES=[['off','Off'],['test','Sirf test account'],['all','Sab students']];

export function HcSwitch({d,onPage}){
 const [busy,setBusy]=useState(''),now=d.chapterwise||'off';
 async function pick(k){if(k===now)return;setBusy(k);
  try{const r=await put('/admin/high-chance/jee-main/chapterwise',{state:k,expected_revision:d.revision});toast.success(r.message,{duration:8000});onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 return <section className="ch-card hc-switch" data-testid="hc-switch-chapterwise">
  <div><b>Chapter-wise</b><small>Test account = Students mein "Test account" aur "Aage ke AITS" wala phone. Abhi students ko kuch naya nahi dikhta.</small></div>
  <div className="hc-seg" role="radiogroup" aria-label="Chapter-wise">{STATES.map(([k,l])=><button key={k} type="button" role="radio" aria-checked={now===k}
   className={now===k?'is-on':''} disabled={!!busy} onClick={()=>pick(k)} data-testid={'hc-switch-chapterwise-'+k}>{busy===k&&<Loader2 size={14} className="spin"/>}{l}</button>)}</div>
 </section>;
}
