import React from 'react';
import {Link,useLocation} from 'react-router-dom';
import {House,ChartNoAxesColumn,ClipboardList,Compass} from 'lucide-react';
import {PLAY_STORE,RAPID_ON,rapidLink,rapidTitle} from '../lib/rapidFire';
import {useWitcircle} from '../lib/witcircle';

export {PLAY_STORE};

const TABS=[
 {id:'home',to:'/home',label:'Home',Icon:House,match:p=>p==='/home'||/^\/(exams|series|sets|competitions)/.test(p)},
 {id:'rank',to:'/rank',label:'Rank',Icon:ChartNoAxesColumn,match:p=>p.startsWith('/rank')},
 null,
 {id:'my-tests',to:'/profile',label:'My Tests',Icon:ClipboardList,match:p=>/^\/(profile|results|saved-drafts)/.test(p)},
 {id:'mission',to:'/mission',label:'Mission',Icon:Compass,match:p=>p.startsWith('/mission')},
];

export const RapidFireMark=({className='',testId,label='Rapid Fire',orb=false,orbId='bottom-tab-quiz-orb'})=>!RAPID_ON?null:<a {...rapidLink()} title={rapidTitle()} className={'rapid-fire-mark '+className} data-testid={testId}>{orb?<i className="quiz-orb" aria-hidden="true" data-testid={orbId}><img src="/brand/rapid-fire.webp" alt="" width="177" height="300" decoding="async"/></i>:<img src="/brand/rapid-fire.webp" alt="" width="177" height="300" decoding="async"/>}<span>{label}</span></a>;

export const BottomTabs=({glimpse=false})=>{
 const {pathname}=useLocation();
 const wc=useWitcircle();
 return <nav className="bottom-tabs" aria-label="Main" data-testid="bottom-tabs" style={RAPID_ON&&wc?.rank?undefined:{gridTemplateColumns:`repeat(${(RAPID_ON?5:4)-(wc?.rank?0:1)},minmax(0,1fr))`}}>{TABS.map(t=>{
  if(t&&t.id==='rank'&&!wc?.rank)return null;   // NeetLive: Rank follows the owner's Witcircle switch (Off = hidden)
  if(!t)return <RapidFireMark key="rapid" className="bottom-tab bottom-tab-rapid" testId="bottom-tab-rapid-fire" label="Quiz" orb/>;
  const on=t.match(pathname);
  if(glimpse&&PLAY_STORE&&(t.id==='my-tests'||t.id==='mission'))return <a key={t.id} href={PLAY_STORE} target="_blank" rel="noopener noreferrer" className="bottom-tab" data-testid={'bottom-tab-'+t.id}><t.Icon size={23} strokeWidth={1.7}/><span>{t.label}</span></a>;
  return <Link key={t.id} to={t.to} className={'bottom-tab'+(on?' is-active':'')} aria-current={on?'page':undefined} data-testid={'bottom-tab-'+t.id}><t.Icon size={23} strokeWidth={on?2.3:1.7}/><span>{t.label}</span></Link>;
 })}</nav>;
};
