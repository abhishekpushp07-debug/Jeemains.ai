// Score 200 hub (the app's look, 5 Dec): pick a target, WingFire (Fly to 200) or Bloodline (Push to 160), then BITSAT's own card (Beyond JEE).
// Each card is a folder: its edge (two complementary colours, a light running round it, glow.css) and its face (the colour, art, words).
import React,{useEffect,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {ArrowRight,ChevronLeft} from 'lucide-react';
import {api} from '../../lib/api';
import {useExamStructure} from '../../lib/catalog';
import {usePageTitle} from '../../lib/pageMeta';
import {Art,BitsatArt,LOOK,PAPER_LINE} from './parts';
import '../../score200.css';
import {PROFILE,SCORE_PATH} from '../../lib/examProfile';

const ORDER=['wingfire','bloodline'];
const CLS={wingfire:'wf',bloodline:'bl'};

const Card=({to,cls,i,testId,art,tab,children})=><Link to={to} className={'s2-card d6-edge '+cls} style={{animationDelay:i*90+'ms'}} data-testid={testId}>
 <span className="d6-ray" aria-hidden="true"/>
 <div className="s2-face d6-face">{art}<span className="s2-card-tab">— {tab}</span>{children}<span className="s2-arrow"><ArrowRight size={20}/></span></div>
</Link>;

function TrackCard({s,row,i}){
 const look=LOOK[s];
 return <Card to={SCORE_PATH+'/'+s} cls={CLS[s]} i={i} testId={'s2-hub-card-'+s} art={<Art series={s}/>} tab={look.tag}>
  <div className="s2-card-in">
   <small>{look.name.toUpperCase()} · {PROFILE.key.toUpperCase()}</small>
   <h2>{look.name}.</h2>
   <p>Built for {look.correct} correct</p>
   <div className="s2-chips"><span>{PROFILE.paper>100?`${row?.mocks||0} mocks`:'24 mocks'}</span><span>{PAPER_LINE}</span>{row?.done>0&&<span data-testid={'s2-hub-done-'+s}>{row.done}/{PROFILE.paper>100?row.mocks:24} done</span>}</div>
  </div>
 </Card>;
}

// BITSAT's own card, as in the app; it opens BITSAT's page (every section it has). Hidden on the website = no card.
function BitsatCard(){
 const {data,error}=useExamStructure('bitsat');
 if(error||!data||data.shown===false)return null;
 const tests=(data.sections||[]).reduce((n,s)=>n+(s.live_count||0),0);
 return <Card to="/exams/bitsat" cls="bt" i={2} testId="s2-hub-bitsat" art={<BitsatArt/>} tab="Beyond JEE">
  <div className="s2-card-in" data-testid="s2-hub-bitsat-all">
   <small>BITSAT · ALL-IN-ONE</small>
   <h2>BITSAT.</h2>
   <p className="s2-bt-sub">Full syllabus test series / PYQs / Chapter-wise</p>
   <div className="s2-chips">{tests>0&&<span data-testid="s2-hub-bitsat-tests">{tests} tests</span>}<span>5 subjects</span></div>
  </div>
 </Card>;
}

export default function Score200Hub(){
 usePageTitle(PROFILE.score_name);
 const nav=useNavigate();
 const [d,setD]=useState(null);
 useEffect(()=>{const c=new AbortController();api('/score200/home',{signal:c.signal}).then(setD).catch(()=>setD({series:[]}));return()=>c.abort();},[]);
 const by=Object.fromEntries((d?.series||[]).map(r=>[r.series,r]));
 return <div className="s2-hub" data-testid="s2-hub-page"><div className="s2-wrap">
  <header className="s2-hub-head">
   <button type="button" className="s2-back" onClick={()=>nav('/home')} aria-label="Back" data-testid="s2-hub-back"><ChevronLeft size={22}/></button>
   <div><small>{PROFILE.key.toUpperCase()} · TARGET MOCKS</small><h1 data-testid="s2-hub-title">{PROFILE.score_name}</h1></div>
  </header>
  <p className="s2-hub-label">PICK YOUR TARGET</p>
  <p className="s2-hub-text">Two tracks. {PROFILE.paper>100?'Fixed mocks':'24 fixed mocks each'}, taken in order. Every mock is a full {PROFILE.key} paper: {PROFILE.paper} questions, 3 hours.</p>
  {d&&!(d.series||[]).some(r=>r.live)&&<p className="s2-hub-empty" role="status" data-testid="s2-hub-empty">{PROFILE.score_name} ke mocks abhi taiyaar ho rahe hain. Jaise hi pehla mock Live hoga, woh yahin dikhega.</p>}
  {ORDER.map((s,i)=><TrackCard key={s} s={s} row={by[s]} i={i}/>)}
  {PROFILE.key==='JEE Main'&&<BitsatCard/>}
 </div></div>;
}
