// App-first glimpse (signed-out Android, owner's switch On): Home, Rank, the series page and the Home grid's pages open; every other
// click inside them goes to Google Play; any other page shows "Yeh JEELIVE app mein khulta hai". iPhone / iPad: Rapid Fire says
// "abhi sirf Android par". Signed in, laptop, or switch Off: nothing here acts.
import React,{useEffect,useState} from 'react';
import {Link,Navigate,useLocation,useNavigate} from 'react-router-dom';
import {Smartphone} from 'lucide-react';
import {setGlimpse} from '../lib/api';
import {ANDROID,APPLE,useAppFirstOn} from '../lib/appFirst';
import {useAuth} from '../lib/auth';
import {PLAY_STORE} from './BottomTabs';
import {SERIES_PATH} from './LiveSeriesBanner';
import {Loading} from './Shared';
import {AlertDialog,AlertDialogAction,AlertDialogContent,AlertDialogDescription,AlertDialogFooter,AlertDialogHeader,AlertDialogTitle} from './ui/alert-dialog';
import '../appfirst.css';

const PAGES=/^\/(home|rank|series\/all-india-jee|exams\/jee-main\/pyq|exams\/jee-main\/jan-2027|score-200|choice|exams\/[a-z0-9-]+)\/?$/;
const ALWAYS=/^\/(login|signup|forgot-pin|owner-login|privacy|delete-account|accessibility|preview\/s\/[^/]+|super-admin(\/.*)?)\/?$/;
const HEADER_OK=p=>p==='/'||ALWAYS.test(p)||/^\/(home|rank)\/?$/.test(p);
const ACT='a,button,input,select,textarea,label,summary,[role="button"],[role="tab"],[role="link"],[role="checkbox"],[role="radio"],[role="switch"],[role="menuitem"],[role="option"],[tabindex]:not([tabindex="-1"])';
const FREE='[data-glimpse-free],[data-testid="bottom-tabs"],footer,[role="dialog"],[role="alertdialog"],[data-sonner-toaster]';
const FROM_HOME='[data-testid="exam-home-exam-card-grid"] a,[data-testid="home-series-view-all"]';

/** 'free' = as today, 'series' = open the series page, 'play' = Google Play instead. */
function verdict(target,path){
 const el=target?.closest?.(ACT);
 if(!el||el.closest(FREE))return 'free';
 const a=el.closest('a[href]'),href=a?new URL(a.getAttribute('href'),window.location.href):null;
 if(href&&href.origin!==window.location.origin)return href.href.startsWith(PLAY_STORE)?'free':'play';
 if(el.closest('.site-header'))return !href||HEADER_OK(href.pathname)?'free':'play';
 if(/(^|-)back($|-)/.test(el.getAttribute('data-testid')||''))return 'free';
 if(path==='/home'){if(el.closest('[data-testid="series-feature-cta"]'))return 'series';if(el.closest(FROM_HOME))return 'free';}
 return 'play';
}

function useGuard(active,path){
 const nav=useNavigate();
 useEffect(()=>{
  if(!active)return undefined;
  const hold=e=>{if(verdict(e.target,path)!=='free')e.stopPropagation();};
  const click=e=>{const v=verdict(e.target,path);if(v==='free')return;e.preventDefault();e.stopPropagation();if(v==='series')nav(SERIES_PATH);else window.open(PLAY_STORE,'_blank','noopener,noreferrer');};
  const submit=e=>{if(!e.target.closest?.('main'))return;e.preventDefault();e.stopPropagation();window.open(PLAY_STORE,'_blank','noopener,noreferrer');};
  const on=[['pointerdown',hold],['mousedown',hold],['touchstart',hold],['click',click],['submit',submit]];
  on.forEach(([n,f])=>document.addEventListener(n,f,true));
  return()=>on.forEach(([n,f])=>document.removeEventListener(n,f,true));
 },[active,path,nav]);
}

function OpenInApp(){
 return <div className="container page glimpse-open" data-glimpse-free data-testid="glimpse-open-in-app">
  <span className="glimpse-open-icon" aria-hidden="true"><Smartphone size={28}/></span>
  <h1 data-testid="glimpse-open-title">Yeh JEELIVE app mein khulta hai</h1>
  <p>Paper, result aur aapke tests JEELIVE app mein milte hain.</p>
  <a className="btn btn-primary glimpse-open-play" href={PLAY_STORE} target="_blank" rel="noopener noreferrer" data-testid="glimpse-open-play">Play Store par kholo</a>
  <Link className="glimpse-open-home" to="/home" data-testid="glimpse-open-home">Home dekho</Link>
 </div>;
}

export function AppFirstGate({children}){
 const {user,checking}=useAuth();const on=useAppFirstOn();const {pathname}=useLocation();
 const glimpse=ANDROID&&!user&&!checking&&on===true;
 setGlimpse(glimpse);  // before the pages below read their data
 const page=glimpse&&PAGES.test(pathname);
 useGuard(page,pathname);
 useEffect(()=>{document.body.classList.toggle('glimpse',glimpse);},[glimpse]);
 if(ANDROID&&!user&&(checking||on===null)&&!ALWAYS.test(pathname))return <Loading text="Khul raha hai…"/>;
 if(!glimpse)return children;
 if(pathname==='/')return <Navigate to="/home" replace/>;
 return page||ALWAYS.test(pathname)?children:<OpenInApp/>;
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
