// Homepage sign-in pop-up (owner, 6 Dec): laptop, desktop, iPhone, iPad, Mac, signed out: 5 s after the homepage opens, every time
// it opens; ✕, Esc or a tap anywhere else closes it. Never on Android, never for a search engine's crawler, never signed in. The form's
// code arrives only then.
import React,{lazy,Suspense,useEffect,useState} from 'react';
import {ANDROID,BOT} from '../../lib/appFirst';
import {useAuth} from '../../lib/auth';
const SignInPop=lazy(()=>import('./SignInPop'));
const ON=!ANDROID&&!BOT;

export function SignInNudge(){
 const {user,checking}=useAuth();const [due,setDue]=useState(false);const [shut,setShut]=useState(false);
 const out=ON&&!user&&!checking;  // the 5 s count from the moment this visit is known to be signed out (also right after signing out here)
 useEffect(()=>{
  if(!out){setDue(false);setShut(false);return undefined;}
  const t=setTimeout(()=>setDue(true),5000);
  return()=>clearTimeout(t);
 },[out]);
 if(!out||!due||shut)return null;
 return <Suspense fallback={null}><SignInPop onClose={()=>setShut(true)}/></Suspense>;
}
