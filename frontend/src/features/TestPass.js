// Owner's test account only (/test-pass): every All India day; an upcoming one is taken as this account's private "TEST" copy.
// The real paper, its day, other students and every rank never change.
import React,{useCallback,useEffect,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {ArrowLeft,FlaskConical,Loader2,Lock} from 'lucide-react';
import {api,post} from '../lib/api';
import {usePageTitle} from '../lib/pageMeta';
import '../testpass.css';

const STATE={upcoming:'Aane wala din',live:'Aaj live',start_closed:'Start band',ended:'Khatam',archive:'Practice'};
const when=s=>new Date(s+'T12:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',weekday:'short',day:'numeric',month:'short'});

function DayAction({d,busy,onMake}){
 const a=d.attempt,id=d.day;
 if(a&&a.status==='active')return <Link className="tp-btn ghost" to={'/attempts/'+a.id} data-testid={'tp-resume-'+id}>Resume</Link>;
 if(a)return <Link className="tp-btn ghost" to={'/results/'+a.id} data-testid={'tp-result-'+id}>Result{a.score!=null?` \u00b7 ${a.score}`:''}</Link>;
 if(d.copy_id)return <Link className="tp-btn" to={'/sets/'+d.copy_id} state={{returnTo:'/test-pass'}} data-testid={'tp-start-'+id}>Start</Link>;
 if(d.state!=='upcoming')return <span className="tp-note" data-testid={'tp-opened-'+id}>Series page se dijiye</span>;
 if(!d.ready)return <span className="tp-note" data-testid={'tp-not-ready-'+id}><Lock size={13}/>Paper abhi nahi laga</span>;
 return <button type="button" className="tp-btn" disabled={busy} onClick={()=>onMake(d)} data-testid={'tp-make-'+id}>{busy&&<Loader2 size={15} className="spin"/>}Test copy kholo</button>;
}

export default function TestPass(){
 usePageTitle('Test account \u00b7 AITS');
 const nav=useNavigate();
 const [d,setD]=useState(null),[err,setErr]=useState(''),[busy,setBusy]=useState('');
 const load=useCallback(()=>{api('/test-pass/aits').then(setD).catch(e=>setErr(e.message));},[]);
 useEffect(()=>{load();},[load]);
 async function make(day){
  setBusy(day.date);setErr('');
  try{const r=await post(`/test-pass/aits/${day.date}`);nav('/sets/'+r.set_id,{state:{returnTo:'/test-pass'}});}
  catch(e){setErr(e.message);setBusy('');}
 }
 if(!d)return <div className="tp-page">{err?<p className="tp-err" role="alert" data-testid="tp-error">{err}</p>:<p className="tp-note" data-testid="tp-loading"><Loader2 size={15} className="spin"/>Khul raha hai…</p>}</div>;
 return <div className="tp-page" data-testid="tp-page">
  <Link to="/" className="tp-back" data-testid="tp-back"><ArrowLeft size={16}/>Home</Link>
  <p className="tp-kick"><FlaskConical size={14}/>Owner ka test account</p>
  <h1 data-testid="tp-title">{d.series}</h1>
  <p className="tp-lead">Aane wale din ka paper yahan "TEST" copy ki tarah khulta hai, sirf is account ke liye. Asli paper, uska din, baaki students aur rank nahi badalte.</p>
  {err&&<p className="tp-err" role="alert" data-testid="tp-inline-error">{err}</p>}
  <ol className="tp-days" data-testid="tp-days">{d.days.map(x=><li key={x.date} className={'tp-day is-'+x.state} data-testid={'tp-day-'+x.day}>
   <span className="tp-num">{String(x.day).padStart(2,'0')}</span>
   <span className="tp-main"><b>{x.title}</b><small>{when(x.date)} · {STATE[x.state]||x.state}</small></span>
   <DayAction d={x} busy={busy===x.date} onMake={make}/>
  </li>)}</ol>
 </div>;
}
