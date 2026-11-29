import React,{useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {Trash2} from 'lucide-react';
import {post} from '../../lib/api';
import {Button} from '../ui/button';
import {Input} from '../ui/input';
import {Dialog,DialogContent,DialogDescription,DialogFooter,DialogHeader,DialogTitle} from '../ui/dialog';

// Set once the server has deleted the account; the /delete-account page then signs this browser out (after the Profile route has gone).
export const DELETED_FLAG='jl-account-deleted';

export const DELETE_FACTS=[
 ['turant','Aap har device se sign out ho jaate ho, naya sign-in band ho jaata hai, aur leaderboard se aapka naam hat jaata hai.'],
 ['30 din','30 din ke andar aapka phone number, naam, PIN, "Meri details" aur Mission mein chune doston ke number hata diye jaate hain.'],
 ['kya rehta hai','Aapke diye test ke marks bina naam ke class ke figures aur rank mein rehte hain.'],
];

// Profile › Account delete karo: the student's own request, with his PIN again.
export function AccountDelete(){
 const navigate=useNavigate();
 const [open,setOpen]=useState(false),[pin,setPin]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false);
 async function run(){
  setBusy(true);setError('');
  try{await post('/me/account/delete',{pin});sessionStorage.setItem(DELETED_FLAG,'1');navigate('/delete-account?done=1',{replace:true});}
  catch(e){setError(e.message);}finally{setBusy(false);}
 }
 return <section className="account-delete" data-testid="account-delete-section">
  <div><strong>Account delete karna</strong><small>Account aur usse juda number aur naam hamesha ke liye hat jaate hain.</small></div>
  <Button variant="outline" className="account-delete-open" onClick={()=>{setPin('');setError('');setOpen(true);}} data-testid="account-delete-open"><Trash2 size={16}/>Account delete karo</Button>
  <Dialog open={open} onOpenChange={v=>!busy&&setOpen(v)}>
   <DialogContent data-testid="account-delete-dialog">
    <DialogHeader><DialogTitle>Account delete karein?</DialogTitle><DialogDescription>Yeh kaam sirf aap khud kar sakte ho. PIN daal kar pakka karo.</DialogDescription></DialogHeader>
    <ul className="account-delete-facts" data-testid="account-delete-facts">{DELETE_FACTS.map(([k,t])=><li key={k}><b>{k}</b>{t}</li>)}</ul>
    <label className="account-delete-pin" htmlFor="account-delete-pin">Apna 4 ank ka PIN</label>
    <Input id="account-delete-pin" inputMode="numeric" autoComplete="current-password" type="password" maxLength={4} value={pin} onChange={e=>setPin(e.target.value.replace(/\D/g,'').slice(0,4))} data-testid="account-delete-pin"/>
    {error&&<p role="alert" className="account-delete-error" data-testid="account-delete-error">{error}</p>}
    <DialogFooter><Button variant="ghost" disabled={busy} onClick={()=>setOpen(false)} data-testid="account-delete-cancel">Nahi, rehne do</Button><Button variant="destructive" disabled={busy||pin.length!==4} onClick={run} data-testid="account-delete-confirm">{busy?'Delete ho raha hai…':'Haan, delete karo'}</Button></DialogFooter>
   </DialogContent>
  </Dialog>
 </section>;
}
