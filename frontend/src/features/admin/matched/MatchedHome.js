// Super Admin › Matched (AITS JEE Main): files in, dry run, apply; the 50 mocks with their matched count; cards; real papers; issues; settings.
import {nl} from '../../../lib/examProfile';
import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {usePageTitle} from '../../../lib/pageMeta';
import {ErrorBox} from '../../../components/Shared';
import MatchedUpload from './MatchedUpload';
import MatchedMocks from './MatchedMocks';
import MatchedCards from './MatchedCards';
import MatchedPapers from './MatchedPapers';
import MatchedIssues from './MatchedIssues';
import {MCQ_ONLY, PROFILE, SERIES_MOCKS} from '../../../lib/examProfile';
import MatchedSettings from './MatchedSettings';
import MatchedAits from './MatchedAits';
import MatchedLevels from './MatchedLevels';
import MatchedReview from './MatchedReview';
import MatchedRehearsal from './MatchedRehearsal';
import MatchedStudents from './MatchedStudents';
import MatchedYaad from './MatchedYaad';
import MatchedBank from './MatchedBank';
import MatchedAbhyaas from './MatchedAbhyaas';
import MatchedJanuary from './MatchedJanuary';
import MatchedExams from './MatchedExams';
import '../../../choice.css';
import '../../../matched.css';

const TABS=[['upload','Upload'],['mocks',MCQ_ONLY?`${SERIES_MOCKS} Mocks`:'50 Mocks'],['review','Jaanch'],['cards','Cards'],['papers','Real papers'],['students','Students tak'],['yaad','Yaad'],['bank','Poora database'],['january',nl('January din')],['exams','Exams'],['issues','Issues'],['settings','Settings']];

function Stats({s}){
 const c=s.cards,open=Object.values(s.issues||{}).reduce((a,b)=>a+b,0);
 const rows=[['total','Cards',c.total],['attached','Website se jude',c.attached||0],['waiting','Paper ka intezaar',c.waiting||0],['review','Lock par ruke',c.review||0],['held','Sawaal badla, card ruka',c.held||0],
  ['read','AI ne padhe',c.read||0],['issues','Khule issues',open],['ai','AI calls aaj',`${s.ai.used_today}/${s.settings.ai_daily}`]];
 return <div className="ch-admin-stats mt-stats" data-testid="matched-stats">{rows.map(([k,l,v])=><div key={k}><strong data-testid={'matched-stat-'+k}>{v}</strong><span>{l}</span></div>)}</div>;
}

export default function MatchedHome(){
 usePageTitle('Matched');
 const [params,setParams]=useSearchParams();const tab=params.get('tab')||'upload';
 const [s,setS]=useState(null),[error,setError]=useState(''),[tick,setTick]=useState(0);
 const refresh=useCallback(()=>setTick(t=>t+1),[]);
 useEffect(()=>{let live=true;api('/admin/matched/summary').then(x=>{if(live){setS(x);setError('');}}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[tick]);
 const busy=!!s&&(Object.values(s.files).some(f=>f.state==='checking')||s.imports.some(i=>['reading','applying'].includes(i.state))||s.ai.running||s.syncing);
 useEffect(()=>{if(!busy)return undefined;const t=setTimeout(refresh,4000);return()=>clearTimeout(t);},[busy,tick,refresh]);
 if(!s)return <div className="mt-page" data-testid="matched-page"><ErrorBox error={error} retry={refresh}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Loading…</p>}</div>;
 return <div className="mt-page" data-testid="matched-page">
  <header className="mt-head"><span className="ch-kicker dark">{MCQ_ONLY?`${PROFILE.key.toUpperCase()} · SERIES × ${PROFILE.key.toUpperCase()} 2027`:nl('JEE MAIN · AITS × JEE MAIN 2027')}</span><h1>Matched</h1>
   <p className="ch-muted">Aapki files yahan aati hain, pehle dry run, phir aapke "Lagao" par lagti hain. Website par mock aate hi AI har sawaal ek baar padhta hai. Students ko sirf woh dikhta hai jo aap "Students tak" mein Publish karte hain.</p></header>
  <Stats s={s}/>
  {s.levels&&s.cards.total>0&&<MatchedLevels lv={s.levels} onGap={()=>setParams({tab:'issues',kind:'level'})}/>}
  {s.aits&&<MatchedAits a={s.aits} cards={s.cards} refresh={refresh}/>}
  {s.ai.note&&<p className="mt-note" data-testid="matched-ai-note">{s.ai.note}</p>}
  <nav className="mt-tabs" aria-label="Matched">{TABS.map(([k,l])=><button key={k} type="button" className={tab===k?'is-on':''} onClick={()=>setParams({tab:k})} data-testid={'matched-tab-'+k}>{l}</button>)}</nav>
  <ErrorBox error={error}/>
  {tab==='upload'&&<MatchedUpload s={s} refresh={refresh}/>}
  {tab==='mocks'&&<MatchedMocks/>}
  {tab==='review'&&<MatchedReview/>}
  {tab==='rehearsal'&&<MatchedRehearsal/>}
  {tab==='students'&&<MatchedStudents/>}
  {tab==='yaad'&&<MatchedYaad/>}
  {tab==='bank'&&<MatchedBank/>}
  {tab==='abhyaas'&&<MatchedAbhyaas/>}
  {tab==='january'&&<MatchedJanuary go={t=>setParams({tab:t})}/>}
  {tab==='exams'&&<MatchedExams/>}
  {tab==='cards'&&<MatchedCards/>}
  {tab==='papers'&&<MatchedPapers refresh={refresh}/>}
  {tab==='issues'&&<MatchedIssues key={params.get('kind')||''}/>}
  {tab==='settings'&&<MatchedSettings s={s} refresh={refresh}/>}
 </div>;
}
