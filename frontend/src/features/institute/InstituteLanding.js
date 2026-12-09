import React,{useEffect,useState} from 'react';
import {Link,Navigate,useNavigate} from 'react-router-dom';
import {Building2,CalendarClock,ClipboardCheck,FolderOpen,FileText,UsersRound,ArrowRight,RotateCcw,KeyRound} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {useAuth} from '../../lib/auth';
import {useInstituteState,logoSrc,ROLE_LABEL,initials} from '../../lib/institute';
import {usePageTitle} from '../../lib/pageMeta';
import {Button} from '../../components/ui/button';
import {Input} from '../../components/ui/input';
import {Loading,ErrorBox} from '../../components/Shared';
import {ParentBox} from './parents/parentParts';
import '../../institute.css';

function JoinBox({onJoined}){
 const [code,setCode]=useState(''),[busy,setBusy]=useState(false),[note,setNote]=useState('');const nav=useNavigate();
 async function join(e){e.preventDefault();setBusy(true);setNote('');
  try{const r=await post('/institutes/join',{code:code.trim()});toast.success(r.message);if(r.status==='joined'){onJoined();nav('/institute/'+r.institute_id);}else{setNote(r.message);setCode('');}}
  catch(err){toast.error(err.message);}finally{setBusy(false);}}
 return <form className="inst-join" onSubmit={join} data-testid="institute-join">
  <span className="inst-offer-icon"><KeyRound size={20} aria-hidden="true"/></span>
  <div className="inst-join-body"><strong>Have a join code from your institute?</strong>
   <div className="inst-add-row"><Input value={code} maxLength={20} onChange={e=>setCode(e.target.value.toUpperCase())} placeholder="e.g. AK4XV9Q" aria-label="Join code" autoCapitalize="characters" data-testid="institute-join-code"/>
    <Button type="submit" className="btn btn-primary" disabled={busy||code.trim().length<4} data-testid="institute-join-submit">{busy?'Joining…':'Join'}</Button></div>
   {note&&<p className="inst-note" data-testid="institute-join-note">{note}</p>}</div>
 </form>;
}

const OFFER=[[UsersRound,'People and batches','Owner, managers, teachers and students. Staff by phone number, students by a join code or an Excel list.'],
 [CalendarClock,'Timetable that bends','Weekly classes with clash checks. A teacher on leave? Substitute, swap or reschedule in one tap.'],
 [ClipboardCheck,'Attendance in one tap','Mark a class, note the topic taught and attach the day’s files.'],
 [FolderOpen,'Drive for notes','Folders, big uploads that resume, shared with the right batches.'],
 [FileText,'DPPs and tests','Upload your own PDF; JeeLive’s cutter makes it a DPP or a timed test with ranks inside your institute.'],
 [Building2,'Free, and yours','Your students, papers and results stay inside your institute. Nothing is shown anywhere else.']];

function Offer(){
 return <ul className="inst-offer" data-testid="institute-offer-list">{OFFER.map(([Icon,title,text],i)=><li key={title} style={{animationDelay:i*60+'ms'}}><span className="inst-offer-icon"><Icon size={20} aria-hidden="true"/></span><div><strong>{title}</strong><p>{text}</p></div></li>)}</ul>;
}

function MyInstitutes({mine,onRestored}){
 async function restore(id){try{const r=await post('/institutes/'+id+'/restore');toast.success(r.message);onRestored();}catch(e){toast.error(e.message);}}
 return <div className="inst-mine" data-testid="institute-mine">
  {mine.items.map(i=><Link key={i.id} to={'/institute/'+i.id} className="inst-mine-card" data-testid={'institute-open-'+i.id}>
   {i.logo?<img src={logoSrc(i.logo)} alt="" width="48" height="48"/>:<span className="inst-initials" aria-hidden="true">{initials(i.name)}</span>}
   <span><strong>{i.name}</strong><small>{i.city} · {ROLE_LABEL[i.role]}{i.status==='suspended'?' · paused by JeeLive':''}</small></span>
   <ArrowRight size={18} aria-hidden="true"/>
  </Link>)}
  {mine.deleted.map(d=><div key={d.id} className="inst-mine-card is-deleted" data-testid={'institute-deleted-'+d.id}>
   <span className="inst-initials" aria-hidden="true">{initials(d.name)}</span>
   <span><strong>{d.name}</strong><small>Deleted · restore until {new Date(d.purge_after*1000).toLocaleDateString('en-IN',{day:'numeric',month:'short'})}</small></span>
   <Button variant="outline" size="sm" onClick={()=>restore(d.id)} data-testid={'institute-restore-'+d.id}><RotateCcw size={15}/>Restore</Button>
  </div>)}
 </div>;
}

export default function InstituteLanding(){
 usePageTitle('Run Your Institute for free');
 const s=useInstituteState();const {user,checking}=useAuth();
 const [mine,setMine]=useState(null),[error,setError]=useState(''),[reload,setReload]=useState(0);
 const phone=user?.access_type==='unverified_phone';
 useEffect(()=>{if(!s?.open||!phone)return undefined;const c=new AbortController();setError('');api('/institutes/mine',{signal:c.signal}).then(setMine).catch(e=>{if(!c.signal.aborted)setError(e.message);});return()=>c.abort();},[s?.open,phone,reload]);
 if(s===null||checking)return <Loading/>;
 if(!s.open)return <Navigate to={user?'/home':'/'} replace/>;
 const start=user?'/institute/start':'/login?next='+encodeURIComponent('/institute/start');
 const has=mine&&(mine.items.length||mine.deleted.length);
 return <div className="container page inst-landing" data-testid="institute-landing">
  <section className="inst-hero">
   <p className="inst-eyebrow">JeeLive Coaching</p>
   <h1 data-testid="institute-landing-title">Run your institute <span>for free</span></h1>
   <p className="inst-hero-text">Your whole teaching week in one place. Students join with their normal JeeLive account and a batch code.</p>
   <div className="inst-hero-actions">
    {(!mine||mine.can_start)&&<Button asChild className="btn btn-primary"><Link to={start} data-testid="institute-start-button">{has?'Start another institute':'Start your institute free'}<ArrowRight size={17}/></Link></Button>}
    {mine&&!mine.can_start&&<p className="inst-note" data-testid="institute-start-limit">One account can run up to {mine.owned_max} institutes.</p>}
   </div>
  </section>
  <ErrorBox error={error} retry={()=>setReload(v=>v+1)}/>
  {phone&&<JoinBox onJoined={()=>setReload(v=>v+1)}/>}
  {has?<section className="inst-block"><h2>Your institutes</h2><MyInstitutes mine={mine} onRestored={()=>setReload(v=>v+1)}/></section>:null}
  {phone&&<ParentBox/>}
  {user&&!phone&&<p className="inst-note" data-testid="institute-staff-note">Run Your Institute works with a JeeLive phone account. Staff logins use Super Admin.</p>}
  <section className="inst-block"><h2>What you get</h2><Offer/></section>
 </div>;
}
