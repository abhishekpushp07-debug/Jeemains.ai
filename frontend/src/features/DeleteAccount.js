import React,{useEffect} from 'react';
import {Link,useSearchParams} from 'react-router-dom';
import {Trash2,CheckCircle2} from 'lucide-react';
import {useAuth} from '../lib/auth';
import {Button} from '../components/ui/button';
import {DELETE_FACTS,DELETED_FLAG} from '../components/profile/AccountDelete';

// Public page for the Play Store and the App Store: how a student deletes his account, and what happens.
export default function DeleteAccount(){
 const [params]=useSearchParams();const {user,setUser}=useAuth();const done=params.get('done')==='1';
 useEffect(()=>{if(done&&user&&sessionStorage.getItem(DELETED_FLAG)){sessionStorage.removeItem(DELETED_FLAG);setUser(null);}},[done,user,setUser]);
 return <div className="container page delete-account-page" data-testid="delete-account-page">
  {done?<div className="delete-account-done" role="status" data-testid="delete-account-done"><CheckCircle2 size={22}/><div><h1>Aapka account delete ho gaya</h1><p>Aap har jagah se sign out ho gaye. 30 din ke andar aapka number aur naam hata diye jayenge.</p></div></div>
  :<header><span className="eyebrow"><Trash2 size={15}/> NeetLive.ai ACCOUNT</span><h1>Account delete karna</h1><p>Website ya app mein sign in karo, Profile kholo, aur "Account delete karo" dabao. Apna PIN dobara daal kar pakka karo. Chalte hue test ke dauran delete nahi hota: pehle test submit karo.</p></header>}
  <ul className="account-delete-facts" data-testid="delete-account-facts">{DELETE_FACTS.map(([k,t])=><li key={k}><b>{k}</b>{t}</li>)}</ul>
  <p className="library-footnote" data-testid="delete-account-after">30 din ke andar account wapas laane ke liye NeetLive.ai se sampark kijiye. 30 din baad wahi number naya account bana sakta hai; purana kuch usse nahi judta.</p>
  {!done&&<Button asChild data-testid="delete-account-go"><Link to={user?'/profile':'/login?next=/profile'}>{user?'Profile kholo':'Sign in karke delete karo'}</Link></Button>}
 </div>;
}
