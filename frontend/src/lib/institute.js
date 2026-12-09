// Run Your Institute: whether the section is open to this visitor (read once per sign-in, kept for the visit) and small shared helpers.
import {useEffect,useState} from 'react';
import {api} from './api';
import {useAuth} from './auth';

const cache={key:null,p:null};
function read(key){
 if(cache.key!==key){cache.key=key;cache.p=api('/institutes/state').catch(()=>({open:false,exams:[]}));}
 return cache.p;
}
export function forgetInstituteState(){cache.key=null;}

/** null while reading, then {open, exams}. */
export function useInstituteState(){
 const {user,checking}=useAuth();const key=checking?null:(user?.id||'visitor');
 const [s,setS]=useState(null);
 useEffect(()=>{if(key===null)return undefined;let live=true;read(key).then(v=>{if(live)setS(v);});return()=>{live=false;};},[key]);
 return s;
}

export const logoSrc=path=>path?process.env.REACT_APP_BACKEND_URL+path:null;
export const ROLE_LABEL={owner:'Owner',manager:'Manager',teacher:'Teacher',student:'Student',counsellor:'Counsellor',front_desk:'Front desk',accounts:'Accounts'};
export const initials=name=>(name||'?').split(' ').filter(Boolean).slice(0,2).map(w=>w[0]).join('').toUpperCase();
