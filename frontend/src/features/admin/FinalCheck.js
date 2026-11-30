import React,{useCallback,useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {CheckCircle2,Circle,Info,Loader2,Lock,RefreshCw} from 'lucide-react';
import {api} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import '../../levels.css';
import '../../final-check.css';

const ICON={done:CheckCircle2,todo:Circle,info:Info,wait:Lock};
const SAY={done:'Ho gaya',todo:'Baaki',info:'Dekhiye',wait:'Aapka faisla'};

function Step({s,n}){
 const I=ICON[s.state]||Circle;
 return <li className={'fc-step is-'+s.state} data-testid={'final-check-step-'+s.key}>
  <span className="fc-n">{n}</span><I size={18} aria-hidden="true" className="fc-icon"/>
  <div className="fc-text"><b>{s.title}</b><small data-testid={'final-check-line-'+s.key}>{s.line}</small></div>
  <span className="fc-state" data-testid={'final-check-state-'+s.key}>{SAY[s.state]}</span>
  {s.go?<Link to={s.go} className="fc-go" data-testid={'final-check-go-'+s.key}>Kholo</Link>:null}
 </li>;
}

export default function FinalCheck(){
 usePageTitle('Final check');
 const [d,setD]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(async()=>{setBusy(true);setError('');try{setD(await api('/admin/final-check'));}catch(e){setError(e.message);}finally{setBusy(false);}},[]);
 useEffect(()=>{load();},[load]);
 return <div className="lt-page" data-testid="final-check-page">
  <header className="lt-head"><h1>Final check</h1><p>Deploy se pehle, kram se. Yeh page sirf padhta hai: kuch nahi badalta, AI nahi chalta, koi secret nahi dikhta.</p></header>
  <div className="fc-bar">
   <b data-testid="final-check-count">{d?`${d.done} / ${d.total} ho gaye`:'…'}</b>
   <button type="button" className="fc-refresh" onClick={load} disabled={busy} data-testid="final-check-refresh">{busy?<Loader2 size={15} className="spin"/>:<RefreshCw size={15}/>}Dobara dekho</button>
   {d?<small className="ch-muted" data-testid="final-check-note">{d.note}</small>:null}
  </div>
  <ErrorBox error={error} retry={load}/>
  {d?<ol className="fc-list" data-testid="final-check-list">{d.steps.map((s,i)=><Step key={s.key} s={s} n={i+1}/>)}</ol>
   :!error?<p className="ch-muted" data-testid="final-check-loading"><Loader2 size={15} className="spin"/>Loading…</p>:null}
 </div>;
}
