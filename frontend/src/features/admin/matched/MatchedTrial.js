// Matched › Real papers › trial: the owner's one-paper paid reading. Reads only (no AITS card, no matching); shows time, calls, money
// and how many questions are ready for a Google page.
import {nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Loader2,Play} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';

const STATE={running:'chal raha hai',done:'poora hua',stopped:'ruk gaya'};
const HELD={stem:'sawaal ke shabd adhoore',options:'options adhoore',solution:'hal nahi',key:'AI ka jawab key se alag',problems:'AI ne dikkat batayi',bonus:'bonus sawaal',unread:'nahi padha'};
const MISS={'ValueError:picture':'sawaal ki tasveer nahi aayi','ValueError:fingerprint':'AI ka jawab adhoora','ValueError:paths':'chapter nahi mila'};
const mins=s=>s>=60?`${Math.floor(s/60)} min ${s%60} s`:`${s||0} s`;
const list=(o,names)=>Object.entries(o||{}).map(([k,n])=>`${names[k]||k} ${n}`).join(' · ');

function Report({r,name}){
 if(!r?.paper)return null;
 const g=r.gate;
 return <div className="mt-note" data-testid="matched-trial-report">
  <p><b>{name||r.paper}</b> · <span data-testid="matched-trial-state">{STATE[r.state]||r.state}</span></p>
  <p data-testid="matched-trial-counts">Padhe {r.read} / {r.todo} · nahi padh saka {r.failed} · AI calls {r.calls} · kharcha ${(r.cost||0).toFixed(2)} · samay {mins(r.seconds)}{r.read?` (~${Math.round(r.seconds/r.read)} s ek sawaal)`:''}</p>
  {g&&<p data-testid="matched-trial-gate">Is paper ke padhe sawaal mein Google page ke liye taiyaar: {g.ready}{list(g.held,HELD)?` · ruke: ${list(g.held,HELD)}`:''}{list(g.misses,MISS)?` · nahi padhe: ${list(g.misses,MISS)}`:''}</p>}
  {r.note&&<p data-testid="matched-trial-note">{r.note}</p>}
 </div>;
}

export function MatchedTrial({items}){
 const [d,setD]=useState(null),[pick,setPick]=useState(''),[busy,setBusy]=useState(false),[tick,setTick]=useState(0);
 useEffect(()=>{api('/admin/matched/trial').then(setD).catch(e=>toast.error(e.message));},[tick]);
 const running=d?.report?.state==='running';
 useEffect(()=>{if(!running)return undefined;const t=setTimeout(()=>setTick(x=>x+1),5000);return()=>clearTimeout(t);},[d,running]);
 if(!d)return null;
 const rows=items.filter(p=>d.papers[p.set_id]).map(p=>({...p,...d.papers[p.set_id]}));
 const name=id=>(items.find(p=>p.set_id===id)||{}).title;
 const start=async()=>{setBusy(true);try{setD(await post('/admin/matched/trial',{paper:pick}));toast.success('AI padh raha hai');}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 return <section className="ch-card" data-testid="matched-trial">
  <h2 className="ch-h2">Ek paper padho (trial)</h2>
  <p className="ch-muted">AI ({d.model}) sirf is paper ke sawaal padhta hai: sawaal, options, hal aur chapter. {nl('AITS cards aur jodiyan nahi.')} Jo sawaal pehle padhe ja chuke, dobara nahi padhe jaate. Paid AI: preview mein ek sawaal par lagbhag $0.12 aur 20 second lage, to 75 sawaal par lagbhag $9 aur 30 minute. 3 jawab lagatar bekaar aaye to AI khud ruk jaata hai.</p>
  <div className="mt-row">
   <label className="ch-admin-field"><span>Paper</span>
    <select value={pick} onChange={e=>setPick(e.target.value)} data-testid="matched-trial-paper"><option value="">Paper chuniye</option>
     {rows.map(p=><option key={p.set_id} value={p.set_id} disabled={!p.todo}>{p.title} · padhe {p.read}/{p.total}{p.todo?` · baaki ${p.todo}`:''}</option>)}</select></label>
   <button type="button" className="ch-btn" disabled={!pick||busy||d.busy} onClick={start} data-testid="matched-trial-start">{busy||running?<Loader2 size={15} className="spin"/>:<Play size={15}/>}Padhna shuru karo</button>
  </div>
  {pick&&d.price&&!d.price.papers?.[pick]&&<p className="ch-muted" data-testid="matched-trial-price">Daam pehle: is paper ke sawaal abhi line mein nahi; padhne ko kuch nahi, kharcha 0.</p>}
  {pick&&d.price?.papers?.[pick]&&<p className="ch-muted" data-testid="matched-trial-price">Daam pehle: {d.price.papers[pick].questions} sawaal × {d.price.calls_per_question} AI calls = {d.price.papers[pick].calls} calls{d.price.papers[pick].cost!=null?` · lagbhag $${d.price.papers[pick].cost.toFixed(2)} (pichhli trial se)`:' · asli daam pehli trial ke baad dikhega'}</p>}
  {d.busy&&!running&&<p className="ch-muted" data-testid="matched-trial-busy">AI abhi doosra kaam kar raha hai. Thodi der baad dabaiye.</p>}
  <Report r={d.report} name={name(d.report?.paper)}/>
 </section>;
}
