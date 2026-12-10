import React,{useCallback,useEffect,useState} from 'react';
import {AlertTriangle,CheckCircle2,ExternalLink,Pencil,Save,Trash2} from 'lucide-react';
import {api,patch,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Textarea} from '../../../components/ui/textarea';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {BatchPicks,run} from '../people/peopleParts';
import {useBatchesFor} from '../drive/driveDialogs';
import {Box} from '../work/giveFields';
import {Pick,dayLabel,span} from '../timetable/ttParts';

export const dateOf=t=>new Date(t*1000).toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric'});
const ALLOW='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen';

// The player address comes from the server (built from the video's id), never from what was pasted.
export function Frame({v,title}){
 if(!v.embed)return <a className="btn btn-primary ol-open" href={v.url} target="_blank" rel="noopener noreferrer" data-testid="ol-open-video"><ExternalLink size={15}/>Open the {v.label}</a>;
 return <div className="ol-frame"><iframe src={v.embed} title={title} loading="lazy" allow={ALLOW} allowFullScreen referrerPolicy="strict-origin-when-cross-origin"
  sandbox="allow-scripts allow-same-origin allow-presentation allow-popups allow-popups-to-escape-sandbox" data-testid="ol-frame"/></div>;
}

export function Meta({r}){
 return <p className="inst-muted inst-small ol-meta">{[r.subject?.name,r.chapter].filter(Boolean).join(' · ')}{r.subject||r.chapter?' · ':''}{r.by.name}, {dateOf(r.created_at)}
  {r.class&&<> · recording of the class on {dayLabel(r.class.date)}, {span(r.class.start,r.class.end)}</>}</p>;
}

function Roster({rows}){
 return <ul className="ol-roster" data-testid="ol-detail-students">{rows.map(s=><li key={s.id} data-testid={'ol-student-'+s.id}><span>{s.name}</span>
  {s.watched_at?<small className="is-yes">Watched {dateOf(s.watched_at)}</small>:s.opened_at?<small>Opened {dateOf(s.opened_at)}</small>:<small className="inst-muted">Not opened</small>}</li>)}</ul>;
}

export function LectureDetail({iid,id,role,onClose,onChanged}){
 const [d,setD]=useState(null),[error,setError]=useState(''),[edit,setEdit]=useState(false),[ask,setAsk]=useState(false),[busy,setBusy]=useState(false);
 const load=useCallback(()=>api(`/institutes/${iid}/online/lectures/${id}`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,id]);
 useEffect(()=>{load();},[load]);
 async function remove(){setBusy(true);const ok=await run(()=>post(`/institutes/${iid}/online/lectures/${id}/remove`),onChanged);setBusy(false);if(ok)onClose();}
 if(edit&&d)return <LectureForm iid={iid} role={role} item={d.item} onClose={()=>setEdit(false)} onSaved={()=>{load();onChanged();}}/>;
 const r=d?.item;
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog ol-player" data-testid="ol-detail">
  <DialogHeader><DialogTitle data-testid="ol-detail-title">{r?.title||'Lecture'}</DialogTitle><DialogDescription>{r?`${r.video.label} · ${r.batches.join(', ')}`:''}</DialogDescription></DialogHeader>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {r&&<><Frame v={r.video} title={r.title}/><Meta r={r}/>{r.note&&<p className="wk-note">{r.note}</p>}
   <p className="ol-count" data-testid="ol-detail-stats"><b>{r.stats.watched}</b> of {r.stats.students} watched · {r.stats.opened} opened</p>
   <Roster rows={d.students}/>
   {ask&&<div className="ol-remove" data-testid="ol-detail-removing"><p>Remove "{r.title}"? Students stop seeing it.</p><div className="ol-remove-row">
    <Button variant="outline" disabled={busy} onClick={remove} data-testid="ol-detail-remove-confirm">Remove</Button>
    <Button variant="ghost" disabled={busy} onClick={()=>setAsk(false)} data-testid="ol-detail-remove-back">Keep it</Button></div></div>}</>}
  <DialogFooter className="dv-foot">
   {r?.can_edit&&!ask&&<Button variant="ghost" onClick={()=>setAsk(true)} disabled={busy} data-testid="ol-detail-remove"><Trash2 size={15}/>Remove</Button>}
   {r?.can_edit&&<Button variant="outline" onClick={()=>setEdit(true)} disabled={busy} data-testid="ol-detail-edit"><Pencil size={15}/>Edit</Button>}
   <Button variant="outline" onClick={onClose} disabled={busy} data-testid="ol-detail-close">Close</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function useSubjects(iid){
 const [list,setList]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/setup`).then(s=>setList((s.subjects||[]).filter(x=>x.status==='active'))).catch(()=>setList([]));},[iid]);
 return list;
}

// Chapter names already used in this subject, offered while typing so one chapter is never split by a different spelling.
function useChapters(iid,subject){
 const [list,setList]=useState([]);
 useEffect(()=>{
  if(!subject||subject==='none'){setList([]);return;}
  api(`/institutes/${iid}/online/course?subject=${subject}`).then(v=>setList(v.subject===subject?v.chapters.filter(c=>c.key).map(c=>c.name):[])).catch(()=>setList([]));
 },[iid,subject]);
 return list;
}

// A pasted link, checked as it is typed: which service, its own title, and a warning when students could not play it.
function useVideoInfo(iid,url){
 const [info,setInfo]=useState(null);
 useEffect(()=>{
  const u=url.trim();
  if(u.length<10){setInfo(null);return undefined;}
  let live=true;
  const t=setTimeout(()=>{api(`/institutes/${iid}/online/video-info?url=${encodeURIComponent(u)}`).then(v=>{if(live)setInfo(v);}).catch(e=>{if(live)setInfo({error:e.message});});},500);
  return ()=>{live=false;clearTimeout(t);};
 },[iid,url]);
 return info;
}

function InfoLine({info}){
 if(!info)return null;
 if(info.error)return <p className="ol-info is-bad" data-testid="ol-form-info"><AlertTriangle size={14}/>{info.error}</p>;
 if(info.blocked)return <p className="ol-info is-bad" data-testid="ol-form-info"><AlertTriangle size={14}/>Students cannot play this video: it is private, removed or not allowed on other sites. On {info.label}, set it to Unlisted (or Public).</p>;
 return <p className="ol-info is-ok" data-testid="ol-form-info"><CheckCircle2 size={14}/>{info.label}{info.title?` · ${info.title}`:''}</p>;
}

function start(item,cls,preset,url){
 if(item)return {title:item.title,url:item.video.url,batch_ids:item.batch_ids,subject:item.subject?.id||'none',chapter:item.chapter,note:item.note};
 return {title:cls?`${cls.subject.name} class, ${dayLabel(cls.date)}`:'',url:url||'',batch_ids:[],subject:cls?.subject.id||preset?.subject||'none',chapter:cls?.topic||preset?.chapter||'',note:''};
}

function payload(f,item,cls){
 const b={title:f.title.trim(),chapter:f.chapter.trim(),note:f.note.trim()};
 const same=(a,z)=>a.length===z.length&&a.every(x=>z.includes(x));
 if(!item||f.url.trim()!==item.video.url)b.url=f.url.trim();
 if(!cls&&!(item&&same(f.batch_ids,item.batch_ids)))b.batch_ids=f.batch_ids;
 if(!cls&&!item?.class){if(f.subject!=='none')b.subject_id=f.subject;else if(item)b.no_subject=true;}
 if(cls)b.class_id=cls.id;
 return b;
}

// Add or edit a recorded lecture. From a class ("Add recording") the class's batch and subject come with it; from a chapter, its subject and chapter.
export function LectureForm({iid,role,item,cls,preset,url,onClose,onSaved}){
 const batches=useBatchesFor(iid,role),subjects=useSubjects(iid);
 const [f,setF]=useState(()=>start(item,cls,preset,url)),[busy,setBusy]=useState(false),[auto,setAuto]=useState(!item&&!cls);
 const info=useVideoInfo(iid,item&&f.url===item.video.url?'':f.url);
 const chapters=useChapters(iid,cls?null:f.subject);
 const set=v=>setF(p=>({...p,...v}));
 useEffect(()=>{if(auto&&info?.title)setF(p=>({...p,title:info.title}));},[auto,info]);
 const ready=f.title.trim().length>=2&&f.url.trim().length>=6&&(cls||f.batch_ids.length);
 async function go(){
  setBusy(true);
  const b=payload(f,item,cls);
  const ok=await run(()=>item?patch(`/institutes/${iid}/online/lectures/${item.id}`,b):post(`/institutes/${iid}/online/lectures`,b),onSaved);
  setBusy(false);if(ok)onClose();
 }
 const fixed=cls||item?.class;
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="ol-form">
  <DialogHeader><DialogTitle>{item?'Edit lecture':cls?'Add the recording':'Add a recorded lecture'}</DialogTitle>
   <DialogDescription>{cls?`${cls.subject.name} · ${cls.batch.name}, ${dayLabel(cls.date)}, ${span(cls.start,cls.end)}`:'Paste a YouTube link (Unlisted is best). Vimeo, Google Drive and Zoom recordings work too.'}</DialogDescription></DialogHeader>
  <Box label="Video link" id="ol-video" hint="YouTube: upload as Unlisted, then Share › Copy link. Google Drive: share as Anyone with the link.">
   <Input id="ol-video" value={f.url} maxLength={500} inputMode="url" autoComplete="off" placeholder="e.g. https://youtu.be/…" onChange={e=>set({url:e.target.value})} data-testid="ol-form-url"/></Box>
  <InfoLine info={info}/>
  <Box label="Title" id="ol-title"><Input id="ol-title" value={f.title} maxLength={120} onChange={e=>{setAuto(false);set({title:e.target.value});}} placeholder="e.g. Rotational motion, part 2" data-testid="ol-form-title"/></Box>
  {!cls&&<Box label="Batches">{batches?<BatchPicks batches={batches} value={f.batch_ids} onChange={v=>set({batch_ids:v})} testId="ol-form-batch"/>:<Loading/>}</Box>}
  <div className="wk-grid">
   {fixed?<Box label="Subject" id="ol-subject-fixed"><Input id="ol-subject-fixed" value={fixed.subject?.name||item?.subject?.name||'No subject'} disabled data-testid="ol-form-subject-fixed"/></Box>
   :<Pick label="Subject" value={f.subject} onChange={v=>set({subject:v})} items={(subjects||[]).map(s=>({id:s.id,label:s.name}))} none="No subject" testId="ol-form-subject"/>}
   <Box label="Chapter" id="ol-chapter" hint="Lectures with the same chapter play one after another."><Input id="ol-chapter" value={f.chapter} maxLength={80} list="ol-chapter-names" autoComplete="off"
    placeholder="e.g. Rotational motion" onChange={e=>set({chapter:e.target.value})} data-testid="ol-form-chapter"/>
    <datalist id="ol-chapter-names">{chapters.map(c=><option key={c} value={c}/>)}</datalist></Box>
  </div>
  <Box label="Note for students (optional)" id="ol-note"><Textarea id="ol-note" rows={2} maxLength={500} value={f.note} onChange={e=>set({note:e.target.value})} data-testid="ol-form-note"/></Box>
  <DialogFooter className="dv-foot"><Button variant="outline" onClick={onClose} disabled={busy} data-testid="ol-form-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={go} disabled={!ready||busy} data-testid="ol-form-save"><Save size={15}/>{item?'Save':'Add lecture'}</Button></DialogFooter>
 </DialogContent></Dialog>;
}
