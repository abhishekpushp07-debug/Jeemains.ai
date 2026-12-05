// Confirm and SourceImage, moved out of Shared.js unchanged: only lazy screens use them, so their Dialog and image viewer stay off
// the first JS file every visitor downloads (speed plan, 5 Dec).
import React, { useEffect, useRef, useState } from "react";
import { Loader2, ZoomIn } from "lucide-react";
import { SourceDetailViewer } from './SourceDetailViewer';
import { useAuth } from "../lib/auth";
import { acquireSourceAsset } from '../lib/privateResources';
import { Dialog, DialogContent, DialogTitle, DialogDescription } from "./ui/dialog";
import { Button } from './ui/button';
import { Skeleton } from './ui/skeleton';
import { ErrorBox } from './Shared';

export function Confirm({
  open,
  onClose,
  title,
  children,
  onConfirm,
  button = "Confirm",
  busy = false,
}) {
  return (
    <Dialog open={open} onOpenChange={(v) => !v && onClose()}>
      <DialogContent className="tejas-dialog">
        <DialogTitle>{title}</DialogTitle>
        <DialogDescription asChild>
          <div className="dialog-description">{children}</div>
        </DialogDescription>
        <div className="button-row">
          <Button
            variant="outline"
            className="btn btn-secondary"
            data-testid="confirm-cancel"
            onClick={onClose}
          >
            Go back
          </Button>
          <Button
            className="btn btn-primary"
            data-testid="confirm-accept"
            disabled={busy}
            onClick={onConfirm}
          >
            {busy ? <Loader2 size={17} className="spin" /> : null}
            {button}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
export function SourceImage({ path, alt = 'Source region', onError, onLoad, readable = false, testId = 'source' }) {
  const {user}=useAuth();
  const node=useRef(null),callbacks=useRef({onError,onLoad});callbacks.current={onError,onLoad};
  const [failed,setFailed]=useState(false),[v,setV]=useState(0),[zoom,setZoom]=useState(false),[src,setSrc]=useState(null),[visible,setVisible]=useState(readable);
  useEffect(()=>{
    if(readable){setVisible(true);return;}
    const observer=new IntersectionObserver(list=>{if(list.some(entry=>entry.isIntersecting)){setVisible(true);observer.disconnect();}},{rootMargin:'200px'});
    if(node.current)observer.observe(node.current);return()=>observer.disconnect();
  },[readable,path]);
  useEffect(()=>{
    setSrc(null);setFailed(false);setZoom(false);
    if(!visible||!user?.id)return;
    let stopped=false,asset;
    acquireSourceAsset(path,{reload:v>0}).then(value=>{asset=value;if(stopped)value.release();else setSrc(value.url);}).catch(error=>{if(!stopped&&error.name!=='AbortError'){setFailed(true);callbacks.current.onError?.();}});
    return()=>{stopped=true;asset?.release();};
  },[path,user?.id,visible,v]);
  function imageFailed(){setFailed(true);callbacks.current.onError?.();}
  return <div className="source-image" ref={node}>
    {failed?<ErrorBox error="This source image did not load. Do not guess missing content." retry={()=>setV(n=>n+1)}/>:!src?<Skeleton className="h-32 w-full" data-testid={testId+'-loading'}/>:readable?
      <SourceDetailViewer key={path} inline testId={testId} src={src} alt={alt} onExpand={()=>setZoom(true)} onLoad={()=>callbacks.current.onLoad?.()} onError={imageFailed}/>:
      <Button className="image-button" data-testid={testId+'-zoom'} aria-label="Enlarge source image" onClick={()=>setZoom(true)}><img src={src} alt={alt} loading="lazy" onLoad={()=>callbacks.current.onLoad?.()} onError={imageFailed}/><span><ZoomIn size={14}/> Enlarge</span></Button>}
    <Dialog open={zoom} onOpenChange={setZoom}><DialogContent className="image-dialog"><DialogTitle>Source detail</DialogTitle><DialogDescription>Zoom in and drag to read the original notation. No formula transcription is substituted.</DialogDescription>{src&&<SourceDetailViewer src={src} alt={alt}/>}</DialogContent></Dialog>
  </div>;
}
