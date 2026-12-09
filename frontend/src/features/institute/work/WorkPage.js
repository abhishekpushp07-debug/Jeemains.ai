import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Plus} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {GiveDialog} from './GiveDialog';
import {GivenDetail} from './GivenDetail';
import {StudentWork} from './StudentWork';
import {KindTag,whenText} from './workParts';

function GivenRow({r,onOpen}){
 const what=r.kind==='notes'?'students':r.kind==='worksheet'?'marked done':'submitted';
 return <li><button type="button" className="wk-row" onClick={()=>onOpen(r.id)} data-testid={'wk-given-'+r.id}>
  <span className="wk-row-main"><KindTag kind={r.kind}/><strong>{r.title}</strong><small>{[r.batches.join(', '),whenText(r)].filter(Boolean).join(' · ')}</small></span>
  <span className="wk-count" data-testid={'wk-given-count-'+r.id}><b>{r.kind==='notes'?r.students:`${r.done}/${r.students}`}</b><small>{what}</small></span>
 </button></li>;
}

function StaffWork({inst}){
 const [params,setParams]=useSearchParams();const item=params.get('item');
 const [data,setData]=useState(null),[error,setError]=useState(''),[give,setGive]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/releases`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id]);
 useEffect(()=>{if(!item)load();},[load,item]);
 if(item)return <GivenDetail iid={inst.id} id={item} onBack={()=>setParams({})}/>;
 return <div className="wk-page" data-testid="work-page">
  <div className="dv-top"><h2 className="dv-h">Work given</h2><Button className="btn btn-primary" onClick={()=>setGive(true)} data-testid="wk-give"><Plus size={16}/>Give work</Button></div>
  <p className="inst-muted inst-small dv-rules">Notes and worksheets come from your Drive. DPPs and timed tests come from Papers and open in JeeLive's test screen. Scores and ranks stay inside your institute.</p>
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="wk-empty">Nothing given yet.</p>}
  {data?.items.length>0&&<ul className="wk-list" data-testid="wk-given-list">{data.items.map(r=><GivenRow key={r.id} r={r} onOpen={id=>setParams({item:id})}/>)}</ul>}
  {give&&<GiveDialog iid={inst.id} role={inst.role} onClose={()=>setGive(false)} onGiven={load}/>}
 </div>;
}

export default function WorkPage(){
 const {inst}=useInstitute();
 return inst.role==='student'?<StudentWork iid={inst.id}/>:<StaffWork inst={inst}/>;
}
