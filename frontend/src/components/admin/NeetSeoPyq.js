// Phase 87 (G10 I): Super Admin home card for the NEET UG PYQ public pages (NeetLive; JeeLive keeps SeoPyqSwitch). Both switches Off by
// default. The ready count, "Roke gaye sawaal" with each reason (hold / let go), a 10-page sample, the word scan and the TEST-only scope.
import React,{useEffect,useState} from 'react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {Button} from '../ui/button';
import {Input} from '../ui/input';
import {Switch} from '../ui/switch';
import {SeoIndexNow} from './SeoIndexNow';
import '../../appfirst.css';

const HTML=(process.env.REACT_APP_BACKEND_URL||'')+'/api/pages';

function Toggle({label,on,busy,onChange,testId}){
 return <label className="app-first-switch-control"><Switch checked={!!on} disabled={busy} onCheckedChange={onChange} aria-label={label} data-testid={testId}/>
  <span>{label}: <b data-testid={testId+'-state'}>{on?'On':'Off'}</b></span></label>;
}

function HoldBox({paper,onHold}){
 const [n,setN]=useState('');
 return <form className="seo-neet-hold" onSubmit={e=>{e.preventDefault();onHold(paper,n).then(ok=>ok&&setN(''));}} data-testid={'seo-neet-hold-form-'+paper.year}>
  <Input value={n} onChange={e=>setN(e.target.value.replace(/\D/g,'').slice(0,3))} placeholder="Q no." inputMode="numeric" aria-label={`NEET UG ${paper.year}: sawaal number`} data-testid={'seo-neet-hold-n-'+paper.year}/>
  <Button type="submit" size="sm" variant="outline" disabled={!n} data-testid={'seo-neet-hold-'+paper.year}>Roko</Button></form>;
}

function Papers({d,onHold}){
 return <ul className="seo-neet-papers" data-testid="seo-neet-papers">{d.papers.map(p=><li key={p.set_id} data-testid={'seo-neet-paper-'+p.year}>
  <span><b>{p.title}</b> · {p.ready} of {p.total} taiyaar · key v{p.key_version}{p.test?' · TEST':''} · pages {p.open?'On':'Off'}{p.open?` · Google ${p.google?'On':'Off (noindex)'}`:''}</span>
  <HoldBox paper={p} onHold={onHold}/></li>)}</ul>;
}

function Held({d,onRelease}){
 if(!d.held.length)return <p className="admin-note" data-testid="seo-neet-held-empty">Roke gaye sawaal: koi nahi.</p>;
 return <details className="seo-pyq-held" data-testid="seo-neet-held"><summary>Roke gaye sawaal ({d.total-d.ready})</summary>
  <ul>{d.held_counts.map(h=><li key={h.reason} data-testid={'seo-neet-held-'+h.reason}>{h.why}: <b>{h.count}</b></li>)}</ul>
  <ul className="seo-pyq-held-list">{d.held.slice(0,200).map(h=><li key={h.set_id+h.question_id} data-testid={`seo-neet-held-row-${h.year}-${h.n}`}>NEET UG {h.year}{h.test?' (TEST)':''} · Q{h.n} ({h.subject}): {h.why}
   {h.reason==='held'&&<Button type="button" size="sm" variant="ghost" onClick={()=>onRelease(h)} data-testid={`seo-neet-release-${h.year}-${h.n}`}>Chhodo</Button>}</li>)}</ul>
 </details>;
}

function Sample({d}){
 if(!d.sample.length)return <p className="admin-note" data-testid="seo-neet-sample-empty">Namuna: abhi koi page taiyaar nahi.</p>;
 return <div data-testid="seo-neet-sample"><p className="admin-note"><b>Namuna (10 pages)</b>: key ledger ki abhi wali key hai.</p>
  <ol className="seo-neet-sample">{d.sample.map(s=><li key={s.path} data-testid={`seo-neet-sample-${s.n}`}>
   <a href={s.path} target="_blank" rel="noreferrer">{s.path}</a> · {s.subject} · key <b>{s.key.join(' / ')}</b>{s.test?' · TEST':''} · <a href={HTML+s.path} target="_blank" rel="noreferrer" data-testid={`seo-neet-sample-html-${s.n}`}>bina JS</a></li>)}</ol></div>;
}

// Phase 89 (pocket V): what Google and Bing read, in plain words; the two owner steps that are still open
function SeoHelp(){
 return <details className="seo-neet-help" data-testid="seo-neet-help"><summary>Google ke liye: sitemap, robots, Search Console</summary>
  <ul className="admin-note">
   <li><b>Sitemap</b>: https://neetlive.ai/sitemap.xml. Har publish (deploy) par banta hai: sirf public pages; Off pages, TEST pages, Super Admin aur /api kabhi nahi.</li>
   <li><b>robots.txt</b>: public pages khule; /super-admin, /studio aur /api/ band (guide ki tasveerein khuli).</li>
   <li><b>IndexNow (Bing)</b>: sirf live site, INDEXNOW_KEY set ho aur address neetlive.ai ho; har ghante naye pages. Preview kabhi nahi bhejta.</li>
   <li><b>Search Console</b>: abhi khaali (aapka kaam). G10 owner summary mein steps hain.</li>
   <li><b>Domain</b>: neetlive.ai ko Emergent Deploy › Domain mein jodna (aapka kaam). Tab tak Google ko kuch nahi dikhta.</li>
  </ul></details>;
}

export function NeetSeoPyq(){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const load=()=>api('/admin/seo/neet',{cache:'no-store'}).then(r=>{setD(r);setError('');}).catch(e=>setError(e.message));
 useEffect(()=>{load();},[]);
 async function act(fn){setBusy(true);try{const r=await fn();toast.success(r.message);await load();return true;}catch(e){toast.error(e.message);return false;}finally{setBusy(false);}}
 const flip=(key,v)=>act(()=>put('/admin/seo',{...{google_pages:d.switches.google_pages,pyq:d.switches.pyq},[key]:v}));
 const flipTest=(key,v)=>act(()=>put('/admin/seo/test-scope',{...d.test_scope,[key]:v}));
 const hold=(p,n)=>act(()=>put('/admin/seo/neet/hold',{set_id:p.set_id,number:Number(n),held:true}));
 if(!d)return <section className="admin-panel" data-testid="seo-neet-pyq"><h2>Google pages: NEET UG PYQ</h2><p className="admin-note">{error||'…'}</p></section>;
 return <section className="admin-panel seo-pyq-switch" data-testid="seo-neet-pyq">
  <div><h2>Google pages: NEET UG PYQ</h2>
   <p className="admin-note">PYQ pages On: har jaancha hua sawaal apne public page par (sawaal, chaaron options, paper ki abhi wali answer key; "Sirf mera hal" On ho to aapka hal). Off: har page 404. Google pages Off: pages noindex aur sitemap mein nahi.</p>
   <p className="admin-note" data-testid="seo-neet-counts"><b>{d.ready}</b> of {d.total} sawaal taiyaar · {d.papers.length} papers</p>
   <p className="admin-note" data-testid="seo-neet-scan">Shabd jaanch: {d.scan.pages} pages · {d.scan.hits.length?<b>{d.scan.hits.length} page par mana shabd</b>:'0 mana shabd'}</p></div>
  <div className="seo-pyq-toggles">
   <Toggle label="Google pages" on={d.switches.google_pages} busy={busy} onChange={v=>flip('google_pages',v)} testId="seo-neet-google-toggle"/>
   <Toggle label="PYQ pages" on={d.switches.pyq} busy={busy} onChange={v=>flip('pyq',v)} testId="seo-neet-pyq-toggle"/>
  </div>
  <Papers d={d} onHold={hold}/>
  <Held d={d} onRelease={h=>act(()=>put('/admin/seo/neet/hold',{set_id:h.set_id,question_id:h.question_id,held:false}))}/>
  <Sample d={d}/>
  <details className="seo-neet-test" data-testid="seo-neet-test-scope"><summary>Sirf TEST papers (jaanch ke liye)</summary>
   <p className="admin-note">Ye sirf "TEST…" naam wale papers kholta hai. Asli papers upar wale switches hi maante hain.</p>
   <div className="seo-pyq-toggles">
    <Toggle label="TEST: PYQ pages" on={d.test_scope.pyq} busy={busy} onChange={v=>flipTest('pyq',v)} testId="seo-neet-test-pyq-toggle"/>
    <Toggle label="TEST: Google pages" on={d.test_scope.google_pages} busy={busy} onChange={v=>flipTest('google_pages',v)} testId="seo-neet-test-google-toggle"/>
   </div></details>
  <SeoIndexNow/>
  <SeoHelp/>
 </section>;
}
