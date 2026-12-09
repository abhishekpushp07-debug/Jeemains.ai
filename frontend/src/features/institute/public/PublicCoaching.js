import React,{useEffect,useState} from 'react';
import {useParams} from 'react-router-dom';
import {CheckCircle2,Clock,Mail,MapPin,Phone,Send} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {logoSrc,initials} from '../../../lib/institute';
import {usePageTitle} from '../../../lib/pageMeta';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Label} from '../../../components/ui/label';
import '../../../institute.css';

const EMPTY={name:'',phone:'',class_level:'',course_id:'',message:'',website:''};

function Form({slug,d}){
 const [f,setF]=useState(EMPTY),[busy,setBusy]=useState(false),[done,setDone]=useState(''),[error,setError]=useState('');
 const set=v=>setF(o=>({...o,...v}));
 async function send(e){e.preventDefault();setBusy(true);setError('');
  try{const r=await post(`/public/coaching/${slug}/enquiries`,{...f,course_id:f.course_id||null});setDone(r.message);setF(EMPTY);}catch(err){setError(err.message);}setBusy(false);}
 if(done)return <div className="pc-form pc-done" data-testid="pub-done"><CheckCircle2 size={28} aria-hidden="true"/><strong>{done}</strong>
  <Button variant="outline" onClick={()=>setDone('')} data-testid="pub-again">Send another enquiry</Button></div>;
 return <form className="pc-form" onSubmit={send} id="enquire" data-testid="pub-form">
  <h2>Admission enquiry</h2><p className="inst-muted inst-small">Leave your number. {d.name} will call you.</p>
  <div className="inst-field"><Label htmlFor="pub-name">Student's name</Label><Input id="pub-name" value={f.name} maxLength={60} onChange={e=>set({name:e.target.value})} autoComplete="name" data-testid="pub-name"/></div>
  <div className="inst-field"><Label htmlFor="pub-phone">Mobile number</Label><Input id="pub-phone" value={f.phone} maxLength={20} inputMode="tel" autoComplete="tel" placeholder="10-digit mobile" onChange={e=>set({phone:e.target.value})} data-testid="pub-phone"/></div>
  <div className="inst-field"><span className="pc-label">Class</span><div className="inst-chips" role="radiogroup" aria-label="Class">{Object.entries(d.classes).map(([k,l])=>
   <button type="button" key={k} role="radio" aria-checked={f.class_level===k} className={'inst-chip'+(f.class_level===k?' is-on':'')} onClick={()=>set({class_level:k})} data-testid={'pub-class-'+k}>{l}</button>)}</div></div>
  {d.courses.length>0&&<div className="inst-field"><span className="pc-label">Course (optional)</span><div className="inst-chips" role="radiogroup" aria-label="Course">{d.courses.map(c=>
   <button type="button" key={c.id} role="radio" aria-checked={f.course_id===c.id} className={'inst-chip'+(f.course_id===c.id?' is-on':'')} onClick={()=>set({course_id:f.course_id===c.id?'':c.id})} data-testid={'pub-course-'+c.id}>{c.name}</button>)}</div></div>}
  <div className="inst-field"><Label htmlFor="pub-msg">Anything to ask? (optional)</Label><Textarea id="pub-msg" rows={3} maxLength={600} value={f.message} onChange={e=>set({message:e.target.value})} data-testid="pub-message"/></div>
  <input className="pc-trap" tabIndex={-1} autoComplete="off" aria-hidden="true" name="website" value={f.website} onChange={e=>set({website:e.target.value})} data-testid="pub-website"/>
  <ErrorBox error={error}/>
  <Button type="submit" className="btn btn-primary pc-send" disabled={busy||f.name.trim().length<2||f.phone.trim().length<10||!f.class_level} data-testid="pub-send"><Send size={16}/>{busy?'Sending…':'Send enquiry'}</Button>
  <p className="inst-muted inst-small">By sending, you agree that {d.name} may call you about admission. Your number goes only to them.</p>
 </form>;
}

function Contact({c}){
 if(!Object.keys(c).length)return null;
 return <section className="pc-sec" data-testid="pub-contact"><h2>Contact</h2><ul className="pc-contact">
  {c.phone&&<li><Phone size={16}/><a href={'tel:'+c.phone} data-testid="pub-contact-phone">{c.phone}</a></li>}
  {c.email&&<li><Mail size={16}/><a href={'mailto:'+c.email} data-testid="pub-contact-email">{c.email}</a></li>}
  {c.address&&<li><MapPin size={16}/><span data-testid="pub-contact-address">{c.address}</span></li>}
  {c.timings&&<li><Clock size={16}/><span data-testid="pub-contact-timings">{c.timings}</span></li>}</ul></section>;
}

export default function PublicCoaching(){
 const {slug}=useParams();const [d,setD]=useState(null),[error,setError]=useState('');
 usePageTitle(d?`${d.name}${d.city?', '+d.city:''} · Admissions`:'Coaching');
 useEffect(()=>{api(`/public/coaching/${slug}`).then(setD).catch(e=>setError(e.message));},[slug]);
 if(error)return <main className="pc-page"><ErrorBox error={error}/></main>;
 if(!d)return <main className="pc-page"><Loading/></main>;
 return <main className="pc-page" data-testid="pub-page">
  <div className="pc-main">
   <header className="pc-hero">{d.logo?<img src={logoSrc(d.logo)} alt="" className="pc-logo"/>:<span className="pc-logo pc-initials" aria-hidden="true">{initials(d.name)}</span>}
    <div><h1 data-testid="pub-name-title">{d.name}</h1><p className="inst-muted">{d.city}{d.exams.length?' · '+d.exams.join(', '):''}</p></div></header>
   <a href="#enquire" className="btn btn-primary pc-jump" data-testid="pub-jump">Send an admission enquiry</a>
   <section className="pc-sec"><h2>About us</h2><p className="pc-about" data-testid="pub-about">{d.about}</p></section>
   {d.highlights.length>0&&<section className="pc-sec"><h2>Why students choose us</h2><ul className="pc-points" data-testid="pub-highlights">{d.highlights.map((h,i)=><li key={i}><CheckCircle2 size={16}/>{h}</li>)}</ul></section>}
   {d.courses.length>0&&<section className="pc-sec"><h2>Courses</h2><div className="pc-courses" data-testid="pub-courses">{d.courses.map(c=><span key={c.id} data-testid={'pub-course-chip-'+c.id}>{c.name}</span>)}</div></section>}
   <Contact c={d.contact}/>
  </div>
  <aside className="pc-side"><Form slug={slug} d={d}/></aside>
  <p className="pc-foot inst-muted inst-small">Page made with JeeLive.ai</p>
 </main>;
}
