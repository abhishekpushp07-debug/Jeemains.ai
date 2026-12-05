// Super Admin home: the owner's one switch for App-first (Off = the website exactly as before, for everyone).
import React,{useEffect,useState} from 'react';
import {toast} from 'sonner';
import {api,put} from '../../lib/api';
import {Switch} from '../ui/switch';
import '../../appfirst.css';

export function AppFirstSwitch(){
 const [on,setOn]=useState(null),[busy,setBusy]=useState(false);
 useEffect(()=>{api('/app-first',{cache:'no-store'}).then(d=>setOn(!!d.on)).catch(()=>setOn(false));},[]);
 async function flip(v){setBusy(true);try{const r=await put('/admin/app-first',{on:v});setOn(r.on);toast.success(r.message);}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 return <section className="admin-panel app-first-switch" data-testid="app-first-switch">
  <div><h2>Android par App-first</h2>
   <p className="admin-note">On: bina sign in wale Android phone / tablet ko Home ki jhalak dikhti hai, andar ke click Play Store kholte hain; iPhone / iPad par Google Play ka badge "app abhi sirf Android par" kehta hai (Rapid Fire wahan browser mein chalta hai). Off: website sabke liye aaj jaisi.</p></div>
  <label className="app-first-switch-control"><Switch checked={!!on} disabled={on===null||busy} onCheckedChange={flip} aria-label="Android par App-first" data-testid="app-first-toggle"/>
   <span data-testid="app-first-state">{on===null?'…':on?'On':'Off'}</span></label>
 </section>;
}
