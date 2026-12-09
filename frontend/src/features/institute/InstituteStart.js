import React,{useState} from 'react';
import {Navigate,useNavigate} from 'react-router-dom';
import {ArrowRight,ImagePlus} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {useInstituteState} from '../../lib/institute';
import {usePageTitle} from '../../lib/pageMeta';
import {Button} from '../../components/ui/button';
import {Input} from '../../components/ui/input';
import {Label} from '../../components/ui/label';
import {Loading} from '../../components/Shared';
import '../../institute.css';

export function ExamChips({all,value,onChange,testId='institute-exam'}){
 const toggle=e=>onChange(value.includes(e)?value.filter(x=>x!==e):value.length<8?[...value,e]:value);
 return <div className="inst-chips" role="group" aria-label="Exams taught">{all.map(e=><button type="button" key={e} className={'inst-chip'+(value.includes(e)?' is-on':'')} aria-pressed={value.includes(e)} onClick={()=>toggle(e)} data-testid={testId+'-'+e.toLowerCase().replace(/[^a-z0-9]+/g,'-')}>{e}</button>)}</div>;
}

export async function sendLogo(iid,file){
 const form=new FormData();form.append('file',file);
 return api('/institutes/'+iid+'/logo',{method:'POST',body:form});
}

export default function InstituteStart(){
 usePageTitle('Start your institute');
 const s=useInstituteState();const nav=useNavigate();
 const [name,setName]=useState(''),[city,setCity]=useState(''),[exams,setExams]=useState([]),[logo,setLogo]=useState(null),[busy,setBusy]=useState(false);
 if(s===null)return <Loading/>;
 if(!s.open)return <Navigate to="/home" replace/>;
 const ready=name.trim().length>=2&&city.trim().length>=2&&exams.length>0;
 async function submit(e){
  e.preventDefault();if(!ready||busy)return;setBusy(true);
  try{
   const r=await post('/institutes',{name:name.trim(),city:city.trim(),exams});
   if(logo){try{await sendLogo(r.id,logo);}catch(err){toast.error('Institute is ready, but the logo was not saved: '+err.message);}}
   toast.success(r.message);nav('/institute/'+r.id,{replace:true});
  }catch(err){toast.error(err.message);setBusy(false);}
 }
 return <div className="container page inst-start" data-testid="institute-start-page">
  <h1 data-testid="institute-start-title">Start your institute</h1>
  <p className="inst-hero-text">It is ready the moment you save. You become its Owner; you can change all of this later.</p>
  <form className="inst-form" onSubmit={submit} data-testid="institute-start-form">
   <div className="inst-field"><Label htmlFor="inst-name">Institute name</Label><Input id="inst-name" value={name} maxLength={80} onChange={e=>setName(e.target.value)} placeholder="For example: Sharma Classes" data-testid="institute-start-name"/></div>
   <div className="inst-field"><Label htmlFor="inst-city">City</Label><Input id="inst-city" value={city} maxLength={60} onChange={e=>setCity(e.target.value)} placeholder="For example: Kota" data-testid="institute-start-city"/></div>
   <div className="inst-field"><Label>Exams you teach</Label><ExamChips all={s.exams} value={exams} onChange={setExams}/></div>
   <div className="inst-field"><Label htmlFor="inst-logo">Logo (optional)</Label>
    <label className="inst-file" htmlFor="inst-logo"><ImagePlus size={18} aria-hidden="true"/><span data-testid="institute-start-logo-name">{logo?logo.name:'PNG, JPG or WebP, up to 2 MB'}</span></label>
    <input id="inst-logo" type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={e=>setLogo(e.target.files?.[0]||null)} data-testid="institute-start-logo"/></div>
   <Button type="submit" className="btn btn-primary" disabled={!ready||busy} data-testid="institute-start-submit">{busy?'Starting…':'Start my institute'}<ArrowRight size={17}/></Button>
  </form>
 </div>;
}
