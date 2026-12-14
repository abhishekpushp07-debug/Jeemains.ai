// Score 200 series page (Bloodline / WingFire): the 24 original mocks in order and the student's own Weightage Precised Mocks.
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {Navigate,useNavigate,useParams} from 'react-router-dom';
import {ChevronLeft,Loader2} from 'lucide-react';
import {api,post} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import {Art,LOOK,MockRow,Stats,WhyBox,rowState,PAPER_LINE} from './parts';
import '../../score200.css';
import {PROFILE,SCORE_PATH} from '../../lib/examProfile';

const SERIES=['bloodline','wingfire'];
const pad=n=>String(n).padStart(2,'0');
const phaseParts=label=>{const [range,name]=label.split(' · ');return {range,name:name||''};};

function Hero({s,look,onBack}){
 return <section className="s2-hero" data-testid="s2-hero"><Art series={s}/><div className="s2-hero-in">
  <button type="button" className="s2-back" onClick={onBack} aria-label="Back" data-testid="s2-back"><ChevronLeft size={22}/></button>
  <p className="s2-eyebrow">{PROFILE.score_name.toUpperCase()} · {PROFILE.key.toUpperCase()}</p>
  <h1 className="s2-title" data-testid="s2-title">{look.name}.</h1>
  <p className="s2-tag">{look.tag}</p>
  <p className="s2-meta">{PROFILE.paper>100?'Fixed mocks':'24 mocks'} · {PAPER_LINE} each · built for {look.correct} correct</p>
 </div></section>;
}

// Weightage Precised Mocks: the student picks whose recipe (any Live mock); the server builds a new 75-question paper on it.
function Weightage({s,d,look,next,onMade}){
 const first=d.live_mocks.includes(next)?next:d.live_mocks[0];
 const [mock,setMock]=useState(first),[busy,setBusy]=useState(false),[msg,setMsg]=useState('');const row=useRef(null),key=useRef(null);
 const sel=d.live_mocks.includes(mock)?mock:first;
 useEffect(()=>{const box=row.current,on=box?.querySelector('.on');if(on)box.scrollLeft=on.offsetLeft-box.clientWidth/2+on.offsetWidth/2;},[]);
 async function make(){
  setBusy(true);setMsg('');key.current ||= crypto.randomUUID();
  try{const r=await post(`/score200/${s}/weightage`,{mock:sel,request_key:key.current});key.current=null;onMade(r.paper_id);}
  catch(e){setMsg(e.message);}finally{setBusy(false);}
 }
 return <section className="s2-box" data-testid="s2-fresh">
  <p className="s2-kick">Weightage Precised Mocks</p><h2>Create {look.name} mock</h2>
  <p>A new {PROFILE.paper}-question paper on the recipe of the mock you pick: the same chapters, difficulty mix{PROFILE.score_figures?' and figures':''}, with the questions you have not seen first.</p>
  <p className="s2-mini">Recipe of</p>
  <div className="s2-recipes" ref={row} role="radiogroup" aria-label="Recipe of" data-testid="s2-fresh-recipes">{d.live_mocks.map(n=>
   <button key={n} type="button" role="radio" aria-checked={n===sel} className={'s2-rchip'+(n===sel?' on':'')} onClick={()=>setMock(n)} data-testid={'s2-fresh-recipe-'+n}>{pad(n)}</button>)}</div>
  <button type="button" className="s2-cta" disabled={busy} onClick={make} data-testid="s2-fresh-make">{busy&&<Loader2 size={18} className="spin"/>}Create my mock · Mock {pad(sel)} recipe</button>
  {msg&&<p className="s2-err" role="alert" data-testid="s2-fresh-error">{msg}</p>}
 </section>;
}

const Forge=()=><section className="s2-box s2-note" data-testid="s2-forge"><i/><p>The forge is hot. The mocks are being made on neetlive.ai; each one opens here by itself the day it is published.</p></section>;

function MockList({d,back,now,next}){
 return <section data-testid="s2-mocks"><p className="s2-label">{PROFILE.paper>100?'The mocks · in order':'The 24 mocks · in order'}</p>
  {d.phases.map((p,i)=>{const {range,name}=phaseParts(p.label);return <div key={p.label}>
   {i>0&&<p className="s2-phase-head" data-testid={'s2-phase-'+(i+1)}>Phase {i+1} · {name}<span>{range}</span></p>}
   {p.mocks.map(m=><MockRow key={m.mock} m={m} label={'Mock '+m.mock} sub={PAPER_LINE+' · '+name} tile={pad(m.mock)} next={m.mock===next}
    offset={d.offset} now={now} back={back} testId={'s2-mock-'+m.mock}/>)}</div>;})}
 </section>;
}

const Papers=({d,back,now})=>d.weightage.length>0&&<section data-testid="s2-papers"><p className="s2-label">Your Weightage Precised Mocks</p>
 {d.weightage.map(p=><MockRow key={p.paper_id} m={{...p,open:true}} label={'Weightage Precised Mock #'+p.number} sub={`Mock ${pad(p.mock)} recipe · ${PAPER_LINE}`} tile={'W'+p.number}
  offset={d.offset} now={now} back={back} testId={'s2-paper-'+p.number}/>)}</section>;

function Body({s,d,nav}){
 const look=LOOK[s],back=SCORE_PATH+'/'+s,now=Date.now()/1000+d.offset;
 const all=d.phases.flatMap(p=>p.mocks),rows=all.filter(m=>m.mine);
 const next=(all.find(m=>m.open&&rowState(m,now)==='resume')||all.find(m=>m.open&&rowState(m,now)==='start'))?.mock;
 const done=rows.filter(m=>rowState(m,now)==='result').length;
 const bests=rows.map(m=>m.mine.best).filter(x=>x!=null);
 return <div className="s2-wrap">
  <WhyBox look={look} testId="s2-why"/>
  <Stats done={done} best={bests.length?Math.max(...bests):null} look={look} total={all.length}/>
  {d.weightage_on&&d.live_mocks.length>0&&<Weightage s={s} d={d} look={look} next={next} onMade={id=>nav('/sets/'+id,{state:{returnTo:back}})}/>}
  {!d.live_mocks.length&&<Forge/>}
  <Papers d={d} back={back} now={now}/>
  <MockList d={d} back={back} now={now} next={next}/>
 </div>;
}

export default function Score200Series(){
 const {series}=useParams();const nav=useNavigate();
 const s=SERIES.includes(series)?series:null;
 usePageTitle(s?LOOK[s].name+' · '+PROFILE.score_name:PROFILE.score_name);
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api('/score200/'+s).then(x=>{setD({...x,offset:x.server_now-Date.now()/1000});setError('');}).catch(e=>setError(e.message)),[s]);
 useEffect(()=>{if(s)load();},[s,load]);
 if(!s)return <Navigate to={SCORE_PATH} replace/>;
 return <div className={'s2-page '+(s==='wingfire'?'s2-wf':'s2-bl')} data-testid={'s2-page-'+s}>
  <Hero s={s} look={LOOK[s]} onBack={()=>nav(SCORE_PATH)}/>
  {d?<Body s={s} d={d} nav={nav}/>:<div className="s2-wrap">{error?<ErrorBox error={error} retry={load}/>:<p className="s2-label"><Loader2 size={15} className="spin"/> Loading…</p>}</div>}
 </div>;
}
