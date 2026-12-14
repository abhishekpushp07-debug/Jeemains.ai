// App-first (owner, 2 Dec): which device this is, the owner's switch (read once per load) and whether this visit is a signed-out
// Android "glimpse". Laptop / desktop never asks the switch; nothing changes there.
import {useEffect,useState} from 'react';
import {api} from './api';
import {useAuth} from './auth';
import {PLAY_STORE} from './appLinks';

const ua=typeof navigator==='undefined'?'':navigator.userAgent||'';
// a search engine's crawler (Googlebot's phone crawler says "Android" too) always sees the normal site, never the App-first glimpse
export const BOT=/bot|crawl|spider|slurp|lighthouse|chrome-lighthouse|google-inspectiontool|bingpreview/i.test(ua);
export const ANDROID=!BOT&&/Android/i.test(ua);
export const APPLE=!BOT&&(/iPhone|iPad|iPod/i.test(ua)||(/Macintosh/i.test(ua)&&typeof navigator!=='undefined'&&navigator.maxTouchPoints>1));

let on=(ANDROID||APPLE)&&PLAY_STORE?null:false;  // no Play Store address configured: App-first stays off
const subs=new Set();
if(on===null)api('/app-first').then(d=>!!d.on,()=>false).then(v=>{on=v;subs.forEach(f=>f(v));});

/** null while the switch is being read, then true / false. */
export function useAppFirstOn(){
 const [v,setV]=useState(on);
 useEffect(()=>{subs.add(setV);setV(on);return()=>{subs.delete(setV);};},[]);
 return v;
}

/** A signed-out visit on an Android phone or tablet while the owner's switch is On. */
export function useGlimpse(){
 const {user,checking}=useAuth();const v=useAppFirstOn();
 return ANDROID&&!user&&!checking&&v===true;
}
