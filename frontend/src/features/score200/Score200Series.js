// Score 200 series page (Bloodline / WingFire): the 24 original mocks in order and the student's own "fresh paper" (weightage) papers.
import React,{useCallback,useEffect,useState} from 'react';
import {Navigate,useNavigate,useParams} from 'react-router-dom';
import {ChevronLeft,Loader2} from 'lucide-react';
import {api,post} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import {Art,LOOK,MockRow,Stats,WhyBox,rowState} from './parts';
import '../../score200.css';

const SERIES=['bloodline','wingfire'];

function Hero({s,look,onBack}){
 return <section className="s2-hero" data-testid="s2-hero"><Art series={s}/><div className="s2-hero-in">
  <button type="button" className="s2-back" onClick={onBack} aria-label="Back" data-testid="s2-back"><ChevronLeft size={22}/></button>
  <p className="s2-eyebrow">SCORE 200 · JEE MAIN</p>
  <h1 className="s2-title" data-testid="s2-title">{look.name}.</h1>
  <p className="s2-tag">{look.tag}</p>
  <p className="s2-meta">24 mocks · 75 Qs · 3 hrs each · built for {look.correct} correct</p>
 </div></section>;
}

function Fresh({s,d,onMade}){
 const [mock,setMock]=useState(''),[busy,setBusy]=useState(false),[msg,setMsg]=useState('');
 async function make(){
  setBusy(true);setMsg('');
  try{const r=await post(`/score200/${s}/weightage`,mock?{mock:Number(mock)}:{});onMade(r.paper_id);}
  catch(e){setMsg(e.message);}finally{setBusy(false);}
 }
 return <section className="s2-box" data-testid="s2-fresh">
  <p className="s2-kick">Fresh paper</p><h2>New questions, same recipe.</h2>
  <p>A new 75-question paper made on one of the 24 mocks' recipes: the same chapters and score mix, other questions.</p>
  {d.live_mocks.length>1&&<select className="s2-pick" value={mock} onChange={e=>setMock(e.target.value)} aria-label="Recipe" data-testid="s2-fresh-recipe">
   <option value="">Any open mock's recipe</option>{d.live_mocks.map(n=><option key={n} value={n}>Like Mock {n}</option>)}</select>}
  <button type="button" className="s2-cta" disabled={busy} onClick={make} data-testid="s2-fresh-make">{busy&&<Loader2 size={18} className="spin"/>}Make my paper</button>
  {msg&&<p className="s2-err" role="alert" data-testid="s2-fresh-error">{msg}</p>}
 </section>;
}

const Forge=()=><section className="s2-box s2-note" data-testid="s2-forge"><i/><p>The forge is hot. The mocks are being made on jeelive.ai; each one opens here by itself the day it is published.</p></section>;

function MockList({d,back,now}){
 const rows=d.phases.flatMap(p=>p.mocks);
 const next=(rows.find(m=>m.open&&rowState(m,now)==='resume')||rows.find(m=>m.open&&rowState(m,now)==='start'))?.mock;
 return <section data-testid="s2-mocks"><p className="s2-label">The 24 mocks · in order</p>
  {d.phases.map(p=><div key={p.label}><p className="s2-phase" data-testid={'s2-phase-'+p.label.slice(0,2)}>{p.label}</p>
   {p.mocks.map(m=><MockRow key={m.mock} m={m} label={'Mock '+m.mock} sub="75 Qs · 3 hrs" tile={String(m.mock).padStart(2,'0')} next={m.mock===next}
    offset={d.offset} now={now} back={back} testId={'s2-mock-'+m.mock}/>)}</div>)}
 </section>;
}

const Papers=({d,back,now})=>d.weightage.length>0&&<section data-testid="s2-papers"><p className="s2-label">Your fresh papers</p>
 {d.weightage.map(p=><MockRow key={p.paper_id} m={{...p,open:true}} label={'Paper #'+p.number} sub={`Like Mock ${p.mock} · 75 Qs · 3 hrs`} tile={'P'+p.number}
  offset={d.offset} now={now} back={back} testId={'s2-paper-'+p.number}/>)}</section>;

function Body({s,d,nav}){
 const look=LOOK[s],back='/score-200/'+s,now=Date.now()/1000+d.offset;
 const rows=d.phases.flatMap(p=>p.mocks).filter(m=>m.mine);
 const done=rows.filter(m=>rowState(m,now)==='result').length;
 const bests=rows.map(m=>m.mine.best).filter(x=>x!=null);
 return <div className="s2-wrap">
  <WhyBox look={look} testId="s2-why"/>
  <Stats done={done} best={bests.length?Math.max(...bests):null} look={look}/>
  {d.weightage_on&&<Fresh s={s} d={d} onMade={id=>nav('/sets/'+id,{state:{returnTo:back}})}/>}
  {!d.live_mocks.length&&<Forge/>}
  <Papers d={d} back={back} now={now}/>
  <MockList d={d} back={back} now={now}/>
 </div>;
}

export default function Score200Series(){
 const {series}=useParams();const nav=useNavigate();
 const s=SERIES.includes(series)?series:null;
 usePageTitle(s?LOOK[s].name+' · Score 200':'Score 200');
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api('/score200/'+s).then(x=>{setD({...x,offset:x.server_now-Date.now()/1000});setError('');}).catch(e=>setError(e.message)),[s]);
 useEffect(()=>{if(s)load();},[s,load]);
 if(!s)return <Navigate to="/score-200" replace/>;
 return <div className={'s2-page '+(s==='wingfire'?'s2-wf':'s2-bl')} data-testid={'s2-page-'+s}>
  <Hero s={s} look={LOOK[s]} onBack={()=>nav('/score-200')}/>
  {d?<Body s={s} d={d} nav={nav}/>:<div className="s2-wrap">{error?<ErrorBox error={error} retry={load}/>:<p className="s2-label"><Loader2 size={15} className="spin"/> Loading…</p>}</div>}
 </div>;
}
