// Super Admin › High chance (JEE Main): each subject's "open" switch (Off as it starts) and each subject's list. No daily limit (owner, 30 Nov).
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Save} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {Switch} from '../../components/ui/switch';
import {ErrorBox} from '../../components/Shared';
import {SubjectTabs} from '../../components/choice/ChoiceParts';
import {SubjectPanel} from '../../components/highchance/HcAdmin';
import {HcSwitch} from '../../components/highchance/HcSwitch';
import {SHORT,SUBJECTS} from '../../lib/choice';
import '../../choice.css';
import '../../highchance.css';

import {PROFILE} from '../../lib/examProfile';
import {HOME_EXAM} from '../../lib/exams';
function Settings({d,onPage}){
 const [open,setOpen]=useState(()=>Object.fromEntries(d.subjects.map(s=>[s.name,s.open]))),[busy,setBusy]=useState(false);
 async function save(){setBusy(true);
  try{const r=await put('/admin/high-chance/'+HOME_EXAM+'/settings',{open,expected_revision:d.revision});toast.success(r.message);onPage(r);}
  catch(e){toast.error(e.message,{duration:10000});}finally{setBusy(false);}}
 return <section className="ch-card ch-admin-form" data-testid="hc-admin-settings">
  {d.subjects.map(s=><div className="ch-admin-switch" key={s.name}><Switch checked={open[s.name]} onCheckedChange={v=>setOpen(x=>({...x,[s.name]:v}))} id={'hc-open-'+s.name} data-testid={'hc-admin-open-'+s.name.toLowerCase()}/>
   <label htmlFor={'hc-open-'+s.name}><b>{SHORT[s.name]} khula</b><small>{s.count} sawaal list mein. Khulte hi website aur app (2 se 4 minute mein) par iska box khulta hai; saare khulne par bada button.</small></label></div>)}
  <p className="ch-muted" data-testid="hc-admin-daily">Roz ki koi had nahi: student jitne chahe utne mock bana sakta hai.</p>
  <button type="button" className="ch-btn" disabled={busy} onClick={save} data-testid="hc-admin-save">{busy?<Loader2 size={16} className="spin"/>:<Save size={16}/>}Save</button>
  <small className="ch-muted" data-testid="hc-admin-revision">Revision {d.revision}{d.updated_at?` · ${d.updated_by||'Owner'} · ${new Date(d.updated_at*1000).toLocaleString('en-IN')}`:''}</small>
 </section>;
}

export default function AdminHighChance(){
 usePageTitle('High chance');
 const [d,setD]=useState(null),[error,setError]=useState(''),[tab,setTab]=useState('Physics');
 const load=useCallback(()=>api('/admin/high-chance/'+HOME_EXAM).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 if(!d)return <div className="ch-admin" data-testid="hc-admin-page"><ErrorBox error={error} retry={load}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>}</div>;
 const s=d.subjects.find(x=>x.name===tab);
 return <div className="ch-admin" data-testid="hc-admin-page">
  <header><span className="ch-kicker dark">{PROFILE.key.toUpperCase()}</span><h1>High chance</h1><p className="ch-muted">Har subject ke ~300 sawaal: sabse zyada repeat hone wale concepts. Mock {PROFILE.paper} sawaal aur 180 minute tak, +4 / −1 / 0; Rank, leaderboard aur Dream College meter nahi. Level "Level aur Tags" mein iske switch se.</p></header>
  <div className="ch-admin-stats" data-testid="hc-admin-stats">{[['today','Aaj ke mock'],['total','Sab mock'],['makers','Banane wale']].map(([k,l])=><div key={k}><strong data-testid={'hc-admin-stat-'+k}>{d.stats[k]}</strong><span>{l}</span></div>)}</div>
  <Settings key={d.revision} d={d} onPage={x=>setD(x)}/>
  <HcSwitch d={d} onPage={x=>setD(x)}/>
  <SubjectTabs prefix="hc-admin-tab" value={tab} onChange={setTab} items={SUBJECTS.map(n=>({subject:n,count:d.subjects.find(x=>x.name===n).count}))}/>
  <SubjectPanel key={tab} d={d} s={s} onPage={x=>setD(x)} reload={load}/>
 </div>;
}
