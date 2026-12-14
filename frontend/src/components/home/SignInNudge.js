// Homepage sign-in pop-up (owner, 6 Dec): laptop, desktop, iPhone, iPad, Mac, signed out: 5 s after the homepage opens, every time
// it opens; ✕, Esc or a tap anywhere else closes it. Never on Android, never for a search engine's crawler, never signed in. The form's
// code arrives only then.
import React,{lazy,Suspense,useEffect,useState} from 'react';
import {useLocation} from 'react-router-dom';
import {ANDROID,BOT} from '../../lib/appFirst';
import {useAuth} from '../../lib/auth';
const SignInPop=lazy(()=>import('./SignInPop'));
const ON=!ANDROID&&!BOT;

export function SignInNudge(){
 const {user,checking}=useAuth();const {key}=useLocation();const [due,setDue]=useState(false);const [shut,setShut]=useState(false);
 const out=ON&&!user&&!checking;  // the 5 s count from the moment this visit is known to be signed out (also right after signing out here)
 useEffect(()=>{  // and again on every opening of the homepage, the logo clicked on it too (it has no #links)
  setDue(false);setShut(false);
  if(!out)return undefined;
  const t=setTimeout(()=>setDue(true),5000);
  return()=>clearTimeout(t);
 },[out,key]);
 if(!out||!due||shut)return null;
 return <Suspense fallback={null}><SignInPop onClose={()=>setShut(true)}/></Suspense>;
}
