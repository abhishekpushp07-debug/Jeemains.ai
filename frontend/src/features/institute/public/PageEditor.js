import React,{useCallback,useEffect,useState} from 'react';
import {Copy,ExternalLink} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Label} from '../../../components/ui/label';
import {Switch} from '../../../components/ui/switch';

const link=slug=>`${window.location.origin}/coaching/${slug}`;

function Field({id,label,children}){return <div className="inst-field"><Label htmlFor={id}>{label}</Label>{children}</div>;}

function Highlights({value,onChange}){
 const rows=[...value,...Array(Math.max(0,6-value.length)).fill('')].slice(0,6);
 return <div className="inst-field"><span className="pc-label">Highlights (up to 6 short lines, your own facts)</span>
  <div className="pe-lines">{rows.map((h,i)=><Input key={i} value={h} maxLength={90} placeholder={i===0?'e.g. Small batches of 30':''} aria-label={'Highlight '+(i+1)}
   onChange={e=>{const n=[...rows];n[i]=e.target.value;onChange(n.filter((x,j)=>x||j<n.length-1));}} data-testid={'pe-highlight-'+i}/>)}</div></div>;
}

export function PageEditor({iid}){
 const [d,setD]=useState(null),[f,setF]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/public`).then(v=>{setD(v);setF(v.page);setError('');}).catch(e=>setError(e.message)),[iid]);
 useEffect(()=>{load();},[load]);
 if(error&&!d)return <ErrorBox error={error} retry={load}/>;
 if(!f)return <Loading/>;
 const set=v=>setF(o=>({...o,...v}));
 async function save(){setBusy(true);try{const {slug,published,about,course_ids,phone,email,address,timings,revision}=f;
  const r=await put(`/institutes/${iid}/public`,{slug,published,about,course_ids,phone,email,address,timings,revision,highlights:f.highlights.filter(x=>x.trim())});
  setF(r.page);toast.success(r.message);}catch(e){toast.error(e.message);}setBusy(false);}
 const toggleCourse=id=>set({course_ids:f.course_ids.includes(id)?f.course_ids.filter(x=>x!==id):[...f.course_ids,id]});
 return <div className="pe-page" data-testid="pe-editor">
  {!d.live&&<p className="inst-note" data-testid="pe-not-live">Run Your Institute is not open to everyone yet, so this page cannot be seen outside JeeLive.</p>}
  <div className="pe-top"><label className="pe-publish"><Switch checked={f.published} onCheckedChange={v=>set({published:v})} data-testid="pe-published"/>
   <span><strong>{f.published?'Open to everyone':'Hidden'}</strong><small className="inst-muted"> after you save</small></span></label>
   {f.revision>0&&f.published&&<div className="wk-actions"><Button size="sm" variant="outline" onClick={()=>{navigator.clipboard?.writeText(link(f.slug));toast.success('Link copied.');}} data-testid="pe-copy"><Copy size={15}/>Copy link</Button>
    <a className="btn btn-ghost pe-open" href={`/coaching/${f.slug}`} target="_blank" rel="noreferrer" data-testid="pe-open"><ExternalLink size={15}/>Open page</a></div>}</div>
  <Field id="pe-slug" label="Page address"><div className="pe-slug"><span className="inst-muted">{window.location.host}/coaching/</span>
   <Input id="pe-slug" value={f.slug} maxLength={40} onChange={e=>set({slug:e.target.value.toLowerCase().replace(/[^a-z0-9-]/g,'')})} data-testid="pe-slug"/></div></Field>
  <Field id="pe-about" label={`About your coaching (${f.about.length}/1500)`}><Textarea id="pe-about" rows={6} maxLength={1500} value={f.about} onChange={e=>set({about:e.target.value})} data-testid="pe-about"/></Field>
  <Highlights value={f.highlights} onChange={v=>set({highlights:v})}/>
  {d.courses.length>0&&<div className="inst-field"><span className="pc-label">Courses to show</span><div className="inst-chips">{d.courses.map(c=>
   <button type="button" key={c.id} aria-pressed={f.course_ids.includes(c.id)} className={'inst-chip'+(f.course_ids.includes(c.id)?' is-on':'')} onClick={()=>toggleCourse(c.id)} data-testid={'pe-course-'+c.id}>{c.name}</button>)}</div></div>}
  <div className="pe-grid">
   <Field id="pe-phone" label="Phone to show (optional)"><Input id="pe-phone" inputMode="tel" maxLength={20} value={f.phone} onChange={e=>set({phone:e.target.value})} data-testid="pe-phone"/></Field>
   <Field id="pe-email" label="Email to show (optional)"><Input id="pe-email" type="email" maxLength={120} value={f.email} onChange={e=>set({email:e.target.value})} data-testid="pe-email"/></Field>
   <Field id="pe-address" label="Address (optional)"><Input id="pe-address" maxLength={240} value={f.address} onChange={e=>set({address:e.target.value})} data-testid="pe-address"/></Field>
   <Field id="pe-timings" label="Office timings (optional)"><Input id="pe-timings" maxLength={120} placeholder="e.g. Mon–Sat, 9 am – 7 pm" value={f.timings} onChange={e=>set({timings:e.target.value})} data-testid="pe-timings"/></Field>
  </div>
  <Button className="btn btn-primary" disabled={busy||f.slug.length<3} onClick={save} data-testid="pe-save">{busy?'Saving…':'Save page'}</Button>
 </div>;
}
