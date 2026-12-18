// Rapid Fire on the website (owner, 5 Dec 2026): on a laptop, desktop, iPhone or iPad every Rapid Fire link opens the app's own
// browser Rapid Fire in the same tab (app book Part 5: a plain link, no ticket, nothing of the session in it). Every Android phone
// and tablet keeps Google Play exactly as before.
import {useEffect,useState} from 'react';
import {ANDROID,APPLE} from './appFirst';
import {api} from './api';

import {ARENA,PLAY_STORE} from './appLinks';
import {PROFILE} from './examProfile';
export {ARENA,PLAY_STORE};
// Phase 112 (NeetLive only): while there is no Play Store link but there is an arena, Android opens the browser arena too.
const NEET=PROFILE.key!=='JEE Main';
export const IN_BROWSER=!ANDROID||(NEET&&!PLAY_STORE&&!!ARENA);
// Phase 112 (NeetLive only): the arena link carries the signed-in student's class (11 / 12 / dropper, else 12). Nothing of the session.
let level=null;
export const setRapidClass=v=>{level=v;};
export const arenaHref=(v=level)=>{
 if(!NEET||!ARENA)return ARENA;
 const u=new URL(ARENA);u.searchParams.set('class',v===11||v==='11'?'11':v==='dropper'?'dropper':'12');return u.toString();
};

const BROWSER={'aria-label':'Rapid Fire: play in your browser'};
const PLAY={href:PLAY_STORE,target:'_blank',rel:'noopener noreferrer','aria-label':'Rapid Fire: NeetLive.ai app on Google Play'};
// Phase 7: every QUIZ / Rapid Fire entry is hidden while this device's Rapid Fire address is empty (Rapid Fire Off)
export const RAPID_ON=!!(IN_BROWSER?ARENA:PLAY_STORE);
const OFF={'aria-disabled':'true','aria-label':'Rapid Fire'};  // no address configured: the mark stays, it opens nothing
export const rapidLink=()=>IN_BROWSER?(ARENA?{...BROWSER,href:arenaHref()}:OFF):(PLAY_STORE?PLAY:OFF);
export const rapidTitle=()=>IN_BROWSER?'Rapid Fire · play in your browser':'Rapid Fire · app on Google Play';

// One sign-in (owner's plan, 7 Dec 2026): the owner's switch, asked once per page load and only where a Rapid Fire card is drawn.
// The last answer is kept in this browser so the card's words do not change in front of the student on the next visit.
const KEPT='jl-rf-one-sign-in';
let one=null,asked=false;const oneSubs=new Set();
try{const k=localStorage.getItem(KEPT);one=k===null?null:k==='1';}catch{}
export function useRapidOneSignIn(){
 const [v,setV]=useState(one);
 useEffect(()=>{
  oneSubs.add(setV);setV(one);
  if(!asked&&IN_BROWSER){asked=true;api('/rapid-fire/state').then(d=>!!d.one_sign_in,()=>one===true).then(x=>{one=x;try{localStorage.setItem(KEPT,x?'1':'0');}catch{}oneSubs.forEach(f=>f(x));});}
  return()=>{oneSubs.delete(setV);};
 },[]);
 return v;
}

const ua=typeof navigator==='undefined'?'':navigator.userAgent||'';
// Header Rapid Fire at 768-1023 px (owner, 6 Dec 2026): everyone except an Android phone (its browser says "Mobile"), upright or sideways
export const HEADER_MID=!(ANDROID&&/Mobile/i.test(ua));
// Header QUIZ orb (owner, 6 Dec 2026): a desktop / laptop browser only. Every iPhone, iPad (iPadOS's "Mac" too) and Android device keeps its button.
export const HEADER_ORB=!ANDROID&&!APPLE;

// Warm-up (owner, 6 Dec 2026): signed-in, not Android. Opens the connection to the app's server only (DNS + TLS): no request, no card, no data.
const ORIGIN=ARENA?new URL(ARENA).origin:'';
let on=false,hooked=false,last=0,links=[];
function connect(){
  const now=Date.now();if(!on||now-last<8000)return;last=now;
  links.forEach(l=>l.remove());
  links=['dns-prefetch','preconnect'].map(rel=>{const l=document.createElement('link');l.rel=rel;l.href=ORIGIN;l.setAttribute('data-rapid-warm','');document.head.appendChild(l);return l;});
}
const intent=e=>{if(ORIGIN&&e.target?.closest?.(`a[href^="${ORIGIN}"]`))connect();};
export function warmArena(signedIn){
  const was=on;on=IN_BROWSER&&signedIn&&!!ORIGIN;
  if(!on){links.forEach(l=>l.remove());links=[];return;}
  if(was||typeof document==='undefined')return;
  last=0;const later=()=>setTimeout(connect,1500);
  if(document.readyState==='complete')later();else window.addEventListener('load',later,{once:true});
  if(hooked)return;hooked=true;
  for(const n of ['pointerover','touchstart','focusin'])document.addEventListener(n,intent,{capture:true,passive:true});
}
