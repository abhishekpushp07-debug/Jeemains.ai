import React,{useCallback,useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {ArrowRight,HeartHandshake} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {logoSrc,initials} from '../../../lib/institute';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';

// On the Run Your Institute page: a parent enters the code from the child's institute, then opens each linked child.
export function ParentBox(){
 const [data,setData]=useState(null),[code,setCode]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api('/institutes/parents/children').then(setData).catch(()=>setData(false)),[]);
 useEffect(()=>{load();},[load]);
 if(!data)return null;
 async function claim(e){e.preventDefault();setBusy(true);try{const r=await post('/institutes/parents/claim',{code:code.trim()});toast.success(r.message);setCode('');load();}catch(err){toast.error(err.message);}finally{setBusy(false);}}
 return <section className="inst-block" data-testid="parent-box">
  <h2>For parents</h2>
  {data.items.length>0&&<div className="inst-mine" data-testid="parent-children">{data.items.map(c=><Link key={c.link_id} to={`/institute/parents/${c.institute.id}/${c.child.id}`} className="inst-mine-card" data-testid={'parent-child-'+c.child.id}>
   {c.institute.logo?<img src={logoSrc(c.institute.logo)} alt="" width="48" height="48"/>:<span className="inst-initials" aria-hidden="true">{initials(c.institute.name)}</span>}
   <span><strong>{c.child.name}</strong><small>{c.institute.name}{c.institute.city?' · '+c.institute.city:''}{c.institute.paused?' · paused by JeeLive':''}</small></span>
   <ArrowRight size={18} aria-hidden="true"/></Link>)}</div>}
  <form className="inst-join" onSubmit={claim} data-testid="parent-claim">
   <span className="inst-offer-icon"><HeartHandshake size={20} aria-hidden="true"/></span>
   <div className="inst-join-body"><strong>Have a parent code from your child's institute?</strong>
    <small className="inst-muted">Use your own phone account, not your child's. You will see only your child's classes, attendance, results and notices.</small>
    <div className="inst-add-row"><Input value={code} maxLength={20} onChange={e=>setCode(e.target.value.toUpperCase())} placeholder="e.g. K7PM3QXA" aria-label="Parent code" autoCapitalize="characters" data-testid="parent-claim-code"/>
     <Button type="submit" className="btn btn-primary" disabled={busy||code.trim().length<6} data-testid="parent-claim-submit">{busy?'Linking…':'Link my child'}</Button></div></div>
  </form>
 </section>;
}
