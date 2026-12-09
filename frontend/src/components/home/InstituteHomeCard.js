import React,{useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {Building2,ChevronRight} from 'lucide-react';
import {api} from '../../lib/api';
import {useAuth} from '../../lib/auth';
import {useInstituteState,logoSrc,ROLE_LABEL,initials} from '../../lib/institute';
import {SectionLabel} from './HomeParts';
import './institute-home.css';

function Mark({inst}){
 return inst.logo?<img className="inst-home-logo" src={logoSrc(inst.logo)} alt="" width="52" height="52" loading="lazy"/>:<span className="pc-icon mf-icon inst-home-initials" aria-hidden="true">{initials(inst.name)}</span>;
}

// Home's "Run Your Institute for free": an institute's members open it; everyone else sees the free offer. Nothing while the switch is closed.
export function InstituteHomeCard(){
 const s=useInstituteState();const {user}=useAuth();const [mine,setMine]=useState(null);
 const phone=user?.access_type==='unverified_phone'||user?.role==='student';
 useEffect(()=>{if(!s?.open||!phone)return undefined;const c=new AbortController();api('/institutes/mine',{signal:c.signal}).then(setMine).catch(()=>{});return()=>c.abort();},[s?.open,phone]);
 if(!s?.open)return null;
 const list=(mine?.items||[]).slice(0,2);
 return <section data-testid="home-institute-section">
  <SectionLabel title="Run Your Institute" to="/institute" testId="home-institute-view-all"/>
  {list.length?list.map(i=><Link key={i.id} to={'/institute/'+i.id} className="misfire-card inst-home-card" data-testid={'home-institute-open-'+i.id}>
   <Mark inst={i}/>
   <span className="mf-body"><span className="mf-title">{i.name}</span><span className="mf-sub">{i.status==='suspended'?'Paused by JeeLive for now':'Open my institute: today’s classes, notes and tests'}</span>
    <span className="mf-chips"><b>{ROLE_LABEL[i.role]}</b><b>{i.city}</b></span></span>
   <ChevronRight size={20} className="mf-go" aria-hidden="true"/>
  </Link>):<Link to="/institute" className="misfire-card inst-home-card" data-testid="home-institute-offer">
   <span className="pc-icon mf-icon"><Building2 size={26} strokeWidth={1.6}/></span>
   <span className="mf-body"><span className="mf-title">RUN YOUR INSTITUTE</span><span className="mf-sub">Batches, timetable, attendance, notes and tests for your coaching, free</span>
    <span className="mf-chips"><b>Free</b><b>Join with a code</b></span></span>
   <ChevronRight size={20} className="mf-go" aria-hidden="true"/>
  </Link>}
 </section>;
}
