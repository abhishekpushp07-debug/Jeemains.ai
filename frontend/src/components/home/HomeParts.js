import React,{useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {Atom,CalendarClock,ListChecks,BookMarked,ChevronRight,Clock3,Bookmark,BarChart3,Zap,CalendarDays,ArrowRight,Target} from 'lucide-react';
import {api} from '../../lib/api';
import {useAuth} from '../../lib/auth';
import {useExamList} from '../../lib/catalog';
import {SERIES_PATH} from '../LiveSeriesBanner';
import {RAPID_ON,rapidLink} from '../../lib/rapidFire';
import {useWitcircle} from '../../lib/witcircle';
import {JEE_SERIES_DAYS,JEE_SERIES_DATES_SHORT,JEE_SERIES_START_SHORT} from '../../lib/exams';
import {PROFILE,SCORE_PATH} from '../../lib/examProfile';
import {HOME_EXAM} from '../../lib/exams';

const dayPart=h=>h<5?'good night':h<12?'good morning':h<17?'good afternoon':h<21?'good evening':'good night';

export const Greeting=()=>{
 const {user}=useAuth();const name=((user?.display_name||'').trim().split(' ')[0]||'learner').toLowerCase();
 return <header className="app-greeting"><h1 data-testid="home-greeting">{dayPart(new Date().getHours())}{user?`, ${name}`:''}.</h1><p data-testid="home-greeting-sub">one focused step today.</p></header>;
};

export const SectionLabel=({title,to,testId})=><div className="section-label"><h2>{title}</h2>{to&&<Link to={to} data-testid={testId}>view all<ChevronRight size={17}/></Link>}</div>;

function useSeriesStreak(){
 const {user}=useAuth();const [streak,setStreak]=useState(null);
 useEffect(()=>{if(!user)return;const c=new AbortController();api(SERIES_PATH+'/streak',{signal:c.signal}).then(setStreak).catch(()=>{});return()=>c.abort();},[user]);
 return streak;
}

const R=40,RING=2*Math.PI*R;
const Ring=({done,total})=><div className="sf-ring" data-testid="series-feature-ring"><svg viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r={R} className="track"/><circle cx="48" cy="48" r={R} className="bar" style={{strokeDasharray:RING,strokeDashoffset:RING*(1-Math.min(1,(done||0)/total))}}/></svg><div><strong>{done??0}</strong><small>of {total}</small></div></div>;

// Every action opens the series hub first; a Start there offers today's paper in a pop-up.
function seriesState(data,mine){
 if(data?.coming_soon)return {kicker:'COMING SOON',live:false,to:SERIES_PATH,label:'Series coming soon',Icon:CalendarDays};   // hidden: no unconfirmed dates
 const t=data?.today_slot,ended=!!data&&data.today>data.last_date,ts=mine?.today_state;
 const live=!!t?.ready&&['live','start_closed'].includes(t.state);
 const kicker=ended?'SERIES COMPLETE':live?`LIVE NOW · DAY ${t.day}`:t?`DAY ${t.day} · TODAY`:`STARTS ${JEE_SERIES_START_SHORT.toUpperCase()}${data?.placeholder_dates?' · TBC':''}`;
 if(t&&ts==='in_progress')return {kicker,live,to:SERIES_PATH,label:'Resume today’s mock',Icon:ArrowRight};
 if(t&&(ts==='completed'||ts==='pending'))return {kicker,live,to:SERIES_PATH,label:'See today’s attempt',Icon:ArrowRight};
 if(t?.can_start&&t.set_id&&t.state!=='archive')return {kicker,live,to:SERIES_PATH,start:true,label:'Start today’s mock',Icon:ArrowRight};
 if(!t&&!ended)return {kicker,live,to:SERIES_PATH,label:'Opens '+JEE_SERIES_START_SHORT+(data?.placeholder_dates?' (TBC)':''),Icon:CalendarDays};
 return {kicker,live,to:SERIES_PATH,label:ended?'Open practice archive':'Open series hub',Icon:ArrowRight};
}

export function SeriesFeatureCard({series}){
 const streak=useSeriesStreak(),done=streak?.completed_count??null;const s=seriesState(series.data,streak);
 return <section className="feature-dark series-feature" data-testid="series-feature-card">
  <div className="sf-top"><span className="sf-chip"><i/>ALL INDIA SERIES</span><span className="sf-days">{JEE_SERIES_DAYS} DAYS</span></div>
  <div className="sf-main"><div><span className={'sf-kicker'+(s.live?' is-live':'')} data-testid="series-feature-status">{s.kicker}</span><h2 data-testid="series-feature-title">{JEE_SERIES_DAYS} daily full mocks</h2></div><Ring done={done} total={JEE_SERIES_DAYS}/></div>
  <div className="sf-stats" data-testid="series-feature-stats"><div><strong>{PROFILE.paper}</strong><span>questions</span></div><div><strong>180</strong><span>minutes</span></div><div><strong>+4 / −1</strong><span>marking</span></div></div>
  <div className="sf-foot"><span data-testid="series-feature-dates">{series.data?.coming_soon?'Dates jald':JEE_SERIES_DATES_SHORT+(series.data?.placeholder_dates?' (TBC)':'')} · one mock a day</span><span className="sf-ai">100% Astra</span></div>
  <Link className="sf-cta" to={s.to} state={s.start?{startToday:true}:undefined} data-testid="series-feature-cta">{s.label}<s.Icon size={19}/></Link>
  {series.error&&<small className="sf-error" data-testid="series-feature-error">Live status unavailable. Open the series hub to retry.</small>}
 </section>;
}

const BUILT_JEE=[
 {slug:'jee-main',title:'JEE MAIN',sub:'pyq papers',to:'/exams/jee-main/pyq',Icon:Atom,chip:'PYQ'},
 {slug:'score-200',title:'SCORE 200',sub:'wingfire · bloodline',to:SCORE_PATH,Icon:Target,chip:'NEW'},
 {slug:'jee-main-jan-2027',title:'2027 JEE MAIN',sub:'jan attempt',to:'/exams/jee-main/jan-2027',Icon:CalendarClock,attempt:'jan-2027'},
 {slug:'student-choice',title:'STUDENT CHOICE',sub:'apna paper banao',to:'/choice',Icon:ListChecks},
];
// The 2027 attempt card says COMING SOON until its first paper is Live for students (and again if all go Off).
function useAttemptLive(slug){
 const [live,setLive]=useState(false);
 useEffect(()=>{const c=new AbortController();api('/attempt-papers/'+slug+'/status',{signal:c.signal}).then(d=>setLive(!!d.live)).catch(()=>{});return()=>c.abort();},[slug]);
 return live;
}
const PracticeCard=({c,i})=><Link to={c.to} className="practice-card" style={{animationDelay:i*60+'ms'}} data-testid={'exam-home-exam-card-'+c.slug}><span className="pc-icon"><c.Icon size={26} strokeWidth={1.6}/></span>{c.chip&&<span className="pc-chip">{c.chip}</span>}{c.ribbon&&<span className="pc-ribbon-wrap"><span className="pc-ribbon" data-testid={'exam-home-ribbon-'+c.slug}>COMING SOON</span></span>}<span className="pc-title">{c.title}</span><span className="pc-sub">{c.sub}<ChevronRight size={17}/></span></Link>;

// The home exam's cards (Phase 31): NeetLive shows NEET UG, its Score paper and the year's paper; JeeLive keeps BUILT_JEE.
const BUILT=HOME_EXAM==='jee-main'?BUILT_JEE:[
 {slug:'neet-ug',title:'NEET UG',sub:'pyq papers',to:'/exams/neet-ug',Icon:Atom,chip:'PYQ'},
 {slug:'score-200',title:PROFILE.score_name.toUpperCase(),sub:'wingfire · bloodline',to:SCORE_PATH,Icon:Target,chip:'NEW'},
 {slug:'neet-ug-2027',title:'NEET UG 2027',sub:'is saal ka paper',to:'/exams/neet-ug/neet-2027',Icon:CalendarClock,attempt:'neet-2027'},
 {...BUILT_JEE[3],choice:true},
];
// NeetLive: the Student Choice tile is ALWAYS shown (owner 12 Dec, "icon to dikhna hi chahiye"; supersedes Phase 75c's hide-when-closed).
// While every way is closed its line reads "jaldi khulega" and /choice shows the closed card. /choice/status answers 200 (no 404 on Home).
function useChoiceOpen(on){
 const [open,setOpen]=useState(null);
 useEffect(()=>{if(!on)return undefined;const c=new AbortController();api('/choice/status?'+new URLSearchParams({exam:HOME_EXAM}),{signal:c.signal}).then(d=>setOpen(!!(d&&d.open))).catch(()=>{if(!c.signal.aborted)setOpen(false);});return()=>c.abort();},[on]);
 return open;
}
export function PracticeGrid(){
 const attemptLive=useAttemptLive(HOME_EXAM==='jee-main'?'jan-2027':'neet-2027');
 const {user}=useAuth();
 const choiceOpen=useChoiceOpen(!!user&&BUILT.some(c=>c.choice));
 const built=BUILT.filter(c=>!c.choice||user).map(c=>c.attempt?{...c,ribbon:!attemptLive}:c.choice&&choiceOpen===false?{...c,sub:'jaldi khulega'}:c);   // signed-out: as before (never shown)
 const custom=(useExamList()||[]).filter(e=>!e.builtin).map(e=>({slug:e.slug,title:e.name.toUpperCase(),sub:e.shown===false?'hidden · owner view':'tests',to:'/exams/'+e.slug,Icon:BookMarked}));
 return <div className="practice-grid" data-testid="exam-home-exam-card-grid">{[...built,...custom].map((c,i)=><PracticeCard key={c.slug} c={c} i={i}/>)}</div>;
}

export function ForYou(){
 const wc=useWitcircle();
 const {user}=useAuth();const [counts,setCounts]=useState(null);
 useEffect(()=>{if(!user)return;const c=new AbortController();api('/my/tests?'+new URLSearchParams({tab:'progress',page:'1'}),{signal:c.signal}).then(d=>setCounts(d.counts)).catch(()=>{});return()=>c.abort();},[user]);
 const items=[['progress','in progress',Clock3,counts?.progress?counts.progress+' OPEN':null],['saved','saved papers',Bookmark,counts?.saved?counts.saved+' SAVED':null],['completed','my results',BarChart3,counts?.completed?counts.completed+' DONE':null]];
 return <div className="for-you" data-testid="home-for-you">
  {items.map(([tab,label,Icon,badge])=><Link key={tab} to={'/profile?tab='+tab} className="fy-item" data-testid={'home-for-you-'+tab}><span className="fy-icon"><Icon size={26} strokeWidth={1.6}/>{badge&&<b data-testid={'home-for-you-badge-'+tab}>{badge}</b>}</span><span>{label}</span></Link>)}
  {RAPID_ON&&<a {...rapidLink()} className="fy-item" data-testid="home-for-you-rapid-fire"><span className="fy-icon"><Zap size={26} strokeWidth={1.6}/><b>DUEL</b></span><span>rapid fire</span></a>}
  {!RAPID_ON&&wc?.rapid_fire&&<Link to="/rapid-fire" className="fy-item" data-testid="home-for-you-rapid-fire"><span className="fy-icon"><Zap size={26} strokeWidth={1.6}/><b>DUEL</b></span><span>rapid fire</span></Link>}
 </div>;
}
