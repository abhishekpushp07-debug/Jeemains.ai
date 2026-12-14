// Matched › Yaad › Card ke khaane: every database card's fields from what the website already holds (sheets, readings already paid
// for). "Card banao" builds them with no AI and no money; per section: cards, full, and which field is still empty; where each came from.
import React,{useCallback,useEffect,useState} from 'react';
import {Loader2,Layers} from 'lucide-react';
import {toast} from 'sonner';
import {api,post} from '../../../lib/api';
import {say} from './yaadSay';
import YaadCardList from './YaadCardList';
import YaadPadhai from './YaadPadhai';
import YaadSheet from './YaadSheet';
import YaadStudents from './YaadStudents';

const slug=s=>s.toLowerCase().replace(/\s+/g,'-');

function Sources({src}){
 const line=(name,m)=><p className="ch-muted" style={{fontSize:12.5,margin:'2px 0'}} data-testid={'yaad-cards-from-'+name}>
  {name==='tags'?'Tags':name==='level'?'Level':'Chapter'} kahan se: {Object.entries(m||{}).sort((a,b)=>b[1]-a[1]).map(([k,n])=>`${say(k)} ${n}`).join(' · ')||'—'}</p>;
 return <div>{['tags','level','chapter'].map(k=><React.Fragment key={k}>{line(k,src[k])}</React.Fragment>)}</div>;
}

function Table({rows}){
 return <div className="mt-scroll"><table className="mt-table" data-testid="yaad-cards-table"><thead><tr><th>Section</th><th>Card</th><th>Poore</th>
  <th>Raasta khaali</th><th>Tags khaali</th><th>Level khaali</th></tr></thead>
  <tbody>{rows.map(r=><tr key={r.section} data-testid={'yaad-cards-row-'+slug(r.section)}><td>{r.section}</td><td>{r.cards}</td><td>{r.full}</td>
   <td>{r.path}</td><td>{r.tags}</td><td>{r.level}</td></tr>)}</tbody></table></div>;
}

export default function YaadCards(){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState(''),[stamp,setStamp]=useState(0);
 const load=useCallback(()=>api('/admin/matched/yaad/cards').then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[]);
 useEffect(()=>{load();},[load]);
 const build=async()=>{setBusy(true);try{const r=await post('/admin/matched/yaad/cards/build',{});setD(r);setStamp(Date.now());toast.success(r.message);}catch(e){toast.error(e.message);}finally{setBusy(false);}};
 if(!d)return <p className="ch-muted" data-testid="yaad-cards-loading">{error||<><Loader2 size={14} className="spin"/>Card ke khaane load ho rahe hain…</>}</p>;
 const t=d.total;
 return <section style={{marginTop:18}} data-testid="yaad-cards">
  <div className="mt-row"><h3 className="ch-h2" style={{fontSize:16}}>Card ke khaane · {d.pack.name} pack (v{d.pack.version})</h3>
   <button type="button" className="ch-btn" disabled={busy} onClick={build} data-testid="yaad-cards-build">{busy?<Loader2 size={14} className="spin"/>:<Layers size={14}/>}Card banao (bina paisa)</button></div>
  <p className="ch-muted" data-testid="yaad-cards-total">{t.cards} card · {t.full} poore · {t.cards-t.full} mein khaane baaki (raasta {t.path} · tags {t.tags} · level {t.level})
   {t.unfilled?` · ${t.unfilled} abhi bane nahi`:''}{d.filled_at?` · aakhri baar ${new Date(d.filled_at*1000).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}`:' · abhi tak bane nahi'}</p>
  <Table rows={d.sections}/>
  <Sources src={d.sources||{}}/>
  <p className="ch-muted" style={{fontSize:12}} data-testid="yaad-cards-note">Ek jaisa sawaal kai sections mein ho to ek hi card. Pehle aapka badlaav, phir aapki sheet, phir AI ki padhai — AI sirf khaali khaane bharta hai, aur sirf aapke kehne par padhta hai.</p>
  <YaadPadhai onChanged={()=>{load();setStamp(Date.now());}}/>
  <YaadSheet stamp={stamp} onChanged={()=>{load();setStamp(Date.now());}}/>
  <YaadStudents stamp={stamp}/>
  <YaadCardList stamp={stamp}/>
 </section>;
}
