import React,{useEffect,useState} from 'react';
import {ExternalLink,PlayCircle,Video} from 'lucide-react';
import {toast} from 'sonner';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';

export const clock=t=>new Date(t*1000).toLocaleTimeString('en-IN',{timeZone:'Asia/Kolkata',hour:'numeric',minute:'2-digit',hour12:true});

// Join opens by the server's clock, not the phone's: lists carry server_now and set the offset.
let skew=0;
export const syncClock=t=>{if(t)skew=t-Date.now()/1000;};
const nowS=()=>Date.now()/1000+skew;

// The tab opens inside the tap (so phones do not block it); the link itself is asked for only now, and the server checks the time.
export async function joinClass(iid,cid){
 const w=window.open('about:blank','_blank');
 try{
  const r=await post(`/institutes/${iid}/online/classes/${cid}/join`);
  if(w){w.opener=null;w.location.href=r.url;}else window.location.assign(r.url);
  return true;
 }catch(e){w?.close();toast.error(e.message);return false;}
}

function useWakeAt(at){
 const [,tick]=useState(0);
 useEffect(()=>{
  const ms=(at-nowS())*1000;
  if(ms<=0||ms>6*3600e3)return undefined;
  const t=setTimeout(()=>tick(x=>x+1),ms+500);
  return ()=>clearTimeout(t);
 },[at]);
}

// A YouTube Live plays right here (the server builds the player address from the video's id); the chat stays on YouTube.
function LiveWatch({title,r,onClose}){
 return <Dialog open onOpenChange={o=>{if(!o)onClose();}}><DialogContent className="wk-dialog ol-player op-wide" data-testid="ol-live-watch">
  <DialogHeader><DialogTitle>{title}</DialogTitle><DialogDescription>Live on YouTube</DialogDescription></DialogHeader>
  <div className="ol-frame"><iframe src={r.embed} title={title} allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowFullScreen referrerPolicy="strict-origin-when-cross-origin"
   sandbox="allow-scripts allow-same-origin allow-presentation allow-popups allow-popups-to-escape-sandbox" data-testid="ol-live-frame"/></div>
  <div className="op-foot"><a className="ol-url" href={r.url} target="_blank" rel="noopener noreferrer" data-testid="ol-live-source"><ExternalLink size={14}/>Open on YouTube (live chat)</a>
   <Button variant="ghost" onClick={onClose} data-testid="ol-live-close">Close</Button></div>
 </DialogContent></Dialog>;
}

export function JoinButton({iid,cid,link,testId,title}){
 useWakeAt(link.opens_at);useWakeAt(link.closes_at);
 const [busy,setBusy]=useState(false),[watch,setWatch]=useState(null);
 const t=nowS();
 if(t>link.closes_at)return <span className="ol-join-note" data-testid={testId+'-over'}>Class over</span>;
 if(t<link.opens_at)return <span className="ol-join-note" data-testid={testId+'-later'}><Video size={14} aria-hidden="true"/>Join opens {clock(link.opens_at)}</span>;
 async function go(){
  setBusy(true);
  if(!link.inline)await joinClass(iid,cid);
  else{try{const r=await post(`/institutes/${iid}/online/classes/${cid}/join`);if(r.embed)setWatch(r);else window.open(r.url,'_blank','noopener');}catch(e){toast.error(e.message);}}
  setBusy(false);
 }
 return <><Button className="btn btn-primary ol-join" disabled={busy} onClick={go} data-testid={testId}>
  {link.inline?<><PlayCircle size={15} aria-hidden="true"/>Watch live here</>:<><Video size={15} aria-hidden="true"/>Join on {link.label}</>}</Button>
  {watch&&<LiveWatch title={title||'Live class'} r={watch} onClose={()=>setWatch(null)}/>}</>;
}
