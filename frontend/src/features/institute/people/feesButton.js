import React,{lazy,Suspense,useState} from 'react';
import {IndianRupee} from 'lucide-react';
import {Button} from '../../../components/ui/button';

const StudentFees=lazy(()=>import('../fees/StudentFees'));

// A student row's Fees button (owners and managers, while Super Admin's "Fees and receipts" switch is On). The dialog loads only when opened.
export function FeesButton({iid,member,on}){
 const [open,setOpen]=useState(false);
 if(!on)return null;
 return <><Button size="sm" variant="ghost" onClick={()=>setOpen(true)} data-testid={'member-fees-'+member.user_id}><IndianRupee size={15}/>Fees</Button>
  {open&&<Suspense fallback={null}><StudentFees iid={iid} sid={member.user_id} name={member.name} onClose={()=>setOpen(false)}/></Suspense>}</>;
}
