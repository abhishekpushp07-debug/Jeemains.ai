// High chance chapter-wise page (?cw=weightage|pick, &step=next after the ticks). Only for a student the switch lets in; a chapter
// that left the list loses its tick quietly, with one short line.
import React,{useCallback,useEffect} from 'react';
import {Link,useNavigate,useSearchParams} from 'react-router-dom';
import {ArrowLeft,Flame,Loader2} from 'lucide-react';
import {useAuth} from '../../../lib/auth';
import {closedOf,dropGone,goneCount,seenGone,useCwStore,useHcChapters} from '../../../lib/hcChapterwise';
import {ErrorBox} from '../../Shared';
import {CwChapters} from './CwChapters';
import {CwCount} from './CwCount';
import {CwPick} from './CwPick';

function Gone(){
 const n=goneCount();
 if(!n)return null;
 return <p className="hc-cw-gone" role="status" data-testid="hc-cw-gone">{n} chuna hua chapter ab list mein nahi raha, uska tick hata diya.
  <button type="button" onClick={seenGone} data-testid="hc-cw-gone-ok">Theek hai</button></p>;
}

export function CwPage({way}){
 const {user}=useAuth(),nav=useNavigate(),[params,setParams]=useSearchParams();
 useCwStore(user?.id);
 const {data,error,reload}=useHcChapters();
 const step=params.get('step')==='next'?'next':'chapters';
 const go=useCallback(s=>setParams(s==='next'?{cw:way,step:'next'}:{cw:way}),[setParams,way]);
 useEffect(()=>{if(data)dropGone(data);},[data]);
 useEffect(()=>{window.scrollTo({top:0});},[step]);
 const onMade=id=>nav('/sets/'+id,{state:{returnTo:'/high-chance'}});
 const Next=way==='weightage'?CwCount:CwPick;
 return <div className="container page ch-page hc-page" data-testid="hc-cw-page">
  <Link className="breadcrumb" to={step==='next'?'/high-chance?cw='+way:'/high-chance'} data-testid="hc-cw-back"><ArrowLeft size={15}/>{step==='next'?'Chapters':'High chance'}</Link>
  {closedOf(error)?<section className="ch-card ch-empty" data-testid="hc-cw-closed"><h1><Flame size={18}/>Chapter-wise abhi band hai</h1><p>Tab tak High chance ka Random mock ya subject se sawaal chun kar mock banao.</p>
   <Link className="ch-btn" to="/high-chance" data-testid="hc-cw-closed-back">High chance</Link></section>
   :<ErrorBox error={error?.message} retry={reload}/>}
  {!data&&!error&&<p className="ch-muted" data-testid="hc-cw-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
  {data&&<><Gone/>{step==='chapters'?<CwChapters data={data} way={way} go={go}/>:<Next data={data} go={go} onMade={onMade} onStale={reload}/>}</>}
 </div>;
}
