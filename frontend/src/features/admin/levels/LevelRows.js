// Level aur Tags: one row for each home of a question. A home with a switch shows its counts and, on a press, the questions that show "Medium" and why.
import React,{useEffect,useState} from 'react';
import {ChevronDown,Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {Switch} from '../../../components/ui/switch';
import {fmtIST} from '../../../components/master/MasterShared';
import {HOME_EXAM} from '../../../lib/exams';

const n=v=>(v||0).toLocaleString('en-IN');

function MediumList({home,reasons}){
 const [reason,setReason]=useState(''),[page,setPage]=useState(1),[d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let live=true;setD(null);
  api(`/admin/levels/${HOME_EXAM}/medium?home=${home}&reason=${reason}&page=${page}`).then(x=>{if(live){setD(x);setError('');}}).catch(e=>{if(live)setError(e.message);});
  return()=>{live=false;};},[home,reason,page]);
 const pick=k=>{setReason(k);setPage(1);};
 return <div className="lt-medium" data-testid={'level-medium-'+home}>
  <p className="lt-sub">Yeh list sirf aapke liye hai. Students ko in sawaalon par sirf "Medium" dikhta hai, koi nishaan nahi.</p>
  <div className="lt-pills"><button type="button" className={reason?'':'is-on'} onClick={()=>pick('')} data-testid={`level-medium-${home}-reason-all`}>Sab</button>
   {reasons.map(r=><button key={r.code} type="button" className={reason===r.code?'is-on':''} onClick={()=>pick(r.code)} data-testid={`level-medium-${home}-reason-${r.code}`}>{r.say} ({n(r.n)})</button>)}</div>
  {error&&<p className="admin-note error" data-testid={'level-medium-error-'+home}>{error}</p>}
  {!d&&!error&&<p className="lt-sub"><Loader2 size={14} className="spin" aria-hidden="true"/> …</p>}
  {d&&<><ul className="lt-items">{d.items.map((x,i)=><li key={i} data-testid={`level-medium-${home}-item-${i}`}>
     <strong>{x.where}{x.subject?' · '+x.subject:''}</strong>{x.address&&<small>{x.address}</small>}<span>{x.say}</span></li>)}</ul>
   <div className="lt-pager"><button type="button" disabled={page<=1} onClick={()=>setPage(p=>p-1)} data-testid={`level-medium-${home}-prev`}>Pichhe</button>
    <span data-testid={`level-medium-${home}-total`}>{n(d.total)} sawaal · page {page}</span>
    <button type="button" disabled={page*d.page_size>=d.total} onClick={()=>setPage(p=>p+1)} data-testid={`level-medium-${home}-next`}>Aage</button></div></>}
 </div>;
}

function Counts({h}){
 if(!h.questions)return <p className="lt-line" data-testid={'level-counts-'+h.key}>{h.key==='aits'?'Abhi koi AITS paper Jod mein nahi hai. Paper upload aur "Jod banao" ke baad yahan ginti aayegi.':h.key==='high_chance'?'High chance ki list abhi khaali hai (Super Admin › High chance).':h.key==='shift'?(h.papers?`${n(h.papers)} Live paper, kisi par level sheet nahi lagi: inka level students ke result se (aaj jaisa). Sheet: Master › JEE Main › 2027 Jan Attempt › paper ki row › Level sheet.`:'Abhi koi 2027 Jan Attempt paper Live nahi hai.'):'Abhi koi Live chapter-wise test nahi hai.'}</p>;
 return <p className="lt-line" data-testid={'level-counts-'+h.key}>
  <b data-testid={'level-card-'+h.key}>{n(h.card)}</b> sawaal ka level {h.key==='high_chance'?'tags sheet ke score se':h.key==='shift'?'paper ki level sheet se':'card se'} · <b data-testid={'level-medium-count-'+h.key}>{n(h.medium)}</b> "Medium" maane gaye
  {h.key==='aits'&&<> · <b data-testid="level-aits-missing">{h.mocks_total-h.mocks_site}</b> mock abhi website par nahi</>}
  {h.key==='chapters'&&<> · {n(h.tests)} Live chapter test</>}
  {h.key==='shift'&&<> · {n(h.papers)} Live paper, <b data-testid="level-shift-no-sheet">{n(h.no_sheet)}</b> bina sheet (students ke result se)</>}</p>;
}

export function HomeRow({h,saving,flip}){
 const [open,setOpen]=useState(false);
 if(!h.switch)return <li className="lt-row" data-testid={'level-row-'+h.key}>
  <div className="lt-row-head"><div className="lt-row-name"><strong>{h.name}</strong><span className="lt-source" data-testid={'level-source-'+h.key}>{h.source}</span></div>
   <span className="lt-badge" data-testid={'level-noswitch-'+h.key}>{h.phase?'Phase '+h.phase:'Switch nahi'}</span></div>
  <p className="lt-line" data-testid={'level-line-'+h.key}>{h.line}</p></li>;
 return <li className={'lt-row'+(h.on?' is-on':'')} data-testid={'level-row-'+h.key}>
  <div className="lt-row-head"><div className="lt-row-name"><strong>{h.name}</strong><span className="lt-source" data-testid={'level-source-'+h.key}>{h.source}</span></div>
   <label className="lt-switch"><span data-testid={'level-state-'+h.key}>{h.on?'On':'Off'}</span>
    <Switch checked={h.on} disabled={!!saving} onCheckedChange={v=>flip(h.key,v)} aria-label={h.name+' ka level switch'} data-testid={'level-switch-'+h.key}/></label></div>
  <Counts h={h}/>
  {h.key==='chapters'&&h.jod.chapter>0&&<p className="lt-sub" data-testid="level-chapters-jod">Jod mein chapter-wise ke {n(h.jod.chapter)} sawaal hain (Draft samet); {n(h.jod.card)} par card judta hai.</p>}
  <p className="lt-sub" data-testid={'level-last-'+h.key}>{h.at?`Aakhri badlaav: ${h.on?'On':'Off'} · ${h.by||'Owner'} · ${fmtIST(h.at)}`:'Abhi tak kisi ne nahi badla (Off).'}</p>
  {h.medium>0&&<button type="button" className="lt-more" aria-expanded={open} onClick={()=>setOpen(v=>!v)} data-testid={'level-medium-toggle-'+h.key}><ChevronDown size={15} aria-hidden="true"/>{n(h.medium)} "Medium" maane gaye sawaal aur wajah</button>}
  {open&&<MediumList home={h.key} reasons={h.reasons}/>}
 </li>;
}

// "Tags students ko": the tags door (topic, sub-topic, concept, type, skill, source, 3 notes) for students and the app. Off as it starts.
export function TagsRow({t,saving,flip}){
 return <div className={'lt-row lt-tags'+(t.on?' is-on':'')} data-testid="level-row-tags">
  <div className="lt-row-head"><div className="lt-row-name"><strong>Tags students ko</strong><span className="lt-source">Card se (Excel): topic, sub-topic, concept, type, skill, source aur 3 note</span></div>
   <label className="lt-switch"><span data-testid="level-state-tags">{t.on?'On':'Off'}</span>
    <Switch checked={t.on} disabled={!!saving} onCheckedChange={v=>flip('tags',v)} aria-label="Tags students ko ka switch" data-testid="level-switch-tags"/></label></div>
  <p className="lt-line" data-testid="level-line-tags">AITS aur chapter-wise ke sawaalon par, wahi card jisse level aata hai. AITS ke din ke tag us din ka result khulne ke baad hi; score ka number kabhi nahi jata. Pehle ek TEST paper par dekhiye.</p>
  <p className="lt-sub" data-testid="level-last-tags">{t.at?`Aakhri badlaav: ${t.on?'On':'Off'} · ${t.by||'Owner'} · ${fmtIST(t.at)}`:'Abhi tak kisi ne nahi badla (Off).'}</p>
 </div>;
}
