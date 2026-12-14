// Super Admin › Brand (owner only, read-only): the colour board, the logos and the side-by-side sheet (before = JeeLive look, after = NeetLive), with a PDF download.
import React,{useEffect,useMemo,useState} from 'react';
import {Download,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import {Button} from '../../components/ui/button';
import '../../brand-page.css';

const Swatch=({c})=><li className="bp-swatch" data-testid={`brand-colour-${c.name.split(' ')[0].toLowerCase()}`}>
  <span style={{background:c.light}} title={c.light}/><span style={{background:c.dark}} title={c.dark}/>
  <b>{c.name}</b><small>{c.light} · {c.dark}</small></li>;

// Retries a picture a few times with a growing wait, then shows a plain placeholder.
const Shot=({src,alt,id})=>{
  const [n,setN]=useState(0);
  if(n>4)return <p className="bp-none" data-testid={`${id}-failed`}>Picture load nahi hui</p>;
  return <img src={n?`${src}?try=${n}`:src} alt={alt} loading="lazy" data-testid={id} onError={()=>setTimeout(()=>setN(k=>k+1),600*(n+1))}/>;
};

const Pair=({r})=><figure className="bp-pair" data-testid={`brand-pair-${r.name.replace('.jpg','')}`}>
  <figcaption>{r.screen} · {r.width} px · {r.mode}</figcaption>
  <div>{['before','after'].map(s=>r[s]
    ?<Shot key={s} src={`${process.env.REACT_APP_BACKEND_URL}/api/admin/brand/picture/${s}/${r.name}`} alt={`${r.screen} ${s}`} id={`brand-pair-${s}-${r.name.replace('.jpg','')}`}/>
    :<p key={s} className="bp-none">{s === 'after' ? 'After picture abhi nahi' : 'Before picture nahi'}</p>)}</div>
</figure>;

export default function AdminBrand(){
  usePageTitle('Brand');
  const [data,setData]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[mode,setMode]=useState('all');
  useEffect(()=>{api('/admin/brand').then(setData).catch(e=>setError(e.message));},[]);
  const rows=useMemo(()=>(data?.rows||[]).filter(r=>mode==='all'||r.mode===mode),[data,mode]);
  const pdf=async()=>{setBusy(true);try{await downloadFile('/admin/brand/sheet.pdf','NeetLive-brand-sheet.pdf');}catch(e){toast.error(e.message);}finally{setBusy(false);}};
  if(error)return <ErrorBox error={error}/>;
  if(!data)return <div className="bp-wait" data-testid="brand-loading"><Loader2 className="animate-spin"/> Brand page khul raha hai…</div>;
  return <section className="bp-page" data-testid="brand-page">
    <header className="bp-head"><div><h1>Brand</h1><p>Sirf dekhne ke liye. Rang, logo aur pehle / ab ki tasveerein ek jagah.</p></div>
      <Button onClick={pdf} disabled={busy} data-testid="brand-download-pdf">{busy?<Loader2 className="animate-spin"/>:<Download/>} Download PDF</Button></header>
    <h2>Colour board <small>light · dark</small></h2>
    <ul className="bp-board" data-testid="brand-colour-board">{data.colours.map(c=><Swatch key={c.name} c={c}/>)}</ul>
    <h2>Logos</h2>
    <ul className="bp-logos" data-testid="brand-logos">{data.logos.map(l=><li key={l}><img src={l} alt={l.split('/').pop()}/><small>{l.split('/').pop()}</small></li>)}</ul>
    <h2>Side by side <small>{data.pairs} jode · left pehle (purana look), right ab (naya look)</small></h2>
    <div className="bp-filter" role="tablist">{['all','light','dark'].map(m=><button key={m} role="tab" aria-selected={mode===m} className={mode===m?'is-on':''} onClick={()=>setMode(m)} data-testid={`brand-filter-${m}`}>{m==='all'?'Sab':m}</button>)}</div>
    <div className="bp-sheet" data-testid="brand-sheet">{rows.map(r=><Pair key={r.name} r={r}/>)}</div>
  </section>;
}
