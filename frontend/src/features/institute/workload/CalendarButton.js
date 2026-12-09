import React,{useEffect,useState} from 'react';
import {CalendarDays,Copy,Download,Link2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile,post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Dialog,DialogContent,DialogDescription,DialogHeader,DialogTitle} from '../../../components/ui/dialog';

const BASE=process.env.REACT_APP_BACKEND_URL;

function Scope({value,onChange}){
 return <div className="inst-chips" role="radiogroup" aria-label="Which classes">{[['mine','My classes'],['all','All classes']].map(([k,l])=>
  <button type="button" key={k} role="radio" aria-checked={value===k} className={'inst-chip'+(value===k?' is-on':'')} onClick={()=>onChange(k)} data-testid={'cal-scope-'+k}>{l}</button>)}</div>;
}

function LinkBox({url}){
 return <div className="cal-link" data-testid="cal-link"><Input readOnly value={url} onFocus={e=>e.target.select()} aria-label="Calendar link" data-testid="cal-link-url"/>
  <Button size="sm" variant="outline" onClick={async()=>{try{await navigator.clipboard.writeText(url);toast.success('Link copied.');}catch{toast.error('Could not copy. Select the link and copy it yourself.');}}} data-testid="cal-copy"><Copy size={15}/>Copy</Button>
  <p className="inst-muted inst-small">Copy it now: for your safety it is shown only once. Google Calendar: Other calendars, +, From URL. iPhone: <a href={url.replace(/^https?:/,'webcal:')} data-testid="cal-webcal">tap to subscribe</a>.</p></div>;
}

// Classes into the phone's calendar: a one-time file, or a private link the calendar refreshes by itself.
export function CalendarButton({inst}){
 const [open,setOpen]=useState(false),[state,setState]=useState(null),[scope,setScope]=useState(['counsellor','front_desk'].includes(inst.role)?'all':'mine'),[url,setUrl]=useState(''),[busy,setBusy]=useState('');
 useEffect(()=>{if(open){setUrl('');api(`/institutes/${inst.id}/calendar`).then(setState).catch(e=>toast.error(e.message));}},[open,inst.id]);
 async function file(){setBusy('file');try{await downloadFile(`/institutes/${inst.id}/calendar/file.ics?scope=${scope}`,`${inst.name} classes.ics`);}catch(e){toast.error(e.message);}setBusy('');}
 async function make(){setBusy('link');try{const r=await post(`/institutes/${inst.id}/calendar/link`,{scope});setUrl(BASE+r.path);setState(s=>({...s,link:{scope:r.scope}}));toast.success(r.message);}catch(e){toast.error(e.message);}setBusy('');}
 async function stop(){setBusy('stop');try{const r=await post(`/institutes/${inst.id}/calendar/stop`,{});setUrl('');setState(s=>({...s,link:null}));toast.success(r.message);}catch(e){toast.error(e.message);}setBusy('');}
 return <>
  <Button variant="outline" onClick={()=>setOpen(true)} data-testid="cal-open"><CalendarDays size={16}/>Calendar</Button>
  <Dialog open={open} onOpenChange={setOpen}><DialogContent data-testid="cal-dialog"><DialogHeader><DialogTitle>Classes in your calendar</DialogTitle>
   <DialogDescription>From two weeks back to three months ahead, with holidays. {inst.role==='student'?'Your batches\' classes.':scope==='all'?'All classes in the coaching.':'The classes you teach.'}</DialogDescription></DialogHeader>
   {state?.can_all&&<Scope value={scope} onChange={setScope}/>}
   <Button variant="outline" disabled={!!busy} onClick={file} data-testid="cal-file"><Download size={15}/>{busy==='file'?'Making…':'Download a calendar file (.ics)'}</Button>
   <Button className="btn btn-primary" disabled={!!busy||!state} onClick={make} data-testid="cal-make"><Link2 size={15}/>{state?.link?'Make a new private link (old one stops)':'Make a private subscribe link'}</Button>
   {url&&<LinkBox url={url}/>}
   {state?.link&&!url&&<p className="inst-muted inst-small" data-testid="cal-has-link">You have a link ({state.link.scope==='all'?'all classes':'my classes'}) working now.</p>}
   {state?.link&&<Button variant="ghost" disabled={!!busy} onClick={stop} data-testid="cal-stop">Stop my link</Button>}
  </DialogContent></Dialog>
 </>;
}
