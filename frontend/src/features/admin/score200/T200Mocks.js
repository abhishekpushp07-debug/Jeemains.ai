// Score 200 › Mocks aur Crop: the 24 original mocks; Live only after every item is ready and the crop check passed.
// The bar on top does it for many at once (same gates as one): crop check Pass for all, samples for every passed mock, Live for the chosen ones.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import T200Gallery from './T200Gallery';

function MockCard({s,m,picked,toggle,onOpen,reload}){
 const [busy,setBusy]=useState(false);const live=m.status==='live';
 async function flip(){setBusy(true);try{const r=await post(`/admin/score200/${s}/mocks/${m.mock}/live`,{on:!live});toast.success(r.message);reload();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 const c=m.count||{};
 return <div className={'s2a-card'+(picked?' is-picked':'')} data-testid={'s2a-mock-'+m.mock}>
  <h3><label className="s2a-pick"><input type="checkbox" checked={picked} disabled={live} onChange={()=>toggle(m.mock)} data-testid={'s2a-mock-pick-'+m.mock}/>Mock {String(m.mock).padStart(2,'0')}</label>
   <span className={'s2a-chip '+(live?'ok':m.ready?'wait':'')} data-testid={'s2a-mock-status-'+m.mock}>{live?'Live':m.ready?'Taiyaar':'Draft'}</span></h3>
  <small>{m.phase}{m.crop_passed?' · Crop Pass':''}</small><br/>
  <small>{c.matched||0} matched · {c.held||0} held · {c.unresolved||0} unresolved · {c.crop||0} tasveer baaki · {m.attempts} attempts</small>
  {m.note&&<p><small>{m.note}</small></p>}
  {(m.blocked||[]).length>0&&<ul>{m.blocked.map(b=><li key={b}>{b}</li>)}</ul>}
  <div className="s2a-row"><button type="button" className="ch-btn" onClick={()=>onOpen(m.mock)} data-testid={'s2a-mock-gallery-'+m.mock}>Gallery / crop check</button>
   <button type="button" className="ch-btn" disabled={busy||(!live&&!m.ready)} onClick={flip} data-testid={'s2a-mock-live-'+m.mock}>{live?'Wapas lo':'Live karo'}</button></div>
 </div>;
}

function AllBar({s,mocks,picked,setPicked,reload}){
 const [busy,setBusy]=useState(''),[res,setRes]=useState(null);
 const open=mocks.filter(m=>m.status!=='live').map(m=>m.mock),all=open.length>0&&open.every(n=>picked.includes(n));
 async function run(kind,path,body){setBusy(kind);try{const r=await post(`/admin/score200/${s}/all/${path}`,body);setRes(r);toast.success(r.message);
   if(kind==='live')setPicked([]);reload();}catch(e){toast.error(e.message,{duration:10000});}finally{setBusy('');}}
 const spin=k=>busy===k&&<Loader2 size={14} className="spin"/>;
 return <div className="s2a-card s2a-all" data-testid="s2a-all">
  <small data-testid="s2a-all-counts">{mocks.filter(m=>m.crop_passed).length}/{mocks.length} Crop Pass · {mocks.filter(m=>m.ready&&m.status!=='live').length} Live ke liye taiyaar · {mocks.filter(m=>m.status==='live').length} Live</small>
  <div className="s2a-row">
   <button type="button" className="ch-btn" disabled={!!busy} onClick={()=>run('crop','crop-pass',{})} data-testid="s2a-all-crop-pass">{spin('crop')}Sab ka Crop check Pass</button>
   <button type="button" className="ch-btn" disabled={!!busy} onClick={()=>run('samples','samples')} data-testid="s2a-all-samples">{spin('samples')}Pass walon ke Samples banao</button>
   <button type="button" className="ch-btn ghost" disabled={!!busy||!open.length} onClick={()=>setPicked(all?[]:open)} data-testid="s2a-all-pick">{all?'Chunav hatao':'Sab chuno'}</button>
   <button type="button" className="ch-btn" disabled={!!busy||!picked.length} onClick={()=>run('live','live',{mocks:picked})} data-testid="s2a-all-live">{spin('live')}Chune hue Live karo ({picked.length})</button>
  </div>
  {busy==='samples'&&<small className="ch-muted" data-testid="s2a-all-samples-wait">Har Pass mock ke 5 sample ban rahe hain, thoda samay lagega…</small>}
  {res&&<p data-testid="s2a-all-result"><small>{res.message}</small></p>}
 </div>;
}

export default function T200Mocks({s,refresh}){
 const [d,setD]=useState(null),[open,setOpen]=useState(null),[picked,setPicked]=useState([]);
 const load=useCallback(()=>api(`/admin/score200/${s}/mocks`).then(setD).catch(e=>toast.error(e.message)),[s]);
 useEffect(()=>{if(!open)load();},[load,open]);
 useEffect(()=>{setPicked([]);},[s]);
 useEffect(()=>{if(d)setPicked(p=>p.filter(n=>d.mocks.some(m=>m.mock===n&&m.status!=='live')));},[d]);
 if(open)return <T200Gallery s={s} mock={open} onBack={()=>{setOpen(null);refresh();}}/>;
 if(!d)return <p><Loader2 size={15} className="spin"/> Mock aa rahe hain…</p>;
 if(!d.mocks.length)return <p className="ch-muted" data-testid="s2a-mocks-empty">Pehle "PDF aur Dry run" mein PDF lagaiye.</p>;
 const reload=()=>{load();refresh();};
 const toggle=n=>setPicked(p=>p.includes(n)?p.filter(x=>x!==n):[...p,n]);
 return <>
  <AllBar s={s} mocks={d.mocks} picked={picked} setPicked={setPicked} reload={reload}/>
  <div className="s2a-grid" data-testid="s2a-mocks">{d.mocks.map(m=><MockCard key={m.mock} s={s} m={m} picked={picked.includes(m.mock)} toggle={toggle} onOpen={setOpen} reload={reload}/>)}</div>
 </>;
}
