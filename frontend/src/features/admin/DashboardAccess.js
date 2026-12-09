import React,{useCallback,useEffect,useState} from 'react';
import {KeyRound,Loader2,RefreshCw,ShieldCheck,ShieldOff} from 'lucide-react';
import {api,put} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import '../../levels.css';
import '../../dashboard-access.css';

const when=t=>t?new Date(t*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit',second:'2-digit'}):'Never';

function FeedSwitch({on,busy,onChange}){
 const [ask,setAsk]=useState(false);
 if(ask) return <div className="da-ask" data-testid="dash-feed-confirm"><b>Switch the feed off now?</b><span>JLive Command stops getting data at once. Students see no change.</span>
  <div className="da-row"><button type="button" className="da-btn is-danger" disabled={busy} onClick={()=>{setAsk(false);onChange(false);}} data-testid="dash-feed-off-confirm">Switch off</button>
  <button type="button" className="da-btn" onClick={()=>setAsk(false)} data-testid="dash-feed-off-cancel">Keep on</button></div></div>;
 return <div className="da-row">
  <span className={'da-pill'+(on?' is-on':'')} data-testid="dash-feed-state">{on?<ShieldCheck size={15}/>:<ShieldOff size={15}/>}{on?'On':'Off'}</span>
  {on?<button type="button" className="da-btn" disabled={busy} onClick={()=>setAsk(true)} data-testid="dash-feed-off">Switch off</button>
   :<button type="button" className="da-btn is-go" disabled={busy} onClick={()=>onChange(true)} data-testid="dash-feed-on">Switch on</button>}
 </div>;
}

function KeyCard({d}){
 return <section className="da-card" data-testid="dash-key-card">
  <h2><KeyRound size={17}/>Dashboard key</h2>
  <p data-testid="dash-key-state">{d.key_set?'Set (CEO_DASHBOARD_KEY, sent as X-CEO-Key). It is never shown here.':'Not set yet. Add CEO_DASHBOARD_KEY (at least 24 characters) in Secrets.'}</p>
  <p className="da-muted">To replace it: change CEO_DASHBOARD_KEY in Secrets, then paste the same value into the dashboard project's secret settings. Never in chat or files.</p>
  <dl className="da-facts">
   <div><dt>Last used</dt><dd data-testid="dash-last-used">{when(d.last_used_at)}</dd></div>
   <div><dt>Calls, 24 h</dt><dd data-testid="dash-calls">{d.calls_24h}</dd></div>
   <div><dt>Refused, 24 h</dt><dd data-testid="dash-refused">{d.refused_24h}</dd></div>
   <div><dt>Contract</dt><dd data-testid="dash-contract">{d.contract_version}</dd></div>
  </dl>
 </section>;
}

function AccessLog({rows,days}){
 return <section className="da-card" data-testid="dash-log">
  <h2>Access log</h2>
  <p className="da-muted">The newest 100 calls. Only the address, the time and the answer are kept ({days} days): never a phone, a name, a search or a PDF.</p>
  {rows.length?<ol className="da-log">{rows.map((r,i)=><li key={i} className={r.allowed?'':'is-refused'} data-testid={'dash-log-row-'+i}>
   <time>{when(r.at)}</time><code>{r.method} {r.path}</code><b>{r.allowed?'Allowed':'Refused'} · {r.code}</b></li>)}</ol>
   :<p className="da-muted" data-testid="dash-log-empty">No calls yet.</p>}
 </section>;
}

export default function DashboardAccess(){
 usePageTitle('Dashboard access');
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(async()=>{setBusy(true);setError('');try{setD(await api('/admin/ceo-feed'));}catch(e){setError(e.message);}finally{setBusy(false);}},[]);
 useEffect(()=>{load();},[load]);
 const change=async on=>{setBusy(true);setError('');try{await put('/admin/ceo-feed',{on});await load();}catch(e){setError(e.message);setBusy(false);}};
 return <div className="lt-page" data-testid="dashboard-access-page">
  <header className="lt-head"><h1>Dashboard access</h1><p>JLive Command reads the website's data through this read-only feed: AITS days, attempts, the student's own PDF, registrations and finished papers. Students see no change.</p></header>
  <ErrorBox error={error} retry={load}/>
  {d?<>
   <section className="da-card" data-testid="dash-feed-card"><h2>Feed</h2><FeedSwitch on={d.on} busy={busy} onChange={change}/>
    <button type="button" className="da-btn is-quiet" onClick={load} disabled={busy} data-testid="dash-refresh">{busy?<Loader2 size={15} className="spin"/>:<RefreshCw size={15}/>}Refresh</button></section>
   <KeyCard d={d}/>
   <AccessLog rows={d.log} days={d.keep_days}/>
  </>:!error?<p className="da-muted" data-testid="dash-loading"><Loader2 size={15} className="spin"/>Loading…</p>:null}
 </div>;
}
