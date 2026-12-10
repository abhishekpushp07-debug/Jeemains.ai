import React,{useCallback,useEffect,useState} from 'react';
import {BellRing,CalendarClock,Megaphone,Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Label} from '../../../components/ui/label';
import {Textarea} from '../../../components/ui/textarea';
import {useInstitute} from '../instituteContext';
import {BatchPicks} from '../people/peopleParts';

const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});
const TO={all:'Everyone',batches:'Batches',teachers:'Teachers'};

function Composer({iid,postAll,onPosted}){
 const [open,setOpen]=useState(false);
 const [f,setF]=useState({audience:postAll?'all':'batches',batch_ids:[],title:'',body:''}),[busy,setBusy]=useState(false),[batches,setBatches]=useState([]);
 useEffect(()=>{if(open)api('/institutes/'+iid+'/setup').then(s=>{const cn=Object.fromEntries(s.courses.map(c=>[c.id,c.name]));
  setBatches(s.batches.filter(b=>b.status==='active').map(b=>({id:b.id,name:b.name,course:cn[b.course_id]||''})));}).catch(()=>{});},[iid,open]);
 const set=v=>setF(o=>({...o,...v}));
 async function send(e){e.preventDefault();setBusy(true);
  try{const r=await post(`/institutes/${iid}/notices`,f);toast.success(r.message);set({title:'',body:'',batch_ids:[]});setOpen(false);onPosted();}catch(err){toast.error(err.message);}setBusy(false);}
 const ready=f.title.trim().length>=2&&(f.audience!=='batches'||f.batch_ids.length);
 if(!open)return <div><Button className="btn btn-primary" onClick={()=>setOpen(true)} data-testid="notice-new"><Megaphone size={16}/>New notice</Button></div>;
 return <form className="inst-card tt-form" onSubmit={send} data-testid="notice-composer">
  <h3><Megaphone size={18}/>New notice</h3>
  {postAll&&<div className="inst-subnav" role="group" aria-label="Send to">{Object.entries(TO).map(([k,l])=><button type="button" key={k} className={f.audience===k?'is-on':''} aria-pressed={f.audience===k} onClick={()=>set({audience:k})} data-testid={'notice-to-'+k}>{l}</button>)}</div>}
  {f.audience==='batches'&&<BatchPicks batches={batches} value={f.batch_ids} onChange={v=>set({batch_ids:v})} testId="notice-batch"/>}
  <div className="inst-field"><Label htmlFor="notice-title">Title</Label><Input id="notice-title" value={f.title} maxLength={100} placeholder="e.g. Test on Sunday" onChange={e=>set({title:e.target.value})} data-testid="notice-title"/></div>
  <div className="inst-field"><Label htmlFor="notice-body">Message (optional)</Label><Textarea id="notice-body" value={f.body} maxLength={2000} rows={3} onChange={e=>set({body:e.target.value})} data-testid="notice-body"/></div>
  <div className="inst-people-actions"><Button type="submit" className="btn btn-primary" disabled={!ready||busy} data-testid="notice-send">Post notice</Button>
   <Button type="button" variant="ghost" onClick={()=>setOpen(false)} data-testid="notice-close">Close</Button></div>
 </form>;
}

function NoticeItem({iid,n,onRemoved}){
 async function remove(){if(!window.confirm('Remove this notice?'))return;try{const r=await post(`/institutes/${iid}/notices/${n.id}/remove`);toast.success(r.message);onRemoved();}catch(e){toast.error(e.message);}}
 return <li className={'nt-item'+(n.new?' is-new':'')} data-testid={'notice-'+n.id}>
  <div className="nt-head">{n.kind==='change'&&<span className="tt-flag" data-testid={'notice-change-'+n.id}><CalendarClock size={13}/>Timetable</span>}
   {n.kind==='reminder'&&<span className="tt-flag" data-testid={'notice-reminder-'+n.id}><BellRing size={13}/>Lectures</span>}
   {n.new&&<span className="nt-new" data-testid={'notice-new-'+n.id}>New</span>}
   <strong className="nt-title">{n.title}</strong></div>
  {n.body&&<p className="nt-body">{n.body}</p>}
  <p className="inst-muted inst-small">{n.by} · {AT(n.at)}{n.audience==='teachers'?' · to teachers':n.batches.length?' · '+n.batches.join(', '):n.audience==='all'?' · to everyone':''}</p>
  {n.can_remove&&<Button size="sm" variant="ghost" onClick={remove} aria-label="Remove notice" data-testid={'notice-remove-'+n.id}><Trash2 size={14}/>Remove</Button>}
 </li>;
}

export default function NoticesPage(){
 const {inst}=useInstitute();
 const [page,setPage]=useState(1),[data,setData]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${inst.id}/notices?page=${page}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id,page]);
 useEffect(()=>{load();},[load]);
 return <div className="nt-page" data-testid="notices-page">
  {data?.can_post&&<Composer iid={inst.id} postAll={data.post_all} onPosted={load}/>}
  <ErrorBox error={error} retry={load}/>
  {!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted" data-testid="notices-none">No notices yet.</p>}
  {data&&data.items.length>0&&<ul className="nt-list">{data.items.map(n=><NoticeItem key={n.id} iid={inst.id} n={n} onRemoved={load}/>)}</ul>}
  {data&&data.pages>1&&<div className="inst-people-actions"><Button variant="outline" size="sm" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid="notices-prev">Newer</Button>
   <Button variant="outline" size="sm" disabled={page>=data.pages} onClick={()=>setPage(p=>p+1)} data-testid="notices-next">Older</Button></div>}
 </div>;
}
