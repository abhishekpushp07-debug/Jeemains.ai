// Matched › January din (plan 2D): the owner's day-of-exam checklist. Reads only the Yaad door already there; no AI, no switch.
import {nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Check,Circle,Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

const STEPS=[['papers','Real paper aate hi "Real papers" mein upload kariye (memory-based pehle, NTA baad mein).'],
 ['bank','Matching apne-aap chalti hai: "Poora database" mein har sawaal ke 4 tak sabse paas wale sawaal.'],
 ['review','"Jaanch" mein paanch checks dekhiye; laal check par Publish nahi hota jab tak aap khud na maanein.'],
 ['students','"Students tak" mein Publish kariye. Tabhi students ko Matched dikhta hai.']];

function Row({ok,title,detail,testId}){
 return <li className="ch-card mt-row jan-row" data-testid={testId}>{ok?<Check size={18} className="jan-ok"/>:<Circle size={18} className="jan-wait"/>}
  <b>{title}</b><span className={'mt-badge '+(ok?'s-ready':'s-stored')} data-testid={testId+'-state'}>{ok?'Ho gaya':'Abhi baaki'}</span>
  {detail&&<span className="ch-muted" data-testid={testId+'-detail'}>{detail}</span>}</li>;
}

export default function MatchedJanuary({go}){
 const [y,setY]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let live=true;api('/admin/matched/yaad').then(a=>{if(live)setY(a);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[]);
 if(error)return <ErrorBox error={error}/>;
 if(!y)return <p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>;
 const full=y.cards>0&&y.read>=y.cards,pyq=((y.sections||[]).find(s=>s.section==='PYQ')||{}).cards||0;
 const reals=y.reals||{},inLine=Object.entries(reals).filter(([k])=>!['done','failed'].includes(k)).reduce((a,[,n])=>a+n,0);
 return <section className="jan-check" data-testid="matched-january">
  <p className="ch-muted">{nl("Session se pehle teen cheezein, phir har shift ke din chaar kadam. Yeh sirf padhta hai; koi AI ya switch yahan se nahi chalta.")}</p>
  <ul className="ch-list">
   <Row ok={full} testId="jan-yaad-read" title="Yaad poora padha gaya" detail={`${y.read} / ${y.cards} cards`+(full?'':y.cost?.finish?` · is raftaar se ${y.cost.finish} tak`:'')}/>
   <Row ok={y.on} testId="jan-yaad-on" title='Yaad chalu hai ("Padhai chalao")' detail={y.on?'':'Yaad tab mein "Padhai chalao" dabaiye (AI kharch hota hai).'}/>
   <Row ok={pyq>0} testId="jan-pyq" title="2025 aur 2026 ke PYQ database mein hain" detail={pyq?`${pyq} PYQ cards: 2027 ke papers inse bhi milaaye jaate hain`:'Yaad raat 2:30 baje (bina AI) naye sawaal leti hai; Yaad tab mein "Taaza karo" se abhi bhi.'}/>
  </ul>
  <h3 className="jan-head">{nl("Har shift ke din")}</h3>
  <ol className="jan-steps" data-testid="jan-steps">{STEPS.map(([tab,text],i)=><li key={tab}><span>{text}</span>
   <button type="button" className="ch-btn ghost" onClick={()=>go(tab)} data-testid={'jan-go-'+tab}>Kholo</button></li>)}</ol>
  <p className="ch-muted" data-testid="jan-reals">Real paper ke sawaal abhi: {reals.done||0} ho gaye · {inLine} line mein · {reals.failed||0} ruke.</p>
 </section>;
}
