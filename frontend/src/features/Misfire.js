// Misfire: every wrong or skipped question from every paper, in one place. Solve again; once right, "Samajh gaya".
import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {ChevronDown,Crosshair,Loader2} from 'lucide-react';
import {api} from '../lib/api';
import {useMockHome} from '../lib/misfireMock';
import {MisfireItem} from '../components/misfire/MisfireItem';
import {ChapterReport} from '../components/misfire/ChapterReport';
import {MockTab} from '../components/misfire/MockTab';
import {Sheet,SheetContent,SheetDescription,SheetHeader,SheetTitle,SheetTrigger} from '../components/ui/sheet';
import '../misfire.css';

const TABS=[['open','Galtiyan'],['fixed','Samajh gaya'],['chapters','Chapter report'],['mock','Mock']];
const KIND={chapter:'Chapter-wise',pyq:'PYQ',series:'AITS',choice:'Student Choice',high_chance:'High chance',matched:'Matched',shift:'Shift paper',mock:'Full mock',full:'Full mock',practice:'Practice'};

function useList(status,subject,chapter,kind){
 const [d,setD]=useState(null),[items,setItems]=useState([]),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const load=useCallback(async page=>{setBusy(true);setError('');
  try{const x=await api('/my/misfire?'+new URLSearchParams({status,subject,chapter,kind,page:String(page)}));setD(x);setItems(list=>page===1?x.items:[...list,...x.items]);return x;}
  catch(e){setError(e.message);return null;}finally{setBusy(false);}},[status,subject,chapter,kind]);
 useEffect(()=>{if(status==='chapters'||status==='mock')return undefined;let live=true;
  const first=()=>load(1).then(x=>{if(live&&x?.waiting>0)setTimeout(first,2500);});first();return()=>{live=false;};},[load,status]);
 return {d,items,setItems,busy,error,more:()=>load((d?.page||1)+1)};
}

// The chapter filter as the app's bottom sheet ("Chapter chuno", 5 Dec shot); each row keeps "name (count)" as its text.
function ChapterPick({chapters,chapter,setChapter}){
 const [open,setOpen]=useState(false);const pick=v=>{setChapter(v);setOpen(false);};
 return <Sheet open={open} onOpenChange={setOpen}>
  <SheetTrigger asChild><button type="button" className="mf-select" aria-label="Chapter" data-testid="misfire-chapter-filter"><span>{chapter||'Saare chapter'}</span><ChevronDown size={16} aria-hidden="true"/></button></SheetTrigger>
  <SheetContent side="bottom" className="mf-sheet" data-testid="misfire-chapters-sheet">
   <SheetHeader className="mf-sheet-head"><SheetTitle>Chapter chuno</SheetTitle><SheetDescription className="sr-only">Ek chapter chuno; list mein sirf uske sawaal dikhenge.</SheetDescription></SheetHeader>
   <div className="mf-sheet-list">
    <button type="button" className={'mf-sheet-row'+(chapter?'':' is-on')} aria-pressed={!chapter} onClick={()=>pick('')} data-testid="misfire-chapter-all"><span>Saare chapter</span></button>
    {chapters.map((c,i)=><button type="button" key={c.name} className={'mf-sheet-row'+(chapter===c.name?' is-on':'')} aria-pressed={chapter===c.name} onClick={()=>pick(c.name)} data-testid={'misfire-chapter-'+i}><span>{c.name}</span><small><i> (</i>{c.count}<i>)</i></small></button>)}
   </div>
  </SheetContent></Sheet>;
}

function Filters({subjects,subject,setSubject,chapters,chapter,setChapter}){
 return <div className="mf-filters">
  <div className="mf-chips" role="group" aria-label="Subject">{[{name:'',label:'Sab'},...subjects.map(s=>({name:s.name,label:s.name}))].map(s=>
   <button type="button" key={s.name||'all'} className={'mf-chip'+(subject===s.name?' is-on':'')} onClick={()=>{setSubject(s.name);setChapter('');}} data-testid={'misfire-subject-'+(s.name||'all').toLowerCase()}>{s.label}</button>)}</div>
  {chapters.length>0&&<ChapterPick chapters={chapters} chapter={chapter} setChapter={setChapter}/>}
 </div>;
}

function Kinds({kinds,kind,setKind}){
 if(kinds.length<2&&!kind)return null;
 return <div className="mf-chips" role="group" aria-label="Paper ki kism">{[{kind:'',label:'Har paper'},...kinds.map(k=>({kind:k.kind,label:`${KIND[k.kind]||k.kind} (${k.count})`}))].map(k=>
  <button type="button" key={k.kind||'all'} className={'mf-chip'+(kind===k.kind?' is-on':'')} onClick={()=>setKind(k.kind)} data-testid={'misfire-kind-'+(k.kind||'all')}>{k.label}</button>)}</div>;
}

export default function Misfire(){
 const [params,setParams]=useSearchParams(),home=useMockHome(),on=home.d?.on===true;
 const [tab,setTab]=useState(params.get('tab')==='mock'?'mock':'open'),[subject,setSubject]=useState(''),[chapter,setChapter]=useState(''),[kind,setKind]=useState(''),[sum,setSum]=useState(null);
 const list=useList(tab,subject,chapter,kind);
 const counts=useCallback(()=>api('/my/misfire/summary').then(setSum).catch(()=>{}),[]);
 useEffect(()=>{counts();},[counts]);
 useEffect(()=>{if(home.d&&!on&&tab==='mock')setTab('open');},[home.d,on,tab]);
 const go=k=>{setTab(k);setChapter('');setKind('');setParams(k==='mock'?{tab:'mock'}:{},{replace:true});if(k==='mock')home.reload();};
 const changed=id=>{list.setItems(x=>x.filter(m=>m.id!==id));counts();};
 const n={open:sum?.open,fixed:sum?.fixed};
 return <div className="container page mf-page" data-testid="misfire-page">
  <header className="mf-hero"><span className="mf-hero-icon"><Crosshair size={28}/></span><div><h1 data-testid="misfire-title">Misfire</h1>
   <p>Har paper ke galat aur chhode sawaal ek jagah. Dobara solve karo; sahi ho jaye toh "Samajh gaya" dabao aur sawaal list se hat jayega.</p></div></header>
  <nav className={'mf-tabs'+(on?' has-mock':'')} role="tablist">{TABS.filter(([k])=>k!=='mock'||on).map(([k,word])=><button type="button" key={k} role="tab" aria-selected={tab===k} className={'mf-tab'+(tab===k?' is-on':'')}
   onClick={()=>go(k)} data-testid={'misfire-tab-'+k}>{word}{n[k]!=null&&<b data-testid={'misfire-count-'+k}>{n[k]}</b>}</button>)}</nav>
  {tab==='mock'?<MockTab home={home}/>:tab==='chapters'?<ChapterReport/>:<>
   <Filters subjects={(sum?.subjects||[]).filter(s=>s[tab]>0)} subject={subject} setSubject={setSubject} chapters={list.d?.chapters||[]} chapter={chapter} setChapter={setChapter}/>
   <Kinds kinds={list.d?.kinds||[]} kind={kind} setKind={setKind}/>
   {list.d?.waiting>0&&<p className="mf-muted" data-testid="misfire-waiting"><Loader2 size={14} className="spin"/>Aapke {list.d.waiting} paper abhi jud rahe hain (intezaar mein)…</p>}
   {list.error&&<p className="mf-bad" role="alert" data-testid="misfire-error">{list.error}</p>}
   {!list.d&&!list.error&&<p className="mf-muted" data-testid="misfire-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
   {list.d&&!list.items.length&&<p className="mf-empty" data-testid="misfire-empty">{tab==='open'?'Koi galti baaki nahi. Agla mock do; jo galat ya chhoot jaye, yahan aa jayega.':'Abhi tak koi sawaal "Samajh gaya" nahi hua.'}</p>}
   <div className="mf-list" data-testid="misfire-list">{list.items.map(m=><MisfireItem key={m.id} m={m} onChanged={changed}/>)}</div>
   {list.d&&list.d.page<list.d.pages&&<button type="button" className="mf-btn ghost mf-more" disabled={list.busy} onClick={list.more} data-testid="misfire-more">{list.busy?<Loader2 size={15} className="spin"/>:null}Aur dikhao</button>}
  </>}
 </div>;
}
