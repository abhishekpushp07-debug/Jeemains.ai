// Super Admin home: Rapid Fire one sign-in (owner's plan, 7 Dec 2026). Turn On only on the day the app team confirms their half is live.
// On: the Rapid Fire card says "Rapid Fire khelo" (signed in) / "Rapid Fire khelo, no sign-up needed". Off: the card's words exactly as today.
// The website's sign-in doors for Rapid Fire work either way; nothing about anyone's website sign-in changes with this switch.
import React,{useEffect,useState} from 'react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {Switch} from '../ui/switch';
import '../../appfirst.css';

export function RapidFireSwitch(){
 const [on,setOn]=useState(null),[busy,setBusy]=useState(false);
 useEffect(()=>{api('/rapid-fire/state',{cache:'no-store'}).then(d=>setOn(!!d.one_sign_in)).catch(()=>setOn(false));},[]);
 async function flip(v){setBusy(true);try{const r=await put('/admin/rapid-fire',{on:v});setOn(r.on);toast.success(r.message);}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <section className="admin-panel app-first-switch" data-testid="rapid-fire-switch">
  <div><h2>Rapid Fire: ek hi sign-in</h2>
   <p className="admin-note">Isse sirf tab On kijiye jab app team bataye ki unka hissa live hai. On: Rapid Fire card par "Rapid Fire khelo" (sign in wale student) aur "Rapid Fire khelo, no sign-up needed" (baaki sab). Off: card ke shabd aaj jaise.</p></div>
  <label className="app-first-switch-control"><Switch checked={!!on} disabled={on===null||busy} onCheckedChange={flip} aria-label="Rapid Fire: ek hi sign-in" data-testid="rapid-fire-toggle"/>
   <span data-testid="rapid-fire-state">{on===null?'…':on?'On':'Off'}</span></label>
 </section>;
}
