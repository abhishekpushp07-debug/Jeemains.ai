import React,{useEffect,useState} from 'react';
import {Video} from 'lucide-react';
import {toast} from 'sonner';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';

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

export function JoinButton({iid,cid,link,testId}){
 useWakeAt(link.opens_at);useWakeAt(link.closes_at);
 const [busy,setBusy]=useState(false);
 const t=nowS();
 if(t>link.closes_at)return <span className="ol-join-note" data-testid={testId+'-over'}>Class over</span>;
 if(t<link.opens_at)return <span className="ol-join-note" data-testid={testId+'-later'}><Video size={14} aria-hidden="true"/>Join opens {clock(link.opens_at)}</span>;
 return <Button className="btn btn-primary ol-join" disabled={busy} onClick={async()=>{setBusy(true);await joinClass(iid,cid);setBusy(false);}} data-testid={testId}>
  <Video size={15} aria-hidden="true"/>Join on {link.label}</Button>;
}
