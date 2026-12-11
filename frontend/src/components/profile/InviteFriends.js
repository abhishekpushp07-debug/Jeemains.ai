import React,{useEffect,useState} from 'react';
import {Copy,Share2,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api} from '../../lib/api';
import {jlTrack} from '../../lib/track';
import {Button} from '../ui/button';
import {PROFILE} from '../../lib/examProfile';

const MESSAGE=`NeetLive par ${PROFILE.key} ki free practice karo, mere saath:`;

/** His own invite link (from the Command server, stable): copy it or share it on WhatsApp. */
export function InviteFriends(){
 const [d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{const c=new AbortController();api('/me/referral?soft=1',{signal:c.signal}).then(x=>x?.off?setError(x.message):setD(x)).catch(e=>{if(!c.signal.aborted)setError(e.message);});return()=>c.abort();},[]);
 async function copy(){try{await navigator.clipboard.writeText(d.link);toast.success('Link copy ho gaya.');}catch{toast.error('Copy nahi ho paaya. Link khud select karke copy karo.');}}
 return <section className="profile-setting" data-testid="invite-friends">
  <h2>Invite friends</h2>
  {error?<p className="profile-setting-note" role="alert" data-testid="invite-error">{error}</p>
   :!d?<p className="profile-setting-note" data-testid="invite-loading"><Loader2 size={14} className="spin"/>Link aa raha hai…</p>
   :<><code className="invite-link" data-testid="invite-link">{d.link}</code>
    <div className="profile-setting-actions">
     <Button variant="outline" onClick={copy} data-testid="invite-copy"><Copy size={15}/>Copy</Button>
     <Button asChild><a href={'https://wa.me/?text='+encodeURIComponent(MESSAGE+' '+d.link)} target="_blank" rel="noopener noreferrer"
      onClick={()=>jlTrack('share_sheet_opened',{target:'whatsapp',from:'profile'})} data-testid="invite-whatsapp"><Share2 size={15}/>WhatsApp</a></Button>
    </div></>}
 </section>;
}
