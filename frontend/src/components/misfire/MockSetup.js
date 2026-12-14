import React,{useRef,useState} from 'react';
import {useNavigate} from 'react-router-dom';
import {Loader2,Sparkles} from 'lucide-react';
import {SUBJECTS,minutesFor,timeLabel,uuid} from '../../lib/choice';
import {makeMock,sumOf} from '../../lib/misfireMock';
import {MockSubject} from './MockSubject';

import {PROFILE} from '../../lib/examProfile';
const ZERO=Object.fromEntries(PROFILE.subjects.map(s=>[s,0]));

/** Make a mock: counts and chapters; a new request_key whenever they change, the same one when a failed press is retried. */
export function MockSetup({home}){
 const nav=useNavigate(),key=useRef(uuid());
 const [counts,setCounts]=useState(ZERO),[chapters,setChapters]=useState({}),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const changed=()=>{key.current=uuid();setError('');};
 const setN=(s,n)=>{setCounts(c=>({...c,[s]:Math.max(0,n)}));changed();};
 const toggle=(s,name)=>{setChapters(c=>{const x=c[s]||[];return {...c,[s]:x.includes(name)?x.filter(v=>v!==name):[...x,name]};});changed();};
 const total=sumOf(counts),full=home.made_today>=home.daily_limit;
 async function make(){
  setBusy(true);setError('');
  try{
   const body={counts,chapters:Object.fromEntries(SUBJECTS.filter(s=>counts[s]&&(chapters[s]||[]).length).map(s=>[s,chapters[s]]))};
   const r=await makeMock(body,key.current);
   nav('/sets/'+r.set_id,{state:{returnTo:'/misfire?tab=mock'}});
  }catch(e){setError(e.message);setBusy(false);}
 }
 return <section className="mk-setup" data-testid="mock-setup">
  <h2 className="mk-h2">Naya Misfire Mock</h2>
  <p className="mf-muted">Har subject mein {PROFILE.per_subject} tak sawaal, sirf aapke khule Misfire sawaalon se. Har sahi jawab "Samajh gaya" mein chala jayega.</p>
  {home.subjects.map(s=><MockSubject key={s.name} s={s} n={counts[s.name]} setN={n=>setN(s.name,n)} picked={chapters[s.name]||[]} toggle={name=>toggle(s.name,name)}/>)}
  <div className="mk-total" data-testid="mock-total"><b data-testid="mock-total-questions">{total} sawaal</b><span data-testid="mock-total-minutes">{timeLabel(minutesFor(counts,home.minutes_per_question))}</span>
   <small>+4 sahi · −1 galat · jitne khule hain, utne hi milenge</small></div>
  {error&&<p className="mf-bad" role="alert" data-testid="mock-error">{error}</p>}
  <div className="mf-actions">
   <button type="button" className="mf-btn" disabled={busy||!total||full} onClick={make} data-testid="mock-make">{busy?<Loader2 size={16} className="spin"/>:<Sparkles size={16}/>}Mock banao</button>
   <span className="mf-muted" data-testid="mock-today">Aaj {home.made_today} / {home.daily_limit} mock bane</span>
  </div>
 </section>;
}
