// Rapid Fire "Sign in on JEELIVE.AI" return trip (owner's plan, 7 Dec 2026): after the website's own sign-in / sign-up the student
// lands here and the page hands straight back to the website's Rapid Fire door, which sends them on to Rapid Fire signed in.
// Only the three values Rapid Fire sent travel on, each checked; nothing personal is ever in this address.
import React,{useEffect} from 'react';
import {Link,useSearchParams} from 'react-router-dom';
import {API} from '../lib/api';
import {useNoIndex,usePageTitle} from '../lib/pageMeta';

const OK={return_to:/^https:\/\/[A-Za-z0-9.-]+(:\d{1,5})?\/[A-Za-z0-9/_.-]{0,250}$/,state:/^[A-Za-z0-9_-]{16,128}$/,challenge:/^[A-Za-z0-9_-]{43}$/};

export default function RapidFireContinue(){
 useNoIndex();usePageTitle('Rapid Fire');
 const [params]=useSearchParams();
 const values=Object.fromEntries(Object.keys(OK).map(k=>[k,params.get(k)||'']));
 const valid=Object.entries(OK).every(([k,rx])=>rx.test(values[k]));
 const target=valid?`${API}/rapid-fire/connect?${new URLSearchParams({...values,prompt:'none'})}`:'';
 useEffect(()=>{if(target)window.location.replace(target);},[target]);
 return <div className="container page rf-continue" data-testid="rapid-fire-continue">
  {valid?<p data-testid="rapid-fire-continue-opening">Rapid Fire khul raha hai…</p>
   :<p data-testid="rapid-fire-continue-invalid">Yeh Rapid Fire link poora nahi hai. <Link to="/home" data-testid="rapid-fire-continue-home">Home par jao</Link></p>}
 </div>;
}
