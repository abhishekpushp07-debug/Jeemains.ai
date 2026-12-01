// Score 200 hub: pick a target, WingFire (Fly to 200) or Bloodline (Push to 160).
import React,{useEffect,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {ArrowRight,ChevronLeft} from 'lucide-react';
import {api} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {Art,LOOK} from './parts';
import '../../score200.css';

const ORDER=['wingfire','bloodline'];
const CLS={wingfire:'wf',bloodline:'bl'};

function TrackCard({s,row,i}){
 const look=LOOK[s];
 return <Link to={'/score-200/'+s} className={'s2-card '+CLS[s]} style={{animationDelay:i*90+'ms'}} data-testid={'s2-hub-card-'+s}>
  <Art series={s}/>
  <span className="s2-card-tab">— {look.tag}</span>
  <div className="s2-card-in">
   <small>{look.name.toUpperCase()} · JEE MAIN</small>
   <h2>{look.name}.</h2>
   <p>Built for {look.correct} correct</p>
   <div className="s2-chips"><span>24 mocks</span><span>75 Qs · 3 hrs</span>{row?.live&&row.mocks>0&&<span data-testid={'s2-hub-open-'+s}>{row.mocks} open</span>}</div>
  </div>
  <span className="s2-arrow"><ArrowRight size={20}/></span>
 </Link>;
}

export default function Score200Hub(){
 usePageTitle('Score 200');
 const nav=useNavigate();
 const [d,setD]=useState(null);
 useEffect(()=>{const c=new AbortController();api('/score200/home',{signal:c.signal}).then(setD).catch(()=>setD({series:[]}));return()=>c.abort();},[]);
 const by=Object.fromEntries((d?.series||[]).map(r=>[r.series,r]));
 return <div className="s2-hub" data-testid="s2-hub-page"><div className="s2-wrap">
  <header className="s2-hub-head">
   <button type="button" className="s2-back" onClick={()=>nav('/home')} aria-label="Back" data-testid="s2-hub-back"><ChevronLeft size={22}/></button>
   <div><small>JEE MAIN · TARGET MOCKS</small><h1 data-testid="s2-hub-title">Score 200</h1></div>
  </header>
  <p className="s2-hub-label">PICK YOUR TARGET</p>
  <p className="s2-hub-text">Two tracks. 24 fixed mocks each, taken in order. Every mock is a full JEE Main paper: 75 questions, 3 hours.</p>
  {ORDER.map((s,i)=><TrackCard key={s} s={s} row={by[s]} i={i}/>)}
 </div></div>;
}
