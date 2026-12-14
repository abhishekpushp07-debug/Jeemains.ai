import React,{createContext,useContext,useState} from 'react';
import {Link,useNavigate} from 'react-router-dom';
import {Play,ArrowUpRight} from 'lucide-react';
import {Dialog,DialogContent,DialogTitle,DialogDescription} from '../ui/dialog';
import {useAuth} from '../../lib/auth';
import {SERIES_PATH} from '../LiveSeriesBanner';
import {istTime,shortDate} from './seriesData';
import {PROFILE} from '../../lib/examProfile';

const Ctx=createContext(null);
// The hub's "start this paper" pop-up; null outside the hub, where buttons keep their old page link.
export const useStartSheet=()=>useContext(Ctx);
const FACTS=[[String(PROFILE.paper),'questions'],['180','minutes'],['+4 / −1','marking']];

function Notes({slot}){
  if(slot.state==='archive')return <ul className="sh-start-notes"><li data-testid="series-start-confirm-practice">Yeh din nikal chuka hai, isliye yeh practice attempt hai — live streak aur live result mein nahi judega.</li><li>Haan dabate hi get-ready screen khulegi, phir aapka timer chalega. Submit final hota hai.</li></ul>;
  return <ul className="sh-start-notes"><li>Haan dabate hi get-ready screen khulegi, phir aapka 180 minute ka timer chalega.</li><li data-testid="series-start-confirm-window">Naye start {istTime(slot.last_start_at)} IST tak. Ek profile, ek live attempt; resume par wahi deadline rehti hai.</li><li>Submit ke turant baad score. Answers, solutions aur All India Rank {istTime(slot.closes_at)} IST par.</li></ul>;
}

function Sheet({d,close}){
  const nav=useNavigate(),{user}=useAuth(),{slot}=d,archive=slot.state==='archive';
  const go=start=>{close();nav('/sets/'+slot.set_id,{state:{returnTo:SERIES_PATH,...(start?{autoStart:true}:{})}});};
  return <DialogContent className="sh-start" data-testid="series-start-confirm">
    <span className="sh-start-kicker" data-testid="series-start-confirm-day">DAY {d.day} · {archive?'PRACTICE':'LIVE TODAY'} · {shortDate(d.date).toUpperCase()}</span>
    <DialogTitle className="sh-start-title">{archive?'Is din ka test shuru karein?':'Aaj ka test shuru karein?'}</DialogTitle>
    <DialogDescription className="sh-start-paper" data-testid="series-start-confirm-title">{slot.title}</DialogDescription>
    <div className="sh-start-facts">{FACTS.map(([v,l],i)=><div key={l} className={'sh-start-fact'+(i?' is-next':'')}><strong>{v}</strong><small>{l}</small></div>)}</div>
    <Notes slot={slot}/>
    {user?<button type="button" className="sh-red is-action" onClick={()=>go(true)} data-testid="series-start-confirm-yes"><span className="sh-red-body"><Play size={18}/><strong>Haan, shuru karo</strong></span></button>
      :<Link className="sh-red is-action" to={'/login?next='+encodeURIComponent(SERIES_PATH)} onClick={close} data-testid="series-start-confirm-signin"><span className="sh-red-body"><strong>Sign in to start</strong><ArrowUpRight size={18}/></span></Link>}
    <div className="sh-start-foot"><button type="button" className="sh-start-no" onClick={close} data-testid="series-start-confirm-no">Abhi nahi</button><button type="button" className="sh-start-rules" onClick={()=>go(false)} data-testid="series-start-confirm-rules">Poore rules dekho<ArrowUpRight size={14}/></button></div>
  </DialogContent>;
}

export function StartSheetProvider({children}){
  const [d,setD]=useState(null);
  return <Ctx.Provider value={setD}>{children}<Dialog open={!!d} onOpenChange={o=>{if(!o)setD(null);}}>{d&&<Sheet d={d} close={()=>setD(null)}/>}</Dialog></Ctx.Provider>;
}
