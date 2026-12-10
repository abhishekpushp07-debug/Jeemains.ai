import React,{useCallback,useEffect,useRef,useState} from 'react';
import {CheckCircle2,ChevronLeft,ChevronRight,ExternalLink,ListVideo,PlayCircle} from 'lucide-react';
import {api,post} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';
import {run} from '../people/peopleParts';
import {Frame,Meta} from './olDialogs';
import {YTFrame,clockOf,ytId} from './olYT';

const SEND_EVERY=60;   // seconds between progress saves while playing (pause, end and close save at once)
const UP_NEXT=6;

const resumeAt=m=>!m||m.watched_at||!m.at||(m.length&&m.at>m.length-15)?0:m.at;

function Playlist({list,current,onGo}){
 return <aside className="op-list" data-testid="ol-player-list">
  <p className="op-list-head"><ListVideo size={15} aria-hidden="true"/>{list.chapter.name} · {list.items.length} lectures</p>
  <ol>{list.items.map((x,n)=><li key={x.id}><button type="button" className={'op-item'+(x.id===current?' is-now':'')} aria-current={x.id===current?'true':undefined}
   onClick={()=>onGo(x.id)} data-testid={'ol-pl-'+x.id}>
   <span className={'op-n'+(x.mine?.watched_at?' is-done':'')}>{x.mine?.watched_at?<CheckCircle2 size={15} aria-label="Watched"/>:n+1}</span>
   <span className="op-t">{x.title}</span>{!x.mine?.watched_at&&resumeAt(x.mine)>0&&<small>{clockOf(x.mine.at)}</small>}</button></li>)}</ol></aside>;
}

function UpNext({next,onNow,onStay}){
 return <div className="op-next" role="status" data-testid="ol-upnext"><small>Up next in {next.left} s</small><strong>{next.title}</strong>
  <span className="op-next-row"><Button className="btn btn-primary" onClick={onNow} data-testid="ol-upnext-now"><PlayCircle size={15}/>Play now</Button>
   <Button variant="outline" onClick={onStay} data-testid="ol-upnext-stay">Stay here</Button></span></div>;
}

function usePlaylist(iid,r){
 const [list,setList]=useState(null);
 const at=r?`${r.subject?.id||'none'}\n${r.chapter||''}`:'';
 useEffect(()=>{
  if(!at)return;
  const [subject,chapter]=at.split('\n');
  api(`/institutes/${iid}/online/course/chapter?${new URLSearchParams({subject,chapter})}`).then(setList).catch(()=>setList(null));
 },[iid,at]);
 return [list,setList];
}

// A student's player: the chapter's lectures as a playlist, Previous / Next, YouTube resumes and counts as watched at 90%, then offers the next one.
export function Player({iid,id,onGo,onClose,onChanged}){
 const [r,setR]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[next,setNext]=useState(null);
 const [list,setList]=usePlaylist(iid,r);
 const sent=useRef(0),done=useRef(false),told=useRef(false),later=useRef({onGo,onChanged});
 later.current={onGo,onChanged};
 useEffect(()=>{api(`/institutes/${iid}/online/lectures/${id}`).then(v=>{done.current=!!v.item.mine.watched_at;setR(v.item);}).catch(e=>setError(e.message));},[iid,id]);
 useEffect(()=>{
  if(!r||told.current)return;
  told.current=true;
  post(`/institutes/${iid}/online/lectures/${id}/opened`).then(()=>later.current.onChanged()).catch(()=>{});
 },[r,iid,id]);
 const mineIs=useCallback(watched_at=>{
  setR(o=>o&&{...o,mine:{...o.mine,watched_at}});
  setList(l=>l&&{...l,items:l.items.map(x=>x.id===id?{...x,mine:{...x.mine,watched_at}}:x)});
  later.current.onChanged();
 },[id,setList]);
 const onTime=useCallback((at,length,why)=>{
  const t=Date.now()/1000;
  if((why==='tick'&&t-sent.current<SEND_EVERY)||(at<5&&why!=='end'))return;
  sent.current=t;
  post(`/institutes/${iid}/online/lectures/${id}/progress`,{at:why==='end'?length:at,length}).then(x=>{
   if(x.watched_at&&!done.current){done.current=true;mineIs(x.watched_at);}}).catch(()=>{});
 },[iid,id,mineIs]);
 const items=list?.items||[];
 const i=items.findIndex(x=>x.id===id);
 const prev=i>0?items[i-1]:null,after=i>=0&&i<items.length-1?items[i+1]:null;
 const onEnd=useCallback(()=>{if(after)setNext({id:after.id,title:after.title,left:UP_NEXT});},[after]);
 useEffect(()=>{
  if(!next)return undefined;
  if(next.left<=0){later.current.onGo(next.id);return undefined;}
  const t=setTimeout(()=>setNext(n=>n&&{...n,left:n.left-1}),1000);
  return ()=>clearTimeout(t);
 },[next]);
 async function mark(){
  setBusy(true);
  const want=!r.mine.watched_at;
  await run(()=>post(`/institutes/${iid}/online/lectures/${id}/watched`,{watched:want}).then(x=>{done.current=want;mineIs(x.watched_at);return x;}));
  setBusy(false);
 }
 const vid=r?.video.kind==='youtube'?ytId(r.video.url):null;
 const plain=r?<Frame v={r.video} title={r.title}/>:null;
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="wk-dialog ol-player op-wide" data-testid="ol-player">
  <DialogHeader><DialogTitle data-testid="ol-player-title">{r?.title||'Lecture'}</DialogTitle>
   <DialogDescription data-testid="ol-player-where">{r?[r.subject?.name,r.chapter].filter(Boolean).join(' · ')||r.video.label:''}{i>=0&&items.length>1?` · Lecture ${i+1} of ${items.length}`:''}</DialogDescription></DialogHeader>
  <ErrorBox error={error}/>{!r&&!error&&<Loading/>}
  {r&&<div className={'op-grid'+(items.length>1?' has-list':'')}>
   <div className="op-main">
    <div className="op-stage">{vid?<YTFrame vid={vid} start={resumeAt(r.mine)} title={r.title} onTime={onTime} onEnd={onEnd} fallback={plain}/>:plain}
     {next&&<UpNext next={next} onNow={()=>onGo(next.id)} onStay={()=>setNext(null)}/>}</div>
    <div className="op-bar">
     <Button variant="outline" disabled={!prev} onClick={()=>onGo(prev.id)} data-testid="ol-player-prev"><ChevronLeft size={15}/>Previous</Button>
     <Button className={(r.mine.watched_at?'':'btn btn-primary ')+'op-mark'} variant={r.mine.watched_at?'outline':'default'} disabled={busy} onClick={mark} data-testid="ol-player-watched">
      <CheckCircle2 size={15}/>{r.mine.watched_at?'Watched (undo)':'Mark as watched'}</Button>
     <Button variant="outline" disabled={!after} onClick={()=>onGo(after.id)} data-testid="ol-player-next">Next<ChevronRight size={15}/></Button>
    </div>
    {vid&&!r.mine.watched_at&&<p className="inst-muted inst-small">It counts as watched by itself once you have seen 90% of it.</p>}
    <Meta r={r}/>{r.note&&<p className="wk-note" data-testid="ol-player-note">{r.note}</p>}
    {r.video.kind==='drive'&&<p className="inst-muted inst-small">If the video does not play, ask your teacher to share it as "Anyone with the link".</p>}
    <div className="op-foot">{r.video.embed&&<a className="ol-url" href={r.video.url} target="_blank" rel="noopener noreferrer" data-testid="ol-player-source"><ExternalLink size={14}/>Open on {r.video.label}</a>}
     <Button variant="ghost" onClick={onClose} data-testid="ol-player-close">Close</Button></div>
   </div>
   {items.length>1&&<Playlist list={list} current={id} onGo={onGo}/>}
  </div>}
 </DialogContent></Dialog>;
}
