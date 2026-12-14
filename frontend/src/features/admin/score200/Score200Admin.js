// Super Admin › Score 200 (Bloodline · Wing Fire): files and dry run, the 24 mocks with their crop check and Live, recipes and samples.
import {PROFILE} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {usePageTitle} from '../../../lib/pageMeta';
import {Switch} from '../../../components/ui/switch';
import {ErrorBox} from '../../../components/Shared';
import T200Import from './T200Import';
import T200Mocks from './T200Mocks';
import T200Recipes from './T200Recipes';
import '../../../choice.css';
import '../../../score200.css';

// NeetLive: "Series 1" / "Series 2" until the owner names them (Phase 66); JeeLive unchanged
const SERIES=PROFILE.paper>100?[['bloodline','Series 1'],['wingfire','Series 2']]:[['bloodline','Bloodline · Push to 160'],['wingfire','Wing Fire · Fly to 200']];
const PANES=[['import','PDF aur Dry run'],['mocks','Mocks aur Crop'],['recipes','Recipe aur Samples']];

function Switches({s,x,refresh}){
 async function set(k,v){try{const r=await put(`/admin/score200/${s}/switches`,{[k]:v});toast.success(r.message);refresh();}catch(e){toast.error(e.message,{duration:10000});}}
 return <div className="s2a-card" data-testid="s2a-switches">
  <div className="ch-admin-switch"><Switch checked={x.live} disabled={!x.version} onCheckedChange={v=>set('live',v)} id="s2a-live" data-testid="s2a-switch-live"/>
   <label htmlFor="s2a-live"><b>Series students ko dikhe</b><small>Off par bhi Home ka card aur page "Coming soon" dikhata hai. Mock sirf tab khulta hai jab woh khud Live ho.</small></label></div>
  <div className="ch-admin-switch"><Switch checked={x.weightage_on} disabled={!x.version} onCheckedChange={v=>set('weightage_on',v)} id="s2a-wt" data-testid="s2a-switch-weightage"/>
   <label htmlFor="s2a-wt"><b>Fresh paper (weightage) chalu</b><small>Pehle "Recipe aur Samples" mein 5 sample dekhiye. Roz ki koi had nahi. Original mock waise hi rahenge.</small></label></div>
 </div>;
}

function Status({x}){
 const c=x.crop||{},pct=c.total?Math.round(100*c.done/c.total):0;
 return <div className="ch-admin-stats" data-testid="s2a-status">
  <div><strong data-testid="s2a-version">v{x.version}</strong><span>Bank version</span></div>
  <div><strong>{x.mocks_live}/{PROFILE.paper>100?x.mocks_total:24}</strong><span>Live mock</span></div>
  <div><strong>{x.mocks_passed}/{PROFILE.paper>100?x.mocks_total:24}</strong><span>Crop Pass</span></div>
  <div><strong>{x.issued}</strong><span>Fresh paper diye</span></div>
  <div style={{minWidth:180}}><strong data-testid="s2a-crop-state">{c.state==='running'?<><Loader2 size={14} className="spin"/> {pct}%</>:c.state==='done'?'Tasveerein taiyaar':c.state==='failed'?'Kuch ruka':'—'}</strong>
   <span>{c.done||0}/{c.total||0} sawaalon ki tasveer{c.failed?.length?` · ruke: ${c.failed.slice(0,5).join(', ')}`:''}</span><div className="s2a-bar"><i style={{width:pct+'%'}}/></div></div>
 </div>;
}

export default function Score200Admin(){
 usePageTitle('Score 200');
 const [d,setD]=useState(null),[error,setError]=useState(''),[s,setS]=useState('bloodline'),[pane,setPane]=useState('import');
 const load=useCallback(()=>api('/admin/score200').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 const running=d&&Object.values(d.series).some(x=>x.crop?.state==='running'||x.crop?.state==='queued');
 useEffect(()=>{if(!running)return;const t=setInterval(load,4000);return()=>clearInterval(t);},[running,load]);
 if(!d)return <div className="ch-admin" data-testid="s2a-page"><ErrorBox error={error} retry={load}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>}</div>;
 const x=d.series[s];
 return <div className="ch-admin s2a" data-testid="s2a-page">
  <header><span className="ch-kicker dark">{PROFILE.paper>100?`NEET UG · ${PROFILE.score_name.toUpperCase()}`:'JEE MAIN · TEJAS 200'}</span><h1>{PROFILE.paper>100?PROFILE.score_name:'Score 200'}</h1>
   <p className="ch-muted">{PROFILE.paper>100?`Har series: jitne mock bank mein, har original mock ${PROFILE.paper} sawaal (sirf MCQ, 180 minute, +4 / −1 / 0).`:'Har series: 1,800 sawaal, 24 original mock (75 sawaal, 180 minute, +4 / −1 / 0, numerical mein minus aur 0 bhi).'} Original mock aur fresh (weightage) paper dono. Rank aur Dream Meter abhi nahi.</p></header>
  <div className="s2a-tabs">{SERIES.map(([k,l])=><button key={k} type="button" className={s===k?'on':''} onClick={()=>setS(k)} data-testid={'s2a-series-'+k}>{l}</button>)}</div>
  <Status x={x}/>
  <Switches s={s} x={x} refresh={load}/>
  <div className="s2a-tabs">{PANES.map(([k,l])=><button key={k} type="button" className={pane===k?'on':''} onClick={()=>setPane(k)} data-testid={'s2a-pane-'+k}>{l}</button>)}</div>
  {pane==='import'&&<T200Import key={s} s={s} ov={x} refresh={load}/>}
  {pane==='mocks'&&<T200Mocks key={s} s={s} refresh={load}/>}
  {pane==='recipes'&&<T200Recipes key={s} s={s}/>}
 </div>;
}
