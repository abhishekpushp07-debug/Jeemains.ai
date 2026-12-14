// High chance questions (the home exam): the big button (all the home exam's subjects) and one page per subject (?subject=physics) with
// "Random" and "Sawaal khud chuno". A box opens when the owner opens its subject; until then "Jald aa raha hai".
import React,{useState} from 'react';
import {Link,useNavigate,useSearchParams} from 'react-router-dom';
import {ArrowLeft,Flame,Loader2} from 'lucide-react';
import {usePageTitle} from '../lib/pageMeta';
import {SHORT,SUBJECTS} from '../lib/choice';
import {BOX,SLUG,isOpen,useHcBank} from '../lib/highChance';
import {CountCard} from '../components/highchance/HcParts';
import {PickList} from '../components/highchance/PickList';
import {CwDoors} from '../components/highchance/cw/CwDoors';
import {CwPage} from '../components/highchance/cw/CwPage';
import {WAYS,useCwOpen,useHcCoverage} from '../lib/hcChapterwise';
import {ErrorBox} from '../components/Shared';
import {HcMine} from '../components/highchance/HcMine';
import '../choice.css';
import '../highchance.css';

import {PROFILE} from '../lib/examProfile';
import {HOME_EXAM} from '../lib/exams';
function Covered({c,subject}){
 return <span className="hc-cov" data-testid={'hc-cov-'+subject.toLowerCase()}><i role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={c.percent} aria-label={`${c.seen} / ${c.total} sawaal mil chuke`}><b style={{width:c.percent+'%'}}/></i>
  <small data-testid={'hc-cov-'+subject.toLowerCase()+'-text'}>{c.percent}% list dekh li</small></span>;
}

function Boxes({bank,cw}){
 const cov=useHcCoverage(cw===true);
 return <div className="hc-boxes" data-testid="hc-boxes">{SUBJECTS.map(s=>{const open=isOpen(bank,s);
  return open?<Link key={s} to={'/high-chance?subject='+s.toLowerCase()} className={'hc-box is-'+s.toLowerCase()} data-testid={'hc-box-'+s.toLowerCase()}><b>{BOX[s]}</b><small>{bank.subjects[s].count} sawaal</small>{cov?.[s]&&<Covered c={cov[s]} subject={s}/>}</Link>
   :<span key={s} className="hc-box is-soon" data-testid={'hc-box-'+s.toLowerCase()}><b>{BOX[s]}</b><small>Jald aa raha hai</small></span>;})}</div>;
}

function UnitCoverage({subject}){
 const units=useHcCoverage(true)?.[subject]?.units||[];
 if(!units.length)return null;
 return <ul className="hc-cov-units" data-testid="hc-cov-units">{units.map(u=><li key={u.number} data-testid={'hc-cov-unit-'+u.number}><span>{u.name}</span><small>{u.percent}% list dekh li</small></li>)}</ul>;
}

function Subject({bank,subject,onMade}){
 const [tab,setTab]=useState('random'),count=bank.subjects[subject].count;
 return <>
  <div className="ch-subjects" role="tablist" aria-label="Tareeka">{[['random','Random'],['pick','Sawaal khud chuno']].map(([k,l])=>
   <button type="button" role="tab" key={k} aria-selected={tab===k} className={'ch-subject is-'+subject.toLowerCase()+(tab===k?' is-on':'')} onClick={()=>setTab(k)} data-testid={'hc-tab-'+k}>{l}</button>)}</div>
  <UnitCoverage subject={subject}/>
  {tab==='random'?<CountCard key={subject} bank={bank} subject={subject} least={1} most={Math.min(PROFILE.paper,bank.max_questions||PROFILE.paper,count)} onMade={onMade} testId="hc-random"/>
   :<PickList bank={bank} subject={subject} onMade={onMade}/>}
 </>;
}

export default function HighChance(){
 const nav=useNavigate();const [params]=useSearchParams();const cw=WAYS.includes(params.get('cw'))?params.get('cw'):null;
 usePageTitle(cw?'High chance chapter-wise':'High chance questions');
 const {data:bank,error,reload}=useHcBank(!cw);
 const subject=SLUG[params.get('subject')]||null;
 const cwOpen=useCwOpen(!cw&&!subject);
 if(cw)return <CwPage way={cw}/>;
 const onMade=id=>nav('/sets/'+id,{state:{returnTo:'/high-chance'+(subject?'?subject='+subject.toLowerCase():'')}});
 const all=bank&&SUBJECTS.every(s=>isOpen(bank,s));
 const most=bank&&Math.min(PROFILE.paper,bank.max_questions||PROFILE.paper,SUBJECTS.reduce((n,s)=>n+(bank.subjects?.[s]?.count||0),0));
 return <div className="container page ch-page hc-page" data-testid="hc-page">
  <Link className="breadcrumb" to={subject?'/high-chance':'/exams/'+HOME_EXAM} data-testid="hc-back"><ArrowLeft size={15}/>{subject?'High chance':PROFILE.key}</Link>
  <header className="ch-hero hc-hero" data-testid="hc-hero"><span className="ch-kicker">{PROFILE.key.toUpperCase()} · HIGH CHANCE</span>
   <h1>{subject?(BOX[subject].startsWith(SHORT[subject])?BOX[subject]:`${BOX[subject]} · ${SHORT[subject]}`):'High chance questions'}</h1><p>Questions based on highly repetitive concepts. Mock {PROFILE.paper} sawaal aur 3 ghante tak; naye sawaal pehle. Is mock par Rank nahi banta.</p></header>
  <ErrorBox error={error} retry={reload}/>
  {!bank&&!error&&<p className="ch-muted" data-testid="hc-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
  {bank&&subject&&(isOpen(bank,subject)?<Subject bank={bank} subject={subject} onMade={onMade}/>
   :<section className="ch-card" data-testid="hc-subject-closed"><h2 className="ch-h2"><Flame size={16}/>Jald aa raha hai</h2><p className="ch-muted">{SHORT[subject]} ke high chance sawaal abhi nahi khule hain.</p></section>)}
  {bank&&!subject&&<>
   <CwDoors enabled={cwOpen}/>
   {all?<CountCard bank={bank} least={3} most={Math.max(3,most)} onMade={onMade} testId="hc-all"/>
    :<section className="ch-card hc-soon" data-testid="hc-all-closed"><h2 className="ch-h2"><Flame size={16}/>Saare subjects ka mock: jald aa raha hai</h2><p className="ch-muted">Jab saare subject khul jayenge, yahan ek ginti se poora mock banega. Tab tak jo subject khula hai, uske box se mock banao.</p></section>}
   <Boxes bank={bank} cw={cwOpen}/>
   {cwOpen===true&&<HcMine/>}
  </>}
 </div>;
}
