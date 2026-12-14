import React,{useEffect,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {Trophy,RotateCw} from 'lucide-react';
import {api} from '../../lib/api';
import {SERIES_PATH} from '../LiveSeriesBanner';
import {openAnalysis} from './seriesData';
import {useWidth} from './ScoreTrend';

// Rank journey: your All India Rank on every released live day, straight from the website's own leaderboards (/my-days).
const h=React.createElement,H=180,TOP=28,BOTTOM=28,LEFT=44,RIGHT=18;
const short=n=>n<1000?String(n):n<10000?(n/1000).toFixed(1).replace(/\.0$/,'')+'k':Math.round(n/1000)+'k';
const grouped=n=>Number(n).toLocaleString('en-IN');

export function useMyDays(on,stamp){
  const [d,setD]=useState(null),[tick,setTick]=useState(0);
  useEffect(()=>{
    if(!on)return undefined;
    const c=new AbortController();setD(null);
    api(SERIES_PATH+'/my-days',{signal:c.signal}).then(setD).catch(e=>{if(!c.signal.aborted)setD({error:e.message});});
    return()=>c.abort();
  },[on,stamp,tick]);
  return [d,()=>setTick(v=>v+1)];
}

function Chart({pts,w,maxDay,nav}){
  const best=pts.reduce((a,p)=>p.rank<a.rank?p:a,pts[0]),ranks=pts.map(p=>p.rank);
  const lo=Math.min(...ranks),hi=Math.max(...ranks),pad=Math.max(2,Math.round((hi-lo)*.15)),top=Math.max(1,lo-pad),bottom=Math.max(top+4,hi+pad);
  const x=d=>LEFT+(d-1)/Math.max(1,maxDay-1)*Math.max(1,w-LEFT-RIGHT),y=r=>TOP+(r-top)/(bottom-top)*(H-TOP-BOTTOM);
  const ticks=[...new Set([top,Math.round((top+bottom)/2),bottom])];
  const grid=ticks.map(t=>h('g',{key:'t'+t},h('line',{x1:LEFT,x2:w-RIGHT,y1:y(t),y2:y(t),className:'sh-trend-grid'}),h('text',{x:LEFT-8,y:y(t)+4,textAnchor:'end',className:'sh-trend-tick'},'#'+short(t))));
  const labels=[...new Set([1,Math.round((1+maxDay)/2),maxDay])].map(d=>h('text',{key:'d'+d,x:x(d),y:H-8,textAnchor:'middle',className:'sh-trend-tick'},'D'+d));
  const runs=[];pts.forEach((p,i)=>{if(i&&p.day-pts[i-1].day===1)runs[runs.length-1].push(p);else runs.push([p]);});
  const lines=runs.filter(r=>r.length>1).map((r,i)=>h('polyline',{key:'l'+i,points:r.map(p=>`${x(p.day)},${y(p.rank)}`).join(' '),className:'sh-trend-line is-rank'}));
  const gaps=pts.slice(1).map((p,i)=>[pts[i],p]).filter(([a,b])=>b.day-a.day>1).map(([a,b])=>h('line',{key:'g'+a.day,x1:x(a.day),y1:y(a.rank),x2:x(b.day),y2:y(b.rank),className:'sh-rank-gap'}));
  const go=p=>openAnalysis(nav,p.attempt_id);
  const dots=pts.map(p=>h('g',{key:'p'+p.day,className:'sh-trend-point is-rank',role:'button',tabIndex:0,'data-testid':'series-rank-point-'+p.day,'aria-label':`Day ${p.day}: Rank ${grouped(p.rank)} of ${grouped(p.n)}. Open analysis`,onClick:()=>go(p),onKeyDown:e=>{if(e.key==='Enter')go(p);}},
    h('circle',{cx:x(p.day),cy:y(p.rank),r:18,fill:'transparent'}),h('circle',{cx:x(p.day),cy:y(p.rank),r:p===best?6:4,className:p===best?'is-best':''}),
    p===best&&h('text',{x:x(p.day),y:y(p.rank)-12,textAnchor:'middle',className:'sh-trend-best'},'BEST #'+short(p.rank))));
  return h('svg',{width:w,height:H,role:'img','aria-label':`All India Rank for ${pts.length} days`},grid,labels,gaps,lines,dots);
}

export function RankTrend({days,stamp}){
  const nav=useNavigate(),[d,retry]=useMyDays(true,stamp),pts=(d?.days||[]).filter(p=>p.rank&&p.attempt_id),[ref,w]=useWidth(pts.length>0);
  if(!d)return <div className="sh-load sh-skeleton" role="status" data-testid="series-rank-loading">Har din ka Rank aa raha hai…</div>;
  if(d.error)return <div className="sh-load" role="status" data-testid="series-rank-error">Rank abhi nahi aa paaya.<button type="button" data-testid="series-rank-retry" onClick={retry}><RotateCw size={15}/>Dobara</button></div>;
  if(!pts.length)return <div className="sh-card sh-empty" data-testid="series-rank-empty"><span><Trophy size={26}/></span><h3>Aapka Rank journey yahin banega.</h3><p>Live din ka result 11:59 PM par khulta hai; uska Rank leaderboard ready hote hi yahan judta hai.</p></div>;
  const today=days.find(x=>x.isToday)?.day||0,maxDay=Math.max(pts[pts.length-1].day,today,pts[0].day+1);
  const best=pts.reduce((a,p)=>p.rank<a.rank?p:a,pts[0]),last=pts[pts.length-1];
  return <div className="sh-card sh-trend" data-testid="series-rank-journey" ref={ref}>
    <small className="sh-trend-cap">All India Rank · upar = behtar</small>
    {w>0&&<Chart pts={pts} w={w} maxDay={maxDay} nav={nav}/>}
    <small className="sh-trend-cap" data-testid="series-rank-status">Best #{grouped(best.rank)} (Day {best.day}) · Abhi #{grouped(last.rank)} of {grouped(last.n)} (Day {last.day})</small>
  </div>;
}
