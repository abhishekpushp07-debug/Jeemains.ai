import React,{createContext,lazy,Suspense,useCallback,useContext,useEffect,useMemo,useRef,useState} from 'react';
import {api,post} from './api';
import {resetPrivateResources} from './privateResources';
import {profileDrafts,discardProfileDraft} from './drafts';
import {jlConsent} from './track';
import {setRapidClass} from './rapidFire';
const SignoutDraftDialog=lazy(()=>import('../components/SignoutDraftDialog'));  // loads the first time it is needed (speed plan)
const AuthContext=createContext();
/** JLive Command: only a student is identified (by user.id, never the phone), after his own analytics choice is applied. */
function identify(u){
 setRapidClass(u?.class_level??null);   // Phase 112: the Rapid Fire arena link's class (NeetLive; JeeLive ignores it)
 const id=u?.access_type==='unverified_phone'?u.id:null;
 if (id) { try { jlConsent(u.analytics!==false); if (u.analytics!==false) window.jl && window.jl.identify(id); } catch (e) {} }
}
export function AuthProvider({children}){
 const early=typeof window!=='undefined'&&window.__jlSession?.user?window.__jlSession:undefined;  // the HTML's early answer, when it is already in and signed in (Phase 92: no header jump; signed-out keeps the old path, measured faster)
 const [user,commitUser]=useState(()=>{if(early!==undefined)resetPrivateResources(early?.user?.id||null);setRapidClass(early?.user?.class_level??null);return early?.user||null;}); const [checking,setChecking]=useState(early===undefined);
 const [signoutDrafts,setSignoutDrafts]=useState(null); const decision=useRef(null);
 const generation=useRef(0),mounted=useRef(true),bootstrap=useRef(null);
 const setUser=useCallback(next=>{generation.current+=1;bootstrap.current?.abort();resetPrivateResources(next?.id||null);identify(next);commitUser(next);setChecking(false);},[]);
 useEffect(()=>{mounted.current=true;const controller=new AbortController();bootstrap.current=controller;const epoch=generation.current;
  api('/auth/session',{signal:controller.signal}).then(data=>{if(mounted.current&&epoch===generation.current){const same=early!==undefined&&JSON.stringify(early?.user||null)===JSON.stringify(data.user||null);if(!same){resetPrivateResources(data.user?.id||null);commitUser(data.user);}identify(data.user);setChecking(false);}}).catch(()=>{if(mounted.current&&!controller.signal.aborted&&epoch===generation.current){resetPrivateResources();commitUser(null);setChecking(false);}});
  return()=>{mounted.current=false;controller.abort();};
 },[]);
 const choose=choice=>{const resolve=decision.current;decision.current=null;setSignoutDrafts(null);resolve?.(choice);};
 const logout=useCallback(async()=>{
  if(decision.current)return false;
  const drafts=profileDrafts(user?.id);let choice='keep';
  if(drafts.length)choice=await new Promise(resolve=>{decision.current=resolve;setSignoutDrafts(drafts);});
  if(choice==='cancel')return false;
  generation.current+=1;bootstrap.current?.abort();await post('/auth/logout');try { window.jl && window.jl.reset(); } catch (e) {}
  if(choice==='discard')profileDrafts(user?.id).forEach(discardProfileDraft);
  if(mounted.current){resetPrivateResources();commitUser(null);setChecking(false);}return true;
 },[user?.id]);
 const value=useMemo(()=>({user,setUser,checking,logout}),[user,setUser,checking,logout]);
 const dialogSeen=useRef(false);if(signoutDrafts)dialogSeen.current=true;  // once shown it stays mounted, so closing keeps its animation
 return <AuthContext.Provider value={value}>{children}
  {dialogSeen.current&&<Suspense fallback={null}><SignoutDraftDialog drafts={signoutDrafts} choose={choose}/></Suspense>}
 </AuthContext.Provider>;
}
export const useAuth=()=>useContext(AuthContext);
