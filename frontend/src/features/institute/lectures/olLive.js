import React,{useCallback,useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {ChevronLeft,ChevronRight,ClipboardCheck,ExternalLink,Link2,MonitorPlay,PlayCircle,Trash2,UsersRound,Video} from 'lucide-react';
import {api,post,put} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';
import {Box} from '../work/giveFields';
import {ClassCard,addDays,dayLabel,istToday,span} from '../timetable/ttParts';
import {JoinButton,clock,syncClock} from './olJoin';
import {LectureForm} from './olDialogs';
import {AttendanceSheet} from '../today/AttendanceSheet';

const SCOPES=[['one','Only this class'],['series','Every class of this weekly class']];
// Where a teacher makes the meeting first (most used first); he copies its link and pastes it here.
const MAKE=[['meet','New Google Meet','https://meet.google.com/new'],['ytlive','Go live on YouTube','https://studio.youtube.com/'],
 ['teams','New Teams meeting','https://teams.microsoft.com/l/meeting/new'],['zoom','New Zoom meeting','https://zoom.us/meeting/schedule']];
const KIND=[[/(^|\.)meet\.google\.com$/,'Google Meet'],[/(^|\.)(youtube\.com|youtu\.be)$/,'YouTube Live'],[/(^|\.)teams\.(microsoft|live)\.com$/,'Microsoft Teams'],
 [/(^|\.)zoom\.us$/,'Zoom'],[/(^|\.)meet\.jit\.si$/,'Jitsi Meet'],[/(^|\.)webex\.com$/,'Webex']];
const kindOf=u=>{try{const h=new URL(/^[a-z]+:\/\//i.test(u)?u:'https://'+u).hostname.toLowerCase();return (KIND.find(([re])=>re.test(h))||[])[1]||null;}catch{return null;}};

function KindLine({url}){
 const u=url.trim(),k=kindOf(u);
 if(u.length<8)return null;
 return k?<p className="ol-info is-ok" data-testid="ol-url-kind"><Video size={14}/>{k} link</p>
  :<p className="ol-info is-bad" data-testid="ol-url-kind">Use a Google Meet, YouTube Live, Microsoft Teams or Zoom link.</p>;
}

function MakeOne(){
 return <div className="ol-make" data-testid="ol-make"><p className="inst-muted inst-small">No link yet? Make the meeting, copy its link, then paste it here.</p>
  <div className="ol-make-row">{MAKE.map(([k,t,href])=><a key={k} className={'ol-make-btn is-'+k} href={href} target="_blank" rel="noopener noreferrer" data-testid={'ol-make-'+k}>
   <ExternalLink size={13} aria-hidden="true"/>{t}</a>)}</div></div>;
}

function DayBar({day,setDay,today}){
 return <div className="tt-weekbar" data-testid="ol-daybar">
  <Button size="icon" variant="outline" onClick={()=>setDay(addDays(day,-7))} aria-label="Earlier 7 days" data-testid="ol-days-prev"><ChevronLeft size={17}/></Button>
  <strong className="tt-week-label" data-testid="ol-days-label">{dayLabel(day)} – {dayLabel(addDays(day,6))}</strong>
  <Button size="icon" variant="outline" onClick={()=>setDay(addDays(day,7))} aria-label="Next 7 days" data-testid="ol-days-next"><ChevronRight size={17}/></Button>
  {day!==today&&<Button variant="ghost" size="sm" onClick={()=>setDay(today)} data-testid="ol-days-today">From today</Button>}
 </div>;
}

function Removing({l,busy,onRemove,onBack}){
 return <div className="ol-remove" data-testid="ol-link-removing"><p>{l.scope==='series'?'This link is for every class of this weekly class.':'Remove the link from this class?'}</p>
  <div className="ol-remove-row">{l.scope==='series'?<>
   <Button variant="outline" disabled={busy} onClick={()=>onRemove('one')} data-testid="ol-link-remove-one">No link for this class</Button>
   <Button variant="outline" disabled={busy} onClick={()=>onRemove('series')} data-testid="ol-link-remove-series">Remove for every class</Button></>
   :<Button variant="outline" disabled={busy} onClick={()=>onRemove('one')} data-testid="ol-link-remove-confirm">Remove link</Button>}
   <Button variant="ghost" disabled={busy} onClick={onBack} data-testid="ol-link-remove-back">Keep it</Button></div></div>;
}

function LinkDialog({iid,c,onClose,onSaved}){
 const l=c.link;
 const [url,setUrl]=useState(l?.url||''),[scope,setScope]=useState(l?.scope||(c.series_id?'series':'one')),[busy,setBusy]=useState(false),[removing,setRemoving]=useState(false);
 async function act(call){setBusy(true);const ok=await run(call,onSaved);setBusy(false);if(ok)onClose();}
 const save=()=>act(()=>put(`/institutes/${iid}/online/classes/${c.id}/link`,{url:url.trim(),scope}));
 const remove=s=>act(()=>post(`/institutes/${iid}/online/classes/${c.id}/link/remove`,{scope:s}));
 return <Dialog open onOpenChange={o=>{if(!o&&!busy)onClose();}}><DialogContent className="wk-dialog" data-testid="ol-link-dialog">
  <DialogHeader><DialogTitle>{l?'Change the online link':'Add an online link'}</DialogTitle>
   <DialogDescription>{c.subject.name} · {c.batch.name}, {dayLabel(c.date)}, {span(c.start,c.end)}</DialogDescription></DialogHeader>
  {!l&&<MakeOne/>}
  <Box label="Class link" id="ol-url" hint="Google Meet, YouTube Live, Microsoft Teams or Zoom (Jitsi and Webex work too). One Meet link can serve every class of the week. Students see Join from 15 minutes before the class.">
   <Input id="ol-url" value={url} maxLength={500} inputMode="url" autoComplete="off" placeholder="e.g. https://meet.google.com/abc-defg-hij" onChange={e=>setUrl(e.target.value)} data-testid="ol-url"/></Box>
  <KindLine url={url}/>
  {c.series_id&&<div className="tt-scopes" role="radiogroup" aria-label="Which classes">{SCOPES.map(([k,t])=><label key={k} className={'tt-scope'+(scope===k?' is-on':'')}>
   <input type="radio" name="ol-scope" value={k} checked={scope===k} onChange={()=>setScope(k)} data-testid={'ol-scope-'+k}/>{t}</label>)}</div>}
  {removing&&<Removing l={l} busy={busy} onRemove={remove} onBack={()=>setRemoving(false)}/>}
  <DialogFooter className="dv-foot">
   {l&&!removing&&<Button variant="ghost" onClick={()=>setRemoving(true)} disabled={busy} data-testid="ol-link-remove"><Trash2 size={15}/>Remove link</Button>}
   <Button variant="outline" onClick={onClose} disabled={busy} data-testid="ol-link-cancel">Cancel</Button>
   <Button className="btn btn-primary" onClick={save} disabled={busy||url.trim().length<6} data-testid="ol-link-save"><Link2 size={15}/>Save link</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function JoinedDialog({iid,c,onClose,onMark}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api(`/institutes/${iid}/online/classes/${c.id}/joined`).then(v=>{setD(v);setError('');}).catch(e=>setError(e.message)),[iid,c.id]);
 useEffect(()=>{load();},[load]);
 const mark=()=>onMark(Object.fromEntries(d.items.map(s=>[s.id,s.joined_at?'present':'absent'])));
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="wk-dialog" data-testid="ol-joined-dialog">
  <DialogHeader><DialogTitle>Who joined online</DialogTitle><DialogDescription>{c.subject.name} · {c.batch.name}, {dayLabel(c.date)}, {span(c.start,c.end)}</DialogDescription></DialogHeader>
  <ErrorBox error={error} retry={load}/>{!d&&!error&&<Loading/>}
  {d&&<><p className="ol-count" data-testid="ol-joined-count"><b>{d.joined}</b> of {d.students} students tapped Join.</p>
   <ul className="ol-roster" data-testid="ol-joined-list">{d.items.map(s=><li key={s.id} data-testid={'ol-joined-'+s.id}><span>{s.name}</span>
    {s.joined_at?<small className="is-yes">Joined {clock(s.joined_at)}</small>:<small className="inst-muted">Not joined</small>}</li>)}</ul></>}
  <DialogFooter className="dv-foot">
   {d?.items.length>0&&<Button className="btn btn-primary" onClick={mark} data-testid="ol-joined-attendance"><ClipboardCheck size={15}/>Mark attendance from Join</Button>}
   <Button variant="outline" onClick={onClose} data-testid="ol-joined-close">Close</Button></DialogFooter>
 </DialogContent></Dialog>;
}

function StaffSide({c,onEdit,onWho,onRec}){
 const l=c.link;
 return <>{l?<span className="ol-chip" data-testid={'ol-link-'+c.id}><Video size={13} aria-hidden="true"/>{l.label}{l.scope==='series'?' · weekly':''}</span>
  :<span className="inst-muted inst-small" data-testid={'ol-nolink-'+c.id}>{c.link_off?'No link for this class (weekly link off)':'No online link'}</span>}
  {l&&<a href={l.url} target="_blank" rel="noopener noreferrer" className="ol-url" data-testid={'ol-open-'+c.id}><ExternalLink size={13}/>Open link</a>}
  {c.can_link&&!c.over&&<Button size="sm" variant="outline" onClick={()=>onEdit(c)} data-testid={'ol-edit-'+c.id}><Link2 size={14}/>{l?'Change link':'Add link'}</Button>}
  {c.can_link&&l&&c.begun&&<Button size="sm" variant="ghost" onClick={()=>onWho(c)} data-testid={'ol-joined-open-'+c.id}><UsersRound size={14}/>{c.joined} joined</Button>}
  {c.can_link&&c.begun&&(l?.inline&&!c.recordings.length
   ?<Button size="sm" variant="ghost" onClick={()=>onRec(c,l.url)} data-testid={'ol-keeplive-'+c.id}><MonitorPlay size={14}/>Keep the live as a lecture</Button>
   :<Button size="sm" variant="ghost" onClick={()=>onRec(c)} data-testid={'ol-addrec-'+c.id}><MonitorPlay size={14}/>Add recording</Button>)}</>;
}

function ClassLine({iid,c,staff,onEdit,onWho,onRec}){
 return <li className="ol-class" data-testid={'ol-class-'+c.id}>
  <ClassCard c={c}/>
  <div className="ol-class-side">
   {staff?<StaffSide c={c} onEdit={onEdit} onWho={onWho} onRec={onRec}/>
    :c.link?<JoinButton iid={iid} cid={c.id} link={c.link} title={`${c.subject.name} · ${c.batch.name}`} testId={'ol-join-'+c.id}/>:<span className="inst-muted inst-small" data-testid={'ol-inclass-'+c.id}>In the classroom</span>}
   {c.recordings.map(r=><Link key={r.id} to={`?view=recordings&lecture=${r.id}`} className="ol-rec" data-testid={'ol-rec-'+r.id}><PlayCircle size={14}/>{r.title}</Link>)}
  </div></li>;
}

function byDay(items){
 const out=new Map();
 for(const c of items){if(!out.has(c.date))out.set(c.date,[]);out.get(c.date).push(c);}
 return [...out.entries()];
}

export function LiveClasses({inst}){
 const today=istToday();
 const [day,setDay]=useState(today),[data,setData]=useState(null),[error,setError]=useState('');
 const [edit,setEdit]=useState(null),[who,setWho]=useState(null),[rec,setRec]=useState(null),[sheet,setSheet]=useState(null);
 const load=useCallback(()=>api(`/institutes/${inst.id}/online/classes?day=${day}`).then(v=>{syncClock(v.server_now);setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id,day]);
 useEffect(()=>{load();},[load]);
 const staff=inst.role!=='student';
 return <>
  <p className="inst-muted inst-small dv-rules">{staff?'Add a Google Meet, YouTube Live, Teams or Zoom link to a class, once or for the whole weekly class. Its students see Join from 15 minutes before the class until it ends.'
   :'Your classes for the next 7 days. Join opens 15 minutes before an online class starts.'}</p>
  <DayBar day={day} setDay={setDay} today={today}/>
  <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
  {data&&!data.items.length&&<p className="inst-muted dv-empty" data-testid="ol-classes-empty">{inst.role==='teacher'?'You have no classes in these 7 days.':'No classes in these 7 days.'}</p>}
  {data&&byDay(data.items).map(([d,items])=><section key={d} className="ol-day" data-testid={'ol-day-'+d}>
   <h3>{dayLabel(d)}{d===data.today&&<span className="inst-chip">Today</span>}</h3>
   <ul className="ol-classes">{items.map(c=><ClassLine key={c.id} iid={inst.id} c={c} staff={staff} onEdit={setEdit} onWho={setWho} onRec={(x,url)=>setRec({c:x,url})}/>)}</ul></section>)}
  {edit&&<LinkDialog iid={inst.id} c={edit} onClose={()=>setEdit(null)} onSaved={load}/>}
  {who&&<JoinedDialog iid={inst.id} c={who} onClose={()=>setWho(null)} onMark={prefill=>{setSheet({c:who,prefill});setWho(null);}}/>}
  {sheet&&<AttendanceSheet iid={inst.id} classId={sheet.c.id} prefill={sheet.prefill} onClose={()=>setSheet(null)} onSaved={load}
   hint="Filled from online Join: joined are present, the rest absent. Change anyone who came to the classroom, then save."/>}
  {rec&&<LectureForm iid={inst.id} role={inst.role} cls={rec.c} url={rec.url} onClose={()=>setRec(null)} onSaved={load}/>}
 </>;
}
