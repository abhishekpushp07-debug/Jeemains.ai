// Super Admin home: the owner's switches for the JEE Main PYQ Google pages (SEO Phase 1 · pocket 4, 6 Dec 2026). Both Off = no PYQ page is
// built. On: the next publish builds a page for every question that passed the check; the rest are listed here with their reason.
import React,{useEffect,useState} from 'react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {Switch} from '../ui/switch';
import {SeoIndexNow} from './SeoIndexNow';
import {PROFILE} from '../../lib/examProfile';
import '../../appfirst.css';

function Toggle({label,on,busy,onChange,testId}){
 return <label className="app-first-switch-control"><Switch checked={!!on} disabled={busy} onCheckedChange={onChange} aria-label={label} data-testid={testId}/>
  <span>{label}: <b data-testid={testId+'-state'}>{on?'On':'Off'}</b></span></label>;
}

export function SeoPyqSwitch(){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false);
 const load=()=>api('/admin/seo',{cache:'no-store'}).then(setD).catch(e=>toast.error(e.message));
 useEffect(()=>{load();},[]);
 async function flip(key,v){setBusy(true);try{const r=await put('/admin/seo',{google_pages:d.google_pages,pyq:d.pyq,[key]:v});toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 if(!d)return <section className="admin-panel" data-testid="seo-pyq-switch"><h2>Google pages: {PROFILE.key} PYQ</h2><p className="admin-note">…</p></section>;
 return <section className="admin-panel seo-pyq-switch" data-testid="seo-pyq-switch">
  <div><h2>Google pages: {PROFILE.key} PYQ</h2>
   <p className="admin-note">On: agle publish par har jaancha hua PYQ sawaal apne public page par aayega (sawaal, options, answer key, step-by-step solution), Google ke liye. Sawaal ka text Matched › Real papers ki AI padhai se aata hai: wahan jitne padhe jaayenge, utne pages banenge. Off: koi PYQ page nahi banega. Off karne ke baad turant publish karein: tab tak pehle bane pages dikhte rahenge, par unki tasveerein nahi.</p>
   <p className="admin-note" data-testid="seo-pyq-counts"><b>{d.ready}</b> of {d.total} sawaal taiyaar · {d.papers} papers</p></div>
  <div className="seo-pyq-toggles">
   <Toggle label="Google pages" on={d.google_pages} busy={busy} onChange={v=>flip('google_pages',v)} testId="seo-master-toggle"/>
   <Toggle label="PYQ pages" on={d.pyq} busy={busy} onChange={v=>flip('pyq',v)} testId="seo-pyq-toggle"/>
  </div>
  {d.held_counts.length>0&&<details className="seo-pyq-held" data-testid="seo-pyq-held"><summary>Roke gaye sawaal ({d.total-d.ready})</summary>
   <ul>{d.held_counts.map(h=><li key={h.reason} data-testid={'seo-held-'+h.reason}>{h.why}: <b>{h.count}</b></li>)}</ul>
   <ul className="seo-pyq-held-list">{d.held.filter(h=>h.reason!=='unread').slice(0,200).map(h=><li key={h.slug+h.n}>{h.paper} · Q{h.n} ({h.subject}): {h.why}</li>)}</ul>
  </details>}
  <SeoIndexNow/>
 </section>;
}
