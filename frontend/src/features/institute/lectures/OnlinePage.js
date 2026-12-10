import React from 'react';
import {useSearchParams} from 'react-router-dom';
import {MonitorPlay} from 'lucide-react';
import {useInstitute} from '../instituteContext';
import {LiveClasses} from './olLive';
import {Recordings} from './olLectures';
import '../../../institute-online.css';

const VIEWS=[['live','Live classes'],['recordings','Recordings']];

export default function OnlinePage(){
 const {inst}=useInstitute();
 const [params,setParams]=useSearchParams();
 const view=params.get('view')==='recordings'?'recordings':'live';
 return <div className="wk-page ol-page" data-testid="online-page">
  <div className="dv-top"><h2 className="dv-h"><MonitorPlay size={19} aria-hidden="true"/>Online classes</h2>
   <div className="ol-switch" role="tablist" aria-label="Online classes">{VIEWS.map(([k,l])=><button key={k} type="button" role="tab" aria-selected={view===k}
    className={'ol-switch-btn'+(view===k?' is-on':'')} onClick={()=>setParams(k==='live'?{}:{view:k})} data-testid={'online-view-'+k}>{l}</button>)}</div></div>
  {view==='live'?<LiveClasses inst={inst}/>:<Recordings inst={inst}/>}
 </div>;
}
