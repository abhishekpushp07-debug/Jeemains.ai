// Matched › Yaad › Database ki padhai: after this deployment it runs by itself (yaad_auto: a 100-card mixed sample, the machine's five
// checks, then the whole at the pace to 20 Dec); the owner can still stop, carry on or read a sample by hand. Stops on its own after
// 3 useless replies or at the money cap.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Play,Square,RotateCcw} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,put} from '../../../lib/api';
import {YaadAuto} from './YaadAuto';
import {YaadControl} from './YaadControl';

const STATE={running:'chal rahi hai',done:'poori',stopped:'ruki',paused:'thami (seema / AITS pehle)'};
const KIND={sample:'100 ka namoona',full:'poora database',retry:'ruke card dobara',some:'ek upload ke card'};
const money=x=>'$'+Number(x||0).toFixed(2);
const mins=s=>s<60?`${s} s`:`${Math.floor(s/60)} min ${s%60} s`;

export function Ask({label,est,disabled,onYes,id}){
 const [sure,setSure]=useState(false);
 if(!sure)return <button type="button" className="ch-btn" disabled={disabled} onClick={()=>setSure(true)} data-testid={id}><Play size={14}/>{label}</button>;
 return <span className="mt-row" data-testid={id+'-confirm'}>~{money(est.cost)} (zyada se zyada {money(est.cap)}) lagega.
  <button type="button" className="ch-btn" onClick={()=>{setSure(false);onYes();}} data-testid={id+'-yes'}>Haan, shuru karo</button>
  <button type="button" onClick={()=>setSure(false)} data-testid={id+'-no'}>Nahi</button></span>;
}

function Run({r,busy,act}){
 if(!r)return <p className="ch-muted" data-testid="padhai-run">Abhi tak koi padhai nahi chali.</p>;
 const live=r.state==='running'&&busy;
 return <div className="yc-view" data-testid="padhai-run">
  <p style={{margin:0}}><b>{KIND[r.kind]||r.kind}</b> · <span data-testid="padhai-run-state">{STATE[r.state]||r.state}</span></p>
  <p className="ch-muted" style={{margin:0}} data-testid="padhai-run-counts">Padhe {r.read} / {r.cards} · picture nahi mili {r.held} · nahi padh saka {r.failed} · AI calls {r.calls} · kharcha {money(r.cost)} · samay {mins(r.seconds||0)}{r.read?` (~${Math.round((r.seconds||0)/r.read)} s ek card)`:''}</p>
  {r.note&&<p className="mt-note" data-testid="padhai-run-note">{r.note}</p>}
  <div className="mt-row">{live?<button type="button" onClick={()=>act('/admin/matched/yaad/padhai/stop',{})} data-testid="padhai-stop"><Square size={14}/>Roko</button>
   :r.state!=='done'&&<button type="button" className="ch-btn" onClick={()=>act('/admin/matched/yaad/padhai/start',{kind:'resume',confirm:true})} data-testid="padhai-resume"><Play size={14}/>Aage chalao</button>}</div>
 </div>;
}

export default function YaadPadhai({onChanged}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 const load=useCallback(()=>api('/admin/matched/yaad/padhai').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 useEffect(()=>{if(!d?.busy)return undefined;const t=setInterval(load,5000);return()=>clearInterval(t);},[d?.busy,load]);
 const act=async(path,body)=>{try{const r=await post(path,body);setD(r);toast.success(r.message);onChanged&&onChanged();load();}catch(e){toast.error(e.message);}};
 const set=async body=>{try{const r=await put('/admin/matched/yaad/padhai/control',body);setD(r);toast.success(r.message);onChanged&&onChanged();}catch(e){toast.error(e.message);}};
 if(!d)return <p className="ch-muted" data-testid="padhai-loading">{error||<><Loader2 size={14} className="spin"/>Load ho raha hai…</>}</p>;
 const s=d.estimate.sample,f=d.estimate.full,running=d.busy||!d.control?.on;
 return <section style={{marginTop:18}} data-testid="padhai">
  <h3 className="ch-h2" style={{fontSize:16}}>Database ki padhai · apne aap, machine ki jaanch ke saath (paisa lagta hai)</h3>
  <YaadControl c={d.control} set={set}/>
  <YaadAuto a={d.auto}/>
  <p className="ch-muted" data-testid="padhai-rate">Padhne wala: {d.model} · ek card ~{money(d.rate.cost)} aur ~{d.rate.seconds} s ({d.rate.from==='measured'?`${d.rate.read} padhe card ki asli ginti se`:'1 sawaal ki jaanch se — andaaza, naap nahi'}) · roz ki seema {d.a_day} calls (aaj {d.today.taken||d.today.calls||0} lage)</p>
  <p className="ch-muted" data-testid="padhai-todo">Khaane baaki wale card: {d.todo} · ruke: {d.failed} nahi padh saka, {d.held} picture nahi mili</p>
  <div className="mt-row" data-testid="padhai-sample">
   <Ask id="padhai-sample-start" label="100 ka namoona padho" est={s} disabled={running||!d.can.sample} onYes={()=>act('/admin/matched/yaad/padhai/start',{kind:'sample',confirm:true})}/>
   <span className="ch-muted">{s.cards} card · ~{money(s.cost)} · ~{s.minutes} min</span></div>
  <p className="ch-muted" data-testid="padhai-sample-review">Namoona: {d.sample.cards?`${d.sample.ok} theek · ${d.sample.bad} galat / ${d.sample.cards} (kam se kam ${d.need_ok} theek chahiye — "Card dekho" mein "Namoona" chuniye)`:'abhi nahi padha'}</p>
  <div className="mt-row" data-testid="padhai-full">
   <Ask id="padhai-full-start" label="Poora padho" est={f} disabled={running||!d.can.full} onYes={()=>act('/admin/matched/yaad/padhai/start',{kind:'full',confirm:true})}/>
   <span className="ch-muted">{f.cards} card · ~{money(f.cost)} · ~{f.minutes} min · roz ki seema se ~{f.days} din{!d.can.full&&d.why_not_full?` · ${d.why_not_full}`:''}</span></div>
  {(d.failed+d.held)>0&&<div className="mt-row"><button type="button" disabled={running} onClick={()=>act('/admin/matched/yaad/padhai/retry',{ids:[]})} data-testid="padhai-retry-all"><RotateCcw size={14}/>Saare ruke card dobara padho</button></div>}
  <Run r={d.run} busy={d.busy} act={act}/>
 </section>;
}
