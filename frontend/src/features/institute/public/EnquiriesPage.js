import React,{useCallback,useEffect,useState} from 'react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {useInstitute} from '../instituteContext';
import {EnquiryItem,STATUS} from './enquiryParts';
import {PageEditor} from './PageEditor';

function Desk({iid}){
 const [status,setStatus]=useState('new'),[d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/enquiries${status?'?status='+status:''}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,status]);
 useEffect(()=>{setD(null);load();},[load]);
 const all=d?Object.values(d.counts).reduce((a,b)=>a+b,0):0;
 return <div className="en-desk" data-testid="en-desk">
  <div className="inst-subnav" role="group" aria-label="Status">{[['','All',all],...Object.entries(STATUS).map(([k,l])=>[k,l,d?.counts[k]])].map(([k,l,n])=>
   <button type="button" key={k||'all'} className={status===k?'is-on':''} aria-pressed={status===k} onClick={()=>setStatus(k)} data-testid={'en-filter-'+(k||'all')}>{l}{n!=null?` (${n})`:''}</button>)}</div>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&!d.items.length&&<p className="inst-muted dv-empty" data-testid="en-empty">{status==='new'?'No new enquiries.':'Nothing here.'} Enquiries come from your public page.</p>}
  {d&&<ul className="en-list" data-testid="en-list">{d.items.map(e=><EnquiryItem key={e.id+e.revision} iid={iid} e={e} onSaved={load}/>)}</ul>}
  {d?.more&&<p className="inst-muted inst-small">Showing the latest 500.</p>}
 </div>;
}

export default function EnquiriesPage(){
 const {inst}=useInstitute();const manage=['owner','manager'].includes(inst.role);
 const [pane,setPane]=useState('desk');
 return <div className="wk-page" data-testid="en-page"><h2 className="dv-h">Admission enquiries</h2>
  {manage&&<div className="inst-subnav" role="tablist" aria-label="Enquiries">{[['desk','Enquiries'],['page','Public page']].map(([k,l])=>
   <button type="button" role="tab" key={k} aria-selected={pane===k} className={pane===k?'is-on':''} onClick={()=>setPane(k)} data-testid={'en-pane-'+k}>{l}</button>)}</div>}
  {pane==='page'&&manage?<PageEditor iid={inst.id}/>:<Desk iid={inst.id}/>}
 </div>;
}
