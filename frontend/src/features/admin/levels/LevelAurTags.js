// Super Admin › Level aur Tags (JEE Main): where a question's level comes from, one row for each home. Every switch starts Off; a press is written with who and when.
import React,{useCallback,useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {Clock,Link2,Loader2,ShieldCheck} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {usePageTitle} from '../../../lib/pageMeta';
import {ErrorBox} from '../../../components/Shared';
import {LevelChip} from '../../../components/LevelChip';
import {fmtIST} from '../../../components/master/MasterShared';
import {HomeRow,TagsRow} from './LevelRows';
import {ClassLevels} from './ClassLevels';
import '../../../choice.css';
import {HOME_EXAM} from '../../../lib/exams';
import {SyllabusCard} from './SyllabusCard';

const n=v=>(v||0).toLocaleString('en-IN');
const NAME={aits:'AITS (All India)',chapters:'Chapter-wise',tags:'Tags students ko',high_chance:'High chance'};

function Legend({lv}){
 return <ul className="lt-legend" data-testid="level-legend">{lv.order.map(k=><li key={k} data-testid={'level-legend-'+k}>
  <LevelChip level={k} name={lv.names[k]}/><small>{lv.ranges[k].join('–')} · {n(lv.all[k])} cards</small></li>)}</ul>;
}

function File({f,label,id}){
 return <p data-testid={'level-excel-'+id}>{label}: {f?<>{f.filename} · {f.at?fmtIST(f.at):'—'}</>:'abhi nahi laga'}</p>;
}

function Strip({s}){
 const jod=s.jod,page=jod.section?`/super-admin/exam/${HOME_EXAM}/${jod.section}`:'/super-admin';
 return <section className="lt-strip" data-testid="level-strip">
  <div><h3><Clock size={13} aria-hidden="true"/>Excel kab laga</h3>
   <p data-testid="level-excel-cards"><b>{n(s.excel.cards)}</b> cards</p><File f={s.excel.a} label="Source A" id="a"/><File f={s.excel.b} label="Source B" id="b"/>
   <p><Link to="/super-admin/matched?tab=upload" data-testid="level-link-upload">Matched › Upload</Link></p></div>
  <div><h3><ShieldCheck size={13} aria-hidden="true"/>Jod</h3>
   <p data-testid="level-jod-state">{!jod.made?'Jod abhi nahi bana.':<>{fmtIST(jod.ran_at)} <span className={'lt-badge '+(jod.fresh?'is-good':'is-warn')} data-testid="level-jod-fresh">{jod.running?'Ban raha hai':jod.fresh?'Taaza':'Purana: Dobara jodo'}</span></>}</p>
   <p data-testid="level-jod-review"><b>{n(jod.review)}</b> sawaal "Aap dekhiye" list mein</p>
   <p><Link to={page} data-testid="level-link-jod">Jod aur "Aap dekhiye" list kholo</Link></p></div>
  <div><h3><Link2 size={13} aria-hidden="true"/>Chapter ke naam</h3>
   <p data-testid="level-names-state">"AITS ke analysis mein chapter ke naam": <b>{s.names.on?'On':'Off'}</b> · {n(s.names.named)} sawaal ko naam mila</p>
   <p>Yeh switch Jod wale page par hi hai.</p><p><Link to={page} data-testid="level-link-names">Wahan kholo</Link></p></div>
 </section>;
}

function Log({rows}){
 if(!rows.length)return null;
 return <section className="lt-panel" data-testid="level-log"><h2>Pichhle badlaav</h2>
  <ul className="lt-log">{rows.map((p,i)=><li key={i} data-testid={'level-log-'+i}>{fmtIST(p.at)} · {NAME[p.home]} · {p.on?'On':'Off'} · {p.by_name||'Owner'}</li>)}</ul></section>;
}

export default function LevelAurTags(){
 usePageTitle('Level aur Tags');
 const [d,setD]=useState(null),[error,setError]=useState(''),[saving,setSaving]=useState('');
 const load=useCallback(()=>api(`/admin/levels/${HOME_EXAM}`).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 const flip=(home,on)=>{setSaving(home);
  put(`/admin/levels/${HOME_EXAM}/switch`,{home,on,expected_revision:d.revision}).then(x=>{setD(x);toast.success(home==='tags'?(on?'Tags students ko: On. AITS (result ke baad) aur chapter-wise ke tag ab dikhenge.':'Tags students ko: Off. Ab koi tag nahi jata.'):home==='high_chance'?(on?'High chance: On. Analysis mein level ab tags sheet ke score se dikhega.':'High chance: Off. Analysis pehle jaisa.'):on?`${NAME[home]}: On. Analysis mein level ab card se dikhega.`:`${NAME[home]}: Off. Analysis pehle jaisa.`);})
   .catch(e=>{toast.error(e.message,{duration:10000});load();}).finally(()=>setSaving(''));};
 if(!d)return <div className="lt-page" data-testid="level-page"><ErrorBox error={error} retry={load}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>}</div>;
 return <div className="lt-page" data-testid="level-page">
  <header className="lt-head"><span className="ch-kicker dark">{d.exam?.name?.toUpperCase()}</span><h1>Level aur Tags</h1>
   <p>Har sawaal ka level uske "ghar" se aata hai. Switch On karne par us ghar ke analysis mein level sawaal ke card se dikhta hai: Easy, Medium, Hard, Extremely hard. Score, rank, paper aur attempt kabhi nahi badalte; Off karte hi analysis pehle jaisa ho jata hai.</p></header>
  <Legend lv={d.levels}/>
  <Strip s={d.strip}/>
  <ErrorBox error={error}/>
  <ul className="lt-rows" data-testid="level-rows">{d.homes.map(h=><HomeRow key={h.key} h={h} saving={saving} flip={flip}/>)}</ul>
  {d.tags&&<TagsRow t={d.tags} saving={saving} flip={flip}/>}
  <SyllabusCard s={d.syllabus}/>
  <ClassLevels/>
  <Log rows={d.log}/>
 </div>;
}
