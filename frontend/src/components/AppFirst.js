// App-first glimpse (signed-out Android, owner's switch On): Home, Rank, the series page and the Home grid's pages open; on them any tap
// on a card, tab or button goes straight to Google Play (like Rapid Fire), no message; only Back / Home stay. A paper, result or any
// other page opened straight from a link goes straight to Google Play too. iPhone / iPad: Rapid Fire says "abhi sirf Android par".
// Signed in, laptop, or switch Off: nothing here acts.
import React,{useEffect,useState} from 'react';
import {Navigate,useLocation,useNavigate} from 'react-router-dom';
import {setGlimpse} from '../lib/api';
import {ANDROID,APPLE,useAppFirstOn} from '../lib/appFirst';
import {useAuth} from '../lib/auth';
import {PLAY_STORE} from './BottomTabs';
import {SERIES_PATH} from './LiveSeriesBanner';
import {Loading} from './Shared';
import {AlertDialog,AlertDialogAction,AlertDialogContent,AlertDialogDescription,AlertDialogFooter,AlertDialogHeader,AlertDialogTitle} from './ui/alert-dialog';
import '../appfirst.css';

const PAGES=/^\/(home|rank|series\/all-india-jee|exams\/jee-main\/pyq|exams\/jee-main\/jan-2027|score-200|choice|exams\/[a-z0-9-]+)\/?$/;
const ALWAYS=/^\/(login|signup|forgot-pin|owner-login|privacy|delete-account|accessibility|about|jee-main\/(2027|free-mock-tests|pyq|chapter-wise\/(physics|chemistry|mathematics))|bitsat\/free-mock-tests|preview\/s\/[^/]+|super-admin(\/.*)?)\/?$/;
const HEADER_OK=p=>p==='/'||ALWAYS.test(p)||/^\/(home|rank)\/?$/.test(p);
const ACT='a,button,input,select,textarea,label,summary,[role="button"],[role="tab"],[role="link"],[role="checkbox"],[role="radio"],[role="switch"],[role="menuitem"],[role="option"],[tabindex]:not([tabindex="-1"])';
const FREE='[data-glimpse-free],[data-testid="bottom-tabs"],footer,[role="dialog"],[role="alertdialog"],[data-sonner-toaster]';
const HOME_OPEN='[data-testid="exam-home-exam-card-grid"] a';
const HOME_SERIES='[data-testid="series-feature-card"],[data-testid="home-series-view-all"]';
const HOME_CARD='[class*="card"],[class*="for-you"],[class*="fy-item"],[class*="home-dream"]';
const WIDGET='[role="tab"],[role="tablist"],[role="radiogroup"],[role="radio"],[role="listbox"],[role="menu"],[role="slider"]';
const play=()=>window.open(PLAY_STORE,'_blank','noopener,noreferrer');

/** 'free' = as today, 'series' = open the series page, 'play' = Google Play instead. */
function verdict(target,path){
 const t=target?.closest?target:target?.parentElement;
 if(!t||t.closest(FREE))return 'free';
 const el=t.closest(ACT),a=el?.closest('a[href]'),href=a?new URL(a.getAttribute('href'),window.location.href):null;
 if(href&&href.origin!==window.location.origin)return href.href.startsWith(PLAY_STORE)?'free':'play';
 if(t.closest('.site-header'))return !href||HEADER_OK(href.pathname)?'free':'play';
 if(!t.closest('main'))return 'free';
 if(el&&(/(^|-)back($|-)/.test(el.getAttribute('data-testid')||'')||(href&&/^\/(home)?\/?$/.test(href.pathname))))return 'free';
 if(path==='/home'){
  if(t.closest(HOME_OPEN))return 'free';
  if(t.closest(HOME_SERIES))return 'series';
  return el||t.closest(HOME_CARD)?'play':'free';
 }
 return 'play';
}

function useGuard(active,path){
 const nav=useNavigate();
 useEffect(()=>{
  if(!active)return undefined;
  const act=v=>{if(v==='series')nav(SERIES_PATH);else play();};
  // stop the press itself too: no focus, so a tab / switch underneath never moves
  const hold=e=>{if(verdict(e.target,path)==='free')return;e.stopPropagation();if(e.type!=='touchstart')e.preventDefault();};
  const click=e=>{const v=verdict(e.target,path);if(v==='free')return;e.preventDefault();e.stopPropagation();act(v);};
  const key=e=>{
   const v=verdict(e.target,path);if(v==='free')return;
   if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();act(v);}
   else if(/^(Arrow|Home$|End$|Page)/.test(e.key)&&e.target.closest?.(WIDGET)){e.preventDefault();e.stopPropagation();}
  };
  const submit=e=>{if(!e.target.closest?.('main'))return;e.preventDefault();e.stopPropagation();play();};
  const on=[['pointerdown',hold],['mousedown',hold],['touchstart',hold],['click',click],['keydown',key],['submit',submit]];
  on.forEach(([n,f])=>document.addEventListener(n,f,true));
  return()=>on.forEach(([n,f])=>document.removeEventListener(n,f,true));
 },[active,path,nav]);
}

function ToPlay(){
 useEffect(()=>{window.location.replace(PLAY_STORE);},[]);
 return <div className="container page" data-testid="glimpse-to-play"/>;
}

let entry=null;  // the first page of this visit, and whether it opened signed out

export function AppFirstGate({children}){
 const {user,checking}=useAuth();const on=useAppFirstOn();const {pathname:raw}=useLocation();
 const pathname=raw.replace(/\/+$/,'')||'/';  // '/home/' acts as '/home'
 const ready=!checking&&on!==null;
 if(ready&&!entry)entry={path:pathname,out:!user};
 const glimpse=ANDROID&&!user&&ready&&on===true;
 setGlimpse(glimpse);  // before the pages below read their data
 const page=glimpse&&PAGES.test(pathname);
 useGuard(page,pathname);
 useEffect(()=>{document.body.classList.toggle('glimpse',glimpse);},[glimpse]);
 if(ANDROID&&!user&&!ready&&!ALWAYS.test(pathname))return <Loading/>;
 if(!glimpse)return children;
 if(pathname==='/')return <Navigate to="/home" replace/>;
 if(page||ALWAYS.test(pathname))return children;
 // opened straight from a link: Google Play; reached any other way (e.g. just signed out there): Home
 return entry.out&&entry.path===pathname?<ToPlay/>:<Navigate to="/home" replace/>;
}

export function AppleRapidCard(){
 const on=useAppFirstOn();const [open,setOpen]=useState(false);
 useEffect(()=>{
  if(!APPLE||on!==true)return undefined;
  const f=e=>{const a=e.target?.closest?.('a[href]');if(!a||!a.href.startsWith(PLAY_STORE))return;e.preventDefault();e.stopPropagation();setOpen(true);};
  document.addEventListener('click',f,true);
  return()=>document.removeEventListener('click',f,true);
 },[on]);
 return <AlertDialog open={open} onOpenChange={setOpen}><AlertDialogContent className="apple-rapid-card" data-testid="apple-rapid-card">
  <AlertDialogHeader><AlertDialogTitle data-testid="apple-rapid-title">Rapid Fire abhi sirf Android par hai.</AlertDialogTitle>
   <AlertDialogDescription>Website par baaki sab aaj jaisa chalta hai.</AlertDialogDescription></AlertDialogHeader>
  <AlertDialogFooter><AlertDialogAction data-testid="apple-rapid-close">Theek hai</AlertDialogAction></AlertDialogFooter>
 </AlertDialogContent></AlertDialog>;
}
