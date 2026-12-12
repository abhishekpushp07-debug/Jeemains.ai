import React,{useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import {ArrowUpRight,Trophy} from 'lucide-react';
import {SectionLabel} from './SeriesHeader';
import {TodayCard,DayCard} from './DayCards';
import {DayStrip,DayMap} from './DayStrip';
import {ScoreTrend,trendSummary} from './ScoreTrend';
import {RankTrend} from './RankTrend';
import {ResultsList} from './ResultsList';
import {LIST_PATH,istTime} from './seriesData';
import {SERIES,OLD_SERIES_SLUG} from '../../lib/exams';

const ready=d=>!!d&&!d.live&&d.slot.ready&&d.slot.can_start&&d.slot.state==='live';

function TrendSwitch({mode,set}){
  return <span className="sh-switch" role="tablist" aria-label="Score ya Rank">{[['score','Score'],['rank','Rank']].map(([k,l])=><button type="button" role="tab" key={k} aria-selected={mode===k} className={mode===k?'on':''} onClick={()=>set(k)} data-testid={'series-trend-mode-'+k}>{l}</button>)}</span>;
}

const BoardLink=()=><Link className="sh-card sh-boardlink" to={LIST_PATH+'?tab=series'} state={{fromHub:true}} data-testid="series-open-leaderboard"><span className="sh-boardlink-icon"><Trophy size={20}/></span><span><strong>{SERIES.slug===OLD_SERIES_SLUG?'AITS Leaderboard':'Series Leaderboard'}</strong><small>Poori series ka All India Rank, naam se dhoondo, dost se compare</small></span><ArrowUpRight size={18}/></Link>;

export function HubToday({data,days,user,history,early}){
  const [picked,setPicked]=useState(null),[all,setAll]=useState(false),[mode,setMode]=useState('score'),strip=useRef(null);
  const today=days.find(d=>d.isToday);
  const selected=picked??today?.day??(data.today>data.last_date?days.length:1);
  const sel=days.find(d=>d.day===selected),trend=trendSummary(days),items=history?.items||[];
  const dayOf=date=>days.find(d=>d.date===date)?.day;
  return <div className="sh-sections">
    <section><SectionLabel title="Today" right={<span data-testid="series-timing-note">{today?`Live ${istTime(today.slot.opens_at)} – ${istTime(today.slot.closes_at)} IST`:'Live 12:01 AM – 11:59 PM IST'}</span>}/>{ready(today)&&<p className="sh-ready" data-testid="series-paper-ready"><i/>Aaj ka paper ready hai — abhi shuru kar sakte ho</p>}<TodayCard series={data} day={today}/></section>
    {user&&<BoardLink/>}
    {early}
    <section ref={strip} className="sh-scroll-target"><SectionLabel title="All days" right={<span>swipe ›</span>}/><DayStrip days={days} selected={selected} onSelect={setPicked}/>{sel&&!sel.isToday&&<DayCard d={sel}/>}</section>
    <section><SectionLabel title="Score trend" right={<span className="sh-label-actions">{mode==='score'&&trend&&<span data-testid="series-trend-summary">Best {trend.best} · Avg {trend.avg}</span>}{user&&<TrendSwitch mode={mode} set={setMode}/>}</span>}/>{user&&mode==='rank'?<RankTrend days={days} stamp={data.server_now}/>:<ScoreTrend days={days}/>}</section>
    {user&&<section><SectionLabel title="My results" right={<span className="sh-label-actions">{items.length>3&&<button type="button" data-testid="series-results-toggle" onClick={()=>setAll(v=>!v)}>{all?'show less':'view all'}</button>}<Link to={LIST_PATH} state={{fromHub:true}} data-testid="series-all-analysis-link">Analysis<ArrowUpRight size={14}/></Link></span>}/>{history?<ResultsList items={items} dayOf={dayOf} limit={all?items.length:3}/>:<div className="sh-load sh-skeleton">Loading your results…</div>}</section>}
    <section><SectionLabel title={`${data.total}-day map`}/><DayMap days={days} selected={selected} onSelect={d=>{setPicked(d);strip.current?.scrollIntoView({behavior:'smooth',block:'start'});}}/></section>
  </div>;
}
