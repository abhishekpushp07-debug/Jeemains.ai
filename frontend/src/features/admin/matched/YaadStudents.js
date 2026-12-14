// Phase 2: "AI wale level aur tags students ko" — Off at first. Off: only the owner's and sheet values can ever reach students.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Users} from 'lucide-react';
import {toast} from 'sonner';
import {api,put} from '../../../lib/api';
import {Switch} from '../../../components/ui/switch';

export default function YaadStudents({stamp}){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const load=useCallback(()=>api('/admin/matched/card-ai-students').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load,stamp]);
 const flip=async on=>{setBusy(true);try{const r=await put('/admin/matched/card-ai-students',{on});toast.success(r.message);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(!d)return <p className="ch-muted" data-testid="yaad-students-loading">{error||<><Loader2 size={14} className="spin"/>Students wala switch load ho raha hai…</>}</p>;
 const n=d.ai_filled;
 return <div className="ch-card yaad-students" data-testid="yaad-students">
  <div className="mt-row"><h4 className="ch-h2" style={{fontSize:15,display:'flex',alignItems:'center',gap:8}}><Users size={16}/>AI wale level aur tags students ko</h4>
   <Switch checked={d.on} disabled={busy} onCheckedChange={flip} aria-label="AI wale level aur tags students ko" data-testid="yaad-students-switch"/></div>
  <p className="ch-muted" data-testid="yaad-students-state"><b>{d.on?'On':'Off'}</b> · aaj {n.cards} card mein AI ka bhara level {n.level} · chapter/topic {n.path} · tags {n.tags}</p>
  <p className="ch-muted" style={{fontSize:12}} data-testid="yaad-students-note">{d.note} Abhi koi student screen card se nahi padhti; yeh switch aage ke sections ke liye pehle se lagta hai.</p>
 </div>;
}
