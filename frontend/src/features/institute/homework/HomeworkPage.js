import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Plus} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {useInstitute} from '../instituteContext';
import {istAt} from '../work/workParts';
import {GiveHomework} from './hwGive';
import {HomeworkDetail} from './hwDetail';
import {size} from './hwFiles';
import {MyHomework} from './hwStudent';

function Row({r,onOpen}){
 return <li><button type="button" className="wk-row" onClick={()=>onOpen(r.id)} data-testid={'hw-given-'+r.id}>
  <span className="wk-row-main"><strong>{r.title}</strong><small>{[r.batches.join(', '),'Due '+istAt(r.due_at)].join(' · ')}</small></span>
  {r.to_check>0&&<span className="wk-state is-open" data-testid={'hw-given-tocheck-'+r.id}>{r.to_check} to check</span>}
  <span className="wk-count" data-testid={'hw-given-count-'+r.id}><b>{r.handed}/{r.students}</b><small>handed in</small></span>
 </button></li>;
}

function StaffHomework({inst}){
 const [params,setParams]=useSearchParams();const item=params.get('item');
 const [data,setData]=useState(null),[error,setError]=useState(''),[give,setGive]=useState(false);
 const load=useCallback(()=>api(`/institutes/${inst.id}/homework`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id]);
 useEffect(()=>{if(!item)load();},[load,item]);
 if(item)return <HomeworkDetail iid={inst.id} id={item} onBack={()=>setParams({})}/>;
 return <div className="wk-page" data-testid="hw-page">
  <div className="dv-top"><h2 className="dv-h">Homework</h2><Button className="btn btn-primary" onClick={()=>setGive(true)} data-testid="hw-give"><Plus size={16}/>Give homework</Button></div>
  <p className="inst-muted inst-small dv-rules">Students hand in photos or a PDF. You check them here, give marks and a comment, or ask for a redo.
   {data?.space&&<> Homework files use {size(data.space.homework)} of your Drive space ({size(data.space.used)} of {size(data.space.limit)} used).</>}</p>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="hw-empty">No homework given yet.</p>}
  {data?.items.length>0&&<ul className="wk-list" data-testid="hw-given-list">{data.items.map(r=><Row key={r.id} r={r} onOpen={id=>setParams({item:id})}/>)}</ul>}
  {give&&<GiveHomework iid={inst.id} role={inst.role} onClose={()=>setGive(false)} onGiven={load}/>}
 </div>;
}

export default function HomeworkPage(){
 const {inst}=useInstitute();
 return inst.role==='student'?<MyHomework iid={inst.id}/>:<StaffHomework inst={inst}/>;
}
