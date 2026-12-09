import React,{useCallback,useEffect,useState} from 'react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {useInstitute} from '../instituteContext';
import {FeeSummary} from './feeParts';
import {BookPanel,DuesPanel,StudentFeesOpen} from './feePanels';
import {PlansPanel,SettingsPanel} from './feeSetup';

const VIEWS={dues:'Dues',book:'Counter book',plans:'Plans',settings:'Settings'};

function MyFees({iid}){
 const [f,setF]=useState(null),[err,setErr]=useState(null);
 const load=useCallback(()=>api(`/institutes/${iid}/fees/mine`).then(v=>{setF(v);setErr(null);}).catch(setErr),[iid]);
 useEffect(()=>{load();},[load]);
 if(err)return <ErrorBox error={err.message} retry={load}/>;
 if(!f)return <Loading/>;
 return <div className="fe-page" data-testid="fee-mine"><h2>My fees</h2><FeeSummary iid={iid} f={f} testId="fee-mine-summary"/></div>;
}

function Desk({iid}){
 const [view,setView]=useState('dues'),[who,setWho]=useState(null),[tick,setTick]=useState(0);
 const bump=()=>setTick(t=>t+1);
 return <div className="fe-page" data-testid="fee-desk">
  <h2>Fees</h2>
  <div className="inst-subnav" role="group" aria-label="Fees">{Object.entries(VIEWS).map(([k,l])=><button type="button" key={k} className={view===k?'is-on':''} aria-pressed={view===k} onClick={()=>setView(k)} data-testid={'fee-view-'+k}>{l}</button>)}</div>
  {view==='dues'&&<DuesPanel iid={iid} onOpen={setWho} tick={tick}/>}
  {view==='book'&&<BookPanel iid={iid} onOpen={setWho} tick={tick} onChanged={bump}/>}
  {view==='plans'&&<PlansPanel iid={iid}/>}
  {view==='settings'&&<SettingsPanel iid={iid}/>}
  <StudentFeesOpen iid={iid} who={who} onClose={()=>setWho(null)} onChanged={bump}/>
 </div>;
}

export default function FeesPage(){
 const {inst}=useInstitute();
 return inst.role==='student'?<MyFees iid={inst.id}/>:<Desk iid={inst.id}/>;
}
