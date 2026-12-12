// Matched › Yaad › Card ki Excel: all cards, one section or one upload out (the address filled in); the filled sheet back, checked first,
// then "Lagao"; per upload what is still empty, with the price of reading it and "AI se padhwayein" (money only on the owner's press).
import React,{useCallback,useEffect,useRef,useState} from 'react';
import {Download,Upload,Loader2,Search} from 'lucide-react';
import {toast} from 'sonner';
import {api,post,downloadFile} from '../../../lib/api';
import {Ask} from './YaadPadhai';
import {SERIES_SECTION} from '../../../lib/examProfile';

const SECTIONS=[SERIES_SECTION,'PYQ','High Chance','Chapter-wise','Bloodline','Wing Fire','Mocks'];
const tid=s=>s.replace(/[^A-Za-z0-9]+/g,'-');
const sheet=(unit,section,label)=>downloadFile('/admin/matched/card-sheet.xlsx?'+new URLSearchParams({unit:unit||'',section:section||''}),
 'Cards_'+(label||'sab').replace(/[^A-Za-z0-9]+/g,'_').slice(0,60)+'.xlsx').catch(()=>toast.error('Sheet nahi bani. Dobara dabaiye.'));

function Back({onChanged}){
 const [file,setFile]=useState(null),[check,setCheck]=useState(null),[busy,setBusy]=useState(false),ref=useRef(null);
 const send=async dry=>{setBusy(true);try{const f=new FormData();f.append('file',file);const r=await api('/admin/matched/card-sheet?dry='+dry,{method:'POST',body:f});
  if(dry)setCheck(r);else{toast.success(r.message);setCheck(null);setFile(null);if(ref.current)ref.current.value='';onChanged&&onChanged();}}
  catch(e){toast.error(e.message);setCheck(null);}finally{setBusy(false);}};
 return <div className="mt-row" data-testid="card-sheet-back">
  <label className="ch-muted cs-file" style={{fontSize:13}}>Bhari sheet: <input ref={ref} type="file" accept=".xlsx" onChange={e=>{setFile(e.target.files[0]||null);setCheck(null);}} data-testid="card-sheet-file"/></label>
  <button type="button" disabled={!file||busy} onClick={()=>send(true)} data-testid="card-sheet-check">{busy?<Loader2 size={14} className="spin"/>:<Upload size={14}/>}Jaancho</button>
  {check&&<><span className="ch-muted" style={{flexBasis:'100%',fontSize:13}} data-testid="card-sheet-check-result">{check.message}</span>
   {check.changed>0&&<button type="button" className="ch-btn" disabled={busy} onClick={()=>send(false)} data-testid="card-sheet-apply">Lagao</button>}</>}
 </div>;
}

function Uploads({stamp,onChanged}){
 const [d,setD]=useState(null),[q,setQ]=useState(''),[error,setError]=useState('');
 const load=useCallback(()=>api('/admin/matched/card-sheet/uploads?q='+encodeURIComponent(q)).then(x=>{setD(x);setError('');}).catch(e=>setError(e.message)),[q]);
 useEffect(()=>{const t=setTimeout(load,300);return ()=>clearTimeout(t);},[load,stamp]);
 const read=async unit=>{try{const r=await post('/admin/matched/card-sheet/uploads/read',{unit,confirm:true});toast.success(r.message);load();onChanged&&onChanged();}catch(e){toast.error(e.message);}};
 return <div data-testid="card-sheet-uploads">
  <div className="mt-row"><b style={{fontSize:14}}>Upload ke hisaab se</b>
   <label className="mt-row" style={{gap:4}}><Search size={14}/><input value={q} onChange={e=>setQ(e.target.value)} placeholder="naam se dhundho" maxLength={60} data-testid="card-sheet-uploads-search"/></label></div>
  {error&&<p className="ch-muted">{error}</p>}
  {!d?<p className="ch-muted"><Loader2 size={14} className="spin"/>Load ho raha hai…</p>:!d.items.length?<p className="ch-muted" data-testid="card-sheet-uploads-empty">Koi upload nahi mila.</p>:
   <ul className="bank-rows">{d.items.map(x=><li key={x.unit} className="bank-q" data-testid={'card-sheet-upload-'+tid(x.unit)}>
    <div className="bank-main"><b>{x.title||x.unit}</b> <small className="bank-more">· {x.section} · {x.cards} card · {x.missing?`${x.missing} mein khaane baaki`:'sab poore'}</small></div>
    <button type="button" onClick={()=>sheet(x.unit,'',x.title)} data-testid={'card-sheet-upload-download-'+tid(x.unit)}><Download size={14}/>Sheet</button>
    {x.to_read>0&&<Ask id={'card-sheet-upload-read-'+tid(x.unit)} label={`${x.to_read} AI se padhwayein?`} est={x.estimate} onYes={()=>read(x.unit)}/>}
   </li>)}</ul>}
 </div>;
}

export default function YaadSheet({stamp,onChanged}){
 const [section,setSection]=useState('');
 return <section className="ch-card" style={{marginTop:14}} data-testid="card-sheet">
  <h4 className="yc-h" style={{marginTop:0}}>Card ki Excel sheet</h4>
  <p className="ch-muted" style={{fontSize:12.5}}>Sheet mein har sawaal ka pata pehle se bhara hai. Chapter, tags, score ya level bhar kar wapas daaliye: sirf badla hua khaana card mein jata hai, khaali khaana kuch nahi hatata. Aapka apna "Badlo" sheet se upar rehta hai.</p>
  <div className="mt-row"><select value={section} onChange={e=>setSection(e.target.value)} data-testid="card-sheet-section"><option value="">Saare cards</option>{SECTIONS.map(s=><option key={s} value={s}>{s}</option>)}</select>
   <button type="button" className="ch-btn" onClick={()=>sheet('',section,section)} data-testid="card-sheet-download"><Download size={14}/>Excel download</button></div>
  <Back onChanged={onChanged}/>
  <Uploads stamp={stamp} onChanged={onChanged}/>
 </section>;
}
