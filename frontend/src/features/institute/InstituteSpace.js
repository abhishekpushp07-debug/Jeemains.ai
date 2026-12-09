import React,{Suspense,useCallback,useEffect,useState} from 'react';
import {NavLink,Navigate,Route,Routes,useNavigate,useParams} from 'react-router-dom';
import {api} from '../../lib/api';
import {useInstituteState,logoSrc,ROLE_LABEL,initials} from '../../lib/institute';
import {usePageTitle,useNoIndex} from '../../lib/pageMeta';
import {Loading,ErrorBox} from '../../components/Shared';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../components/ui/select';
import {TABS} from './tabs';
import {InstituteContext} from './instituteContext';
import '../../institute.css';

function Switcher({current}){
 const [mine,setMine]=useState(null);const nav=useNavigate();
 useEffect(()=>{const c=new AbortController();api('/institutes/mine',{signal:c.signal}).then(setMine).catch(()=>{});return()=>c.abort();},[]);
 const items=mine?.items||[];
 if(items.length<2)return null;
 return <Select value={current} onValueChange={v=>nav('/institute/'+v)}>
  <SelectTrigger className="inst-switcher" aria-label="Switch institute" data-testid="institute-switcher"><SelectValue/></SelectTrigger>
  <SelectContent>{items.map(i=><SelectItem key={i.id} value={i.id} data-testid={'institute-switch-'+i.id}>{i.name}</SelectItem>)}</SelectContent>
 </Select>;
}

function SpaceHeader({inst}){
 return <header className="inst-space-head" data-testid="institute-space-header">
  {inst.logo?<img className="inst-space-logo" src={logoSrc(inst.logo)} alt="" width="56" height="56"/>:<span className="inst-initials is-big" aria-hidden="true">{initials(inst.name)}</span>}
  <div className="inst-space-title"><h1 data-testid="institute-space-name">{inst.name}</h1><p><span data-testid="institute-space-city">{inst.city}</span><span className="inst-role" data-testid="institute-space-role">{ROLE_LABEL[inst.role]}</span></p></div>
  <Switcher current={inst.id}/>
 </header>;
}

function Problem({error}){
 const paused=error.status===423;
 return <div className="container page" data-testid={paused?'institute-paused':'institute-closed'}><div className="inst-problem"><h1>{paused?'This institute is paused':'This institute is not open to you'}</h1><p>{error.message}</p><NavLink to="/institute" className="btn btn-primary" data-testid="institute-problem-back">Back to Run Your Institute</NavLink></div></div>;
}

export default function InstituteSpace(){
 useNoIndex();
 const {iid}=useParams();const s=useInstituteState();
 const [inst,setInst]=useState(null),[error,setError]=useState(null);
 const load=useCallback(()=>api('/institutes/'+iid).then(v=>{setInst(v);setError(null);}).catch(setError),[iid]);
 useEffect(()=>{setInst(null);load();},[load]);
 usePageTitle(inst?inst.name:'Institute');
 if(s&&!s.open)return <Navigate to="/home" replace/>;
 if(error&&[403,404,423].includes(error.status))return <Problem error={error}/>;
 if(!inst)return error?<div className="container page"><ErrorBox error={error.message} retry={load}/></div>:<Loading/>;
 const tabs=TABS.filter(t=>t.roles.includes(inst.role)&&(!t.part||inst.parts?.[t.part]));
 return <InstituteContext.Provider value={{inst,reload:load}}>
  <div className="container page inst-space" data-testid="institute-space">
   <SpaceHeader inst={inst}/>
   <nav className="inst-tabs" aria-label="Institute" data-testid="institute-tabs">{tabs.map(t=><NavLink key={t.path} to={t.path?'/institute/'+iid+'/'+t.path:'/institute/'+iid} end={!t.path} data-testid={'institute-tab-'+(t.path||'overview')}><t.icon size={16} aria-hidden="true"/>{t.label}</NavLink>)}</nav>
   <section className="inst-main"><Suspense fallback={<Loading/>}><Routes>
    {tabs.map(t=><Route key={t.path} index={!t.path} path={t.path||undefined} element={<t.Page/>}/>)}
    <Route path="*" element={<Navigate to={'/institute/'+iid} replace/>}/>
   </Routes></Suspense></section>
  </div>
 </InstituteContext.Provider>;
}
