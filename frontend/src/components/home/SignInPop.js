// The homepage sign-in pop-up's card: mobile number + 4-digit PIN, the same sign-in as /login (POST /auth/phone), Sign up below.
import React,{useEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {Link,useNavigate} from 'react-router-dom';
import {ArrowRight,Loader2,X} from 'lucide-react';
import {Button} from '../ui/button';
import {Input} from '../ui/input';
import {Field,ErrorBox} from '../Shared';
import {postWhenFree} from '../../lib/api';
import {useAuth} from '../../lib/auth';
import './signinpop.css';

function PhoneField({value,onChange}){
 return <label className="field" htmlFor="signin-pop-phone"><span>Mobile number</span><div className="phone-input-shell">
  {!value.trim().startsWith('+')&&<span className="country-prefix">+91</span>}
  <Input className="border-0 rounded-none shadow-none" id="signin-pop-phone" data-testid="signin-pop-phone" type="tel" inputMode="tel" autoComplete="tel" placeholder="98765 43210" maxLength={32} required value={value} onChange={e=>onChange(e.target.value)}/>
 </div><small>Outside India? Include your country code, starting with +.</small></label>;
}

export default function SignInPop({onClose}){
 const {setUser}=useAuth();const nav=useNavigate();
 const [phone,setPhone]=useState('');const [pin,setPin]=useState('');const [error,setError]=useState('');const [busy,setBusy]=useState(false);
 const box=useRef(null);
 useEffect(()=>{  // ignored: a tap or click anywhere else closes it, and that tap still does its own job
  const away=e=>{if(box.current&&!box.current.contains(e.target))onClose();};
  document.addEventListener('pointerdown',away,true);
  return()=>document.removeEventListener('pointerdown',away,true);
 },[onClose]);
 async function submit(e){
  e.preventDefault();setBusy(true);setError('');
  try{const u=await postWhenFree('/auth/phone',{phone,pin});setUser(u);nav('/home',{replace:true});}
  catch(err){setError(err.message);}
  finally{setBusy(false);}
 }
 return createPortal(<section ref={box} className="sp" role="dialog" aria-modal="false" aria-labelledby="signin-pop-title" data-testid="signin-pop" onKeyDown={e=>{if(e.key==='Escape')onClose();}}>
  <Button type="button" variant="ghost" size="icon" className="sp-close" aria-label="Close sign-in" data-testid="signin-pop-close" onClick={onClose}><X size={18}/></Button>
  <span className="sp-free" data-testid="signin-pop-free">100% FREE FOR ALL STUDENTS</span>
  <h2 id="signin-pop-title" data-testid="signin-pop-title">Sign in to your practice.</h2>
  <p data-testid="signin-pop-sub">Your mobile number and 4-digit PIN. No OTP.</p>
  <div data-testid="signin-pop-error"><ErrorBox error={error}/></div>
  <form onSubmit={submit}>
   <PhoneField value={phone} onChange={setPhone}/>
   <Field id="signin-pop-pin" label="4-digit PIN" type="password" inputMode="numeric" autoComplete="current-password" pattern="[0-9]{4}" minLength={4} maxLength={4} required value={pin} onChange={e=>setPin(e.target.value.replace(/[^0-9]/g,''))}/>
   <Link className="sp-forgot" to="/forgot-pin" data-testid="signin-pop-forgot">Forgot PIN?</Link>
   <Button type="submit" className="btn btn-primary full-width" disabled={busy} data-testid="signin-pop-submit">{busy?<Loader2 className="spin" size={18}/>:null}{busy?'Opening your space…':'Sign in'}<ArrowRight size={18}/></Button>
  </form>
  <div className="sp-new"><span>New student?</span><Button asChild variant="outline" className="sp-signup"><Link to="/signup" data-testid="signin-pop-signup">Sign up<ArrowRight size={16}/></Link></Button></div>
  <p className="sp-note" data-testid="signin-pop-note">PIN protects access to your saved practice; it does not verify phone ownership. By continuing, you agree to store this number and your practice records as described in our <Link to="/privacy" data-testid="signin-pop-privacy">privacy notice</Link>.</p>
 </section>,document.body);
}
