import React,{useEffect,useRef,useState} from 'react';
import {Link,useLocation,useNavigate,useSearchParams} from 'react-router-dom';
import {ArrowUpRight,CalendarDays,Radio,Archive,BarChart3,BookOpen,Info} from 'lucide-react';
import {useAuth} from '../lib/auth';
import {api} from '../lib/api';
import {Button} from '../components/ui/button';
import {Tabs,TabsList,TabsTrigger} from '../components/ui/tabs';
import {Loading,ErrorBox} from '../components/Shared';
import {SERIES_PATH} from '../components/LiveSeriesBanner';
import {SeriesExplainer} from '../components/SeriesExplainer';
import {useSeriesHub} from '../components/series/seriesData';
import {SeriesHeader} from '../components/series/SeriesHeader';
import {JourneyCard,GuestJourney} from '../components/series/JourneyCard';
import {HubToday} from '../components/series/HubToday';
import {StartSheetProvider,useStartSheet} from '../components/series/StartSheet';
import {JourneyView,ConfidenceView,useLearningMeters} from '../components/results/LearningMeters';
import {JEE_SERIES_DAYS,JEE_SERIES_DATES,JEE_SERIES_START,SERIES} from '../lib/exams';
import {PROFILE} from '../lib/examProfile';
const dayLabel=day=>new Date(day+'T12:00:00+05:30').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Kolkata'});

const SlotCard=({slot,attempt})=><article className={'series-slot state-'+slot.state} data-testid={'series-day-'+slot.day}><div className="series-slot-top"><span>TEST {String(slot.day).padStart(2,'0')}</span><span>{slot.early?'EARLY · ONLY YOU':slot.state==='live'?(slot.ready?'LIVE TODAY':'AWAITING PAPER'):slot.state==='archive'?'PRACTICE ARCHIVE':slot.state==='start_closed'?'STARTS CLOSED':slot.state==='ended'?'DAY ENDED':'UPCOMING'}</span></div><h3 data-testid={'series-day-title-'+slot.day}>{slot.title}</h3><p data-testid={'series-day-date-'+slot.day}><CalendarDays size={15}/>{dayLabel(slot.date)} · IST</p><small data-testid={'series-day-status-'+slot.day}>{slot.early?'Open early for your owner account only. Students see it on its day. It counts as your live attempt: score and solutions right after you submit, rank at 11:59 PM on its day.':!slot.ready?'Paper not available yet. Only owner-published papers can be started.':slot.state==='upcoming'?'Opens at 12:01 AM on its scheduled day.':slot.state==='start_closed'?'New starts closed at 8:59 PM. Existing attempts keep their original timer.':slot.state==='ended'?'Results are released. Archive practice opens at midnight.':`${PROFILE.paper} questions · 180 minutes · +4 / −1`}</small><div className="series-actions">{attempt&&<Button asChild variant="outline"><Link data-testid={'series-resume-'+slot.day} to={(attempt.resumable?'/attempts/':'/results/')+attempt.id} state={{returnTo:SERIES_PATH}}>{attempt.resumable?'Resume live attempt':'Open live result'}</Link></Button>}{slot.can_start&&(!attempt||slot.state==='archive')&&<Button asChild><Link data-testid={'series-start-'+slot.day} to={'/sets/'+slot.set_id} state={{returnTo:SERIES_PATH+(slot.state==='archive'?'?tab=archive':'')}}>{slot.state==='archive'?'Practise this paper':slot.early?'Start now · only you':'Start test'}<ArrowUpRight size={16}/></Link></Button>}</div></article>;

const SeriesResultList=({history,solutions})=><div className="series-result-list">{history?.items.map(a=><article key={a.id} className="series-result-row" data-testid={'series-result-'+a.id}><div><small>{a.mode==='series_live'?'LIVE ATTEMPT':'ARCHIVE PRACTICE'} · {dayLabel(a.series_date)}</small><h3>{a.title}</h3><p data-testid={'series-score-'+a.id}>{a.summary?`${a.summary.score} / ${a.summary.maximum} marks`:a.resumable?'Attempt in progress':a.status==='expired'?'Time ended · open result to finish grading':'Preparing result'}</p></div><Button asChild variant="outline"><Link data-testid={'series-result-open-'+a.id} to={(a.resumable?'/attempts/':'/results/')+a.id+(!a.resumable&&solutions?'?view=solutions':'')} state={{returnTo:SERIES_PATH+'?tab='+(solutions?'solutions':'results')}}>{a.resumable?'Resume':solutions?'Solutions':'Result & analysis'}<ArrowUpRight size={16}/></Link></Button></article>)}</div>;

export default function LiveSeries(){
  return <StartSheetProvider><Hub/></StartSheetProvider>;
}

// From the home card's Start: once the hub knows today's state, offer today's paper in the pop-up (never over an attempt).
function OfferToday({days,ready}){
  const loc=useLocation(),nav=useNavigate(),ask=useStartSheet(),done=useRef(false),today=days.find(d=>d.isToday);
  useEffect(()=>{
    if(done.current||!loc.state?.startToday||!ready||!days.length)return;
    done.current=true;
    nav(loc.pathname+loc.search,{replace:true,state:{...loc.state,startToday:false}});
    if(today&&!today.live&&!today.openPractice&&today.slot.state!=='archive'&&today.slot.can_start&&today.slot.set_id)ask(today);
  },[ready,days.length,today,loc,nav,ask]);
  return null;
}

// The series is hidden (NeetLive until the owner sets it Live): a calm page with a way back, never a dead end and no unconfirmed dates.
const ComingSoon=()=><div className="series-empty series-coming-soon" data-testid="series-coming-soon"><CalendarDays aria-hidden="true"/><h2>Series coming soon</h2>
 <p>{SERIES.title} ke papers jald aa rahe hain. Dates confirm hote hi yahan dikhengi; tab tak mocks aur chapter tests se practice jaari rakhiye.</p>
 <Button asChild variant="outline"><Link to="/home" data-testid="series-coming-soon-home">Home par jaao</Link></Button></div>;

function Hub(){
  const {user}=useAuth(),hub=useSeriesHub(),{data,error,reload}=hub.schedule;const [params,setParams]=useSearchParams();const nav=useNavigate();
  const tab=['today','archive','results','analytics','solutions'].includes(params.get('tab'))?params.get('tab'):'today';
  const [open,setOpen]=useState(false),[history,setHistory]=useState(null),[historyError,setHistoryError]=useState(''),[page,setPage]=useState(1),[refresh,setRefresh]=useState(0);
  useEffect(()=>{
    setHistory(null);setHistoryError('');if(!user?.id)return;
    const c=new AbortController();api(SERIES_PATH+'/history?page='+page,{signal:c.signal}).then(setHistory).catch(e=>{if(!c.signal.aborted)setHistoryError(e.message);});return()=>c.abort();
  },[user?.id,page,refresh,data?.server_now]);
  const meters=useLearningMeters(history?.latest_result_id,'original',!!history?.latest_result_id&&tab==='analytics');
  const personal=['results','analytics','solutions'].includes(tab),today=data?.today_slot;
  return <div className="container page series-hub sh-hub" data-testid="series-hub"><OfferToday days={hub.days} ready={!user||!!hub.history||!!hub.error}/><SeriesHeader eyebrow={`${JEE_SERIES_DAYS} DAYS · FULL SYLLABUS`} title={SERIES.title} titleTestId="series-hub-title" onBack={()=>nav(user?'/home':'/')} backTestId="series-back-home" right={<button type="button" className="sh-round" data-testid="series-about" aria-label="How the series works" onClick={()=>setOpen(true)}><Info size={21}/></button>}/><div className="sh-brand"><span className="sh-ai" data-testid="series-100ai-ribbon">100% Astra</span><span className="sh-brand-line"><strong data-testid="series-hub-score-tagline">{PROFILE.score_name}+</strong> · Created by <b data-testid="series-astra-identity-hub">Astra</b></span></div>{data?.coming_soon&&user?.role!=='owner'?null:user?<JourneyCard streak={hub.streak} today={hub.days.find(d=>d.isToday)} error={hub.error} retry={hub.retry}/>:<GuestJourney today={hub.days.find(d=>d.isToday)}/>}{tab!=='today'&&<Tabs value={tab} onValueChange={v=>{setParams(v==='today'?{}:{tab:v});setPage(1);}} className="series-tabs"><TabsList aria-label="All India series sections">{[['today','Live & schedule',Radio],['archive','Practice archive',Archive],['results','My results',BarChart3],['analytics','My analytics',BarChart3],['solutions','Solutions',BookOpen]].map(([v,label,Icon])=><TabsTrigger value={v} key={v} data-testid={'series-tab-'+v}><Icon size={16}/>{label}</TabsTrigger>)}</TabsList></Tabs>}<ErrorBox error={error} retry={reload}/>{!data&&!error&&<Loading/>}
    {data?.coming_soon&&user?.role!=='owner'&&<ComingSoon/>}
    {data?.placeholder_dates&&!data.coming_soon&&<p className="series-timing-note series-tbc" data-testid="series-placeholder-dates">Dates abhi pakki nahi hain (to be confirmed). Badlein to yahin dikhengi.</p>}
    {data&&!(data.coming_soon&&user?.role!=='owner')&&tab==='today'&&<><HubToday data={data} days={hub.days} user={user} history={hub.history} early={<EarlyPapers slots={data.slots} history={history}/>}/><nav className="sh-more" aria-label="More from the series" data-testid="series-more-links">{[['archive','Practice archive',Archive],['analytics','My analytics',BarChart3],['solutions','Solutions',BookOpen]].map(([v,label,Icon])=><Link key={v} to={'?tab='+v} data-testid={'series-tab-'+v}><Icon size={16}/>{label}</Link>)}</nav></>}
    {data&&tab==='archive'&&<><p className="series-timing-note" data-testid="series-archive-note">Previous days appear here from midnight IST. Practice retakes do not change your live attempt or live-series analytics.</p>{data.slots.some(s=>s.state==='archive')?<div className="series-slot-grid">{data.slots.filter(s=>s.state==='archive').reverse().map(s=><SlotCard slot={s} key={s.day}/>)}</div>:<div className="series-empty" data-testid="series-archive-empty"><Archive/><h2>Your archive begins after day one.</h2><p>No past series days yet. The first paper enters the archive the day after {JEE_SERIES_START}.</p></div>}</>}
    {personal&&!user&&<div className="series-empty" data-testid="series-signin-prompt"><h2>Your results belong to your profile.</h2><Button asChild><Link data-testid="series-signin" to={'/login?next='+encodeURIComponent(SERIES_PATH+'?tab='+tab)}>Sign in to continue</Link></Button></div>}
    {personal&&user&&<><ErrorBox error={historyError} retry={()=>setRefresh(v=>v+1)}/>{!history&&!historyError&&<Loading/>}{history&&!history.total&&<div className="series-empty" data-testid="series-history-empty"><BookOpen/><h2>Your first attempt starts your story.</h2><p>Completed series attempts, results and saved solutions will appear here. No sample scores are included.</p></div>}{history?.total>0&&(tab==='analytics'?(history.latest_result_id?<><p className="series-timing-note" data-testid="series-analytics-basis">Latest released result. Live and archive attempts have separate progress histories.</p><JourneyView data={meters.journey} retry={meters.retry}/><ConfidenceView data={meters.journey} retry={meters.retry} latestAccuracy={meters.journey?.latest?.accuracy}/><Button asChild><Link data-testid="series-detailed-analysis" to={'/results/'+history.latest_result_id} state={{returnTo:SERIES_PATH+'?tab=analytics'}}>Open detailed result analysis<ArrowUpRight size={16}/></Link></Button></>:<p className="series-empty" data-testid="series-analytics-pending">Analytics appear after your first scored result is released.</p>):<><SeriesResultList history={history} solutions={tab==='solutions'}/><div className="library-pagination"><Button variant="outline" data-testid="series-history-previous" disabled={page===1} onClick={()=>setPage(p=>p-1)}>Previous</Button><span data-testid="series-history-page">{page} / {Math.ceil(history.total/20)}</span><Button variant="outline" data-testid="series-history-next" disabled={page*20>=history.total} onClick={()=>setPage(p=>p+1)}>Next</Button></div></>)}</>}
    <SeriesExplainer open={open} onOpenChange={setOpen} today={today} soon={!!data?.coming_soon} tbc={!!data?.placeholder_dates}/>
  </div>;
}

// Owner only: papers that already have a day, open now before students see them.
function EarlyPapers({slots,history}){
  const early=slots.filter(s=>s.early);
  if(!early.length)return null;
  return <section className="series-early" data-testid="series-owner-early"><div className="series-early-head"><span className="series-kicker">ONLY FOR YOU · OWNER ACCOUNT</span><h2>{early.length} paper{early.length===1?'':'s'} open early</h2><p>Students see each paper only on its own day. You can take them now; each counts as your real live attempt. Score and solutions open on submit; the rank joins at 11:59 PM on its day.</p></div>
    <div className="series-slot-grid">{early.map(s=><SlotCard key={s.day} slot={s} attempt={history?.items.find(a=>a.mode==='series_live'&&a.series_date===s.date)}/>)}</div></section>;
}
