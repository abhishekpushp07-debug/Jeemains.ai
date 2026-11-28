import React,{useEffect,useState} from 'react';
import {api,put} from '../../lib/api';
import {jlConsent} from '../../lib/track';
import {Switch} from '../ui/switch';
import {InviteFriends} from './InviteFriends';
import './profile-settings.css';

const CHANNELS=[['whatsapp','WhatsApp'],['sms','SMS'],['call','Calls'],['email','Email']];

function Toggle({id,label,hint,checked,disabled,onChange}){
 return <div className="profile-toggle"><Switch id={id} checked={checked} disabled={disabled} onCheckedChange={onChange} data-testid={id}/>
  <label htmlFor={id}><b>{label}</b>{hint&&<small>{hint}</small>}</label></div>;
}

/** Usage analytics on/off and the updates he agreed to, each kept on his profile. */
function Privacy(){
 const [d,setD]=useState(null),[busy,setBusy]=useState(''),[error,setError]=useState('');
 useEffect(()=>{const c=new AbortController();api('/me/preferences',{signal:c.signal}).then(x=>{setD(x);jlConsent(x.analytics);}).catch(e=>{if(!c.signal.aborted)setError(e.message);});return()=>c.abort();},[]);
 async function share(v){setBusy('analytics');setError('');try{const r=await put('/me/analytics',{share:v});setD(x=>({...x,analytics:r.analytics}));jlConsent(r.analytics);}catch(e){setError(e.message);}finally{setBusy('');}}
 async function consent(channel,v){setBusy(channel);setError('');try{const r=await put('/me/marketing-consent',{channel,status:v?'granted':'denied'});setD(x=>({...x,consent:r.consent}));}catch(e){setError(e.message);}finally{setBusy('');}}
 return <section className="profile-setting" data-testid="profile-privacy">
  <h2>Privacy</h2>
  {error&&<p className="profile-setting-note" role="alert" data-testid="profile-privacy-error">{error}</p>}
  {d&&<><Toggle id="profile-share-analytics" label="Share usage analytics" hint="First-party, no ads. Never your number or name." checked={d.analytics} disabled={!!busy} onChange={share}/>
   <p className="profile-setting-sub">Send me updates on</p>
   <div className="profile-channels">{CHANNELS.map(([k,word])=><Toggle key={k} id={'profile-consent-'+k} label={word} checked={d.consent[k].status==='granted'} disabled={!!busy} onChange={v=>consent(k,v)}/>)}</div></>}
 </section>;
}

export function ProfileSettings(){
 return <div className="profile-settings" data-testid="profile-settings"><InviteFriends/><Privacy/></div>;
}
