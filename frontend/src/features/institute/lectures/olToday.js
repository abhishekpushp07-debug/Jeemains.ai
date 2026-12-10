import React from 'react';
import {Link} from 'react-router-dom';
import {MonitorPlay} from 'lucide-react';
import {JoinButton,syncClock} from './olJoin';
import '../../../institute-online.css';

// A student's Today: Join next to today's online classes, and recorded lectures from the last 7 days not yet opened.
export function OnlineFor({iid,c,online}){
 const j=online?.live?.find(x=>x.class_id===c.id);
 syncClock(online?.server_now);
 return j?<div className="ol-today-join"><JoinButton iid={iid} cid={c.id} link={j} testId={'td-join-'+c.id}/></div>:null;
}

export function NewLectures({online,base}){
 const n=online?.new_lectures||0,of=online?.week_lectures||n;
 if(!n)return null;
 return <Link to={base+'/online?view=recordings'} className="inst-card td-fu-link" data-testid="td-lectures"><MonitorPlay size={18} aria-hidden="true"/>
  <strong data-testid="td-lectures-value">{n} lecture{n===1?'':'s'} not opened this week</strong><span>{of>n?`of ${of} from the last 7 days · `:''}Open Lectures</span></Link>;
}

const short=t=>new Date(t*1000).toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'Asia/Kolkata'});

// The parent's page: this week's lectures (watched, and the ones not opened by name), then the last 30 days' count.
export function ChildLectures({l}){
 if(!l)return null;
 const w=l.week;
 return <section className="inst-card cv-card" data-testid="pc-lectures"><h3><MonitorPlay size={18}/>Recorded lectures</h3>
  {w&&<p data-testid="pc-lectures-week">{w.given?`This week: ${w.watched} of ${w.given} watched · ${w.unopened} not opened yet.`:'No recorded lectures this week.'}</p>}
  {w?.list?.length>0&&<ul className="ol-child-list" data-testid="pc-lectures-unopened">{w.list.map(x=><li key={x.id} data-testid={'pc-unopened-'+x.id}>
   <strong>{x.title}</strong><small className="inst-muted">{[x.subject,x.chapter,short(x.at)].filter(Boolean).join(' · ')}</small></li>)}</ul>}
  <p className="inst-muted inst-small" data-testid="pc-lectures-value">{l.given?`${l.watched} of ${l.given} lectures from the last ${l.days} days marked watched.`:`No recorded lectures in the last ${l.days} days.`}</p>
 </section>;
}
