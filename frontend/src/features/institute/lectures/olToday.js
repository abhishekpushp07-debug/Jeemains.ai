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
 const n=online?.new_lectures||0;
 if(!n)return null;
 return <Link to={base+'/online?view=recordings'} className="inst-card td-fu-link" data-testid="td-lectures"><MonitorPlay size={18} aria-hidden="true"/>
  <strong data-testid="td-lectures-value">{n} new recorded lecture{n===1?'':'s'}</strong><span>from the last 7 days</span></Link>;
}
