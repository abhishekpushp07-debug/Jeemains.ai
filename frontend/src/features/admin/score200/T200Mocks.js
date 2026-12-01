// Score 200 › Mocks aur Crop: the 24 original mocks; Live only after every item is ready and the crop check passed.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import T200Gallery from './T200Gallery';

function MockCard({s,m,onOpen,reload}){
 const [busy,setBusy]=useState(false);const live=m.status==='live';
 async function flip(){setBusy(true);try{const r=await post(`/admin/score200/${s}/mocks/${m.mock}/live`,{on:!live});toast.success(r.message);reload();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 const c=m.count||{};
 return <div className="s2a-card" data-testid={'s2a-mock-'+m.mock}>
  <h3>Mock {String(m.mock).padStart(2,'0')}<span className={'s2a-chip '+(live?'ok':m.ready?'wait':'')} data-testid={'s2a-mock-status-'+m.mock}>{live?'Live':m.ready?'Taiyaar':'Draft'}</span></h3>
  <small>{m.phase}</small><br/>
  <small>{c.matched||0} matched · {c.held||0} held · {c.unresolved||0} unresolved · {c.crop||0} tasveer baaki · {m.attempts} attempts</small>
  {m.note&&<p><small>{m.note}</small></p>}
  {(m.blocked||[]).length>0&&<ul>{m.blocked.map(b=><li key={b}>{b}</li>)}</ul>}
  <div className="s2a-row"><button type="button" className="ch-btn" onClick={()=>onOpen(m.mock)} data-testid={'s2a-mock-gallery-'+m.mock}>Gallery / crop check</button>
   <button type="button" className="ch-btn" disabled={busy||(!live&&!m.ready)} onClick={flip} data-testid={'s2a-mock-live-'+m.mock}>{live?'Wapas lo':'Live karo'}</button></div>
 </div>;
}

export default function T200Mocks({s,refresh}){
 const [d,setD]=useState(null),[open,setOpen]=useState(null);
 const load=useCallback(()=>api(`/admin/score200/${s}/mocks`).then(setD).catch(e=>toast.error(e.message)),[s]);
 useEffect(()=>{if(!open)load();},[load,open]);
 if(open)return <T200Gallery s={s} mock={open} onBack={()=>{setOpen(null);refresh();}}/>;
 if(!d)return <p><Loader2 size={15} className="spin"/> Mock aa rahe hain…</p>;
 if(!d.mocks.length)return <p className="ch-muted" data-testid="s2a-mocks-empty">Pehle "PDF aur Dry run" mein PDF lagaiye.</p>;
 return <div className="s2a-grid" data-testid="s2a-mocks">{d.mocks.map(m=><MockCard key={m.mock} s={s} m={m} onOpen={setOpen} reload={()=>{load();refresh();}}/>)}</div>;
}
