// Student Choice (JEE Main): make your own paper from the live chapter-wise questions. ?step= chapters | questions | tests.
import React,{useCallback,useEffect,useState} from 'react';
import {Link,useNavigate,useSearchParams} from 'react-router-dom';
import {ArrowLeft,Loader2} from 'lucide-react';
import {useAuth} from '../lib/auth';
import {isGlimpse} from '../lib/api';
import {usePageTitle} from '../lib/pageMeta';
import {chosenChapters,dropGone,pickedCount,useChoiceHome,useChoiceStore} from '../lib/choice';
import {ChoiceStart} from '../components/choice/ChoiceStart';
import {ChooseChapters} from '../components/choice/ChooseChapters';
import {ChooseQuestions} from '../components/choice/ChooseQuestions';
import {ChapterTests} from '../components/choice/ChapterTests';
import {RandomDialog} from '../components/choice/RandomDialog';
import {ShuffleCounts} from '../components/choice/ShuffleCounts';
import {ErrorBox} from '../components/Shared';
import '../choice.css';
import {PROFILE} from '../lib/examProfile';
import {HOME_EXAM} from '../lib/exams';
import {useExamStructure} from '../lib/catalog';

const STEPS=['chapters','questions','tests','shuffle'];

export default function StudentChoice(){
 const {user}=useAuth();const nav=useNavigate();const [params,setParams]=useSearchParams();
 usePageTitle('Student Choice');
 useChoiceStore(user?.id);
 const home=useChoiceHome(!!user||isGlimpse());const bank=home.data;
 const [random,setRandom]=useState(false);
 const step=STEPS.includes(params.get('step'))?params.get('step'):'';
 const go=useCallback(s=>setParams(s?{step:s}:{}),[setParams]);
 useEffect(()=>{if(bank)dropGone(bank);},[bank]);
 useEffect(()=>{window.scrollTo({top:0});},[step]);
 const ways=bank&&(bank.pick||bank.random||bank.shuffle);
 const thin=!!ways&&PROFILE.key!=='JEE Main'&&(bank.questions||0)<3;   // Phase 111 (NeetLive): open but too few questions → a calm state, never an empty test
 const open=ways&&!thin;
 const chaptersOn=(useExamStructure(HOME_EXAM).data?.sections||[]).some(s=>s.kind==='chapters');   // Phase 36: the Chapter-wise switch Off shows no way to it
 const safeStep=!open?'':step==='shuffle'&&!bank.shuffle?'chapters':step==='questions'&&!bank.pick?'tests':step==='tests'&&bank.pick?'questions':step;
 const live=new Set((bank?.subjects||[]).flatMap(s=>s.chapters.map(c=>c.id)));
 const ticked=chosenChapters().filter(id=>live.has(id)).length;
 return <div className="container page ch-page" data-testid="choice-page">
  <Link className="breadcrumb" to={safeStep?(safeStep==='chapters'?'/choice':'/choice?step=chapters'):'/home'} data-testid="choice-back"><ArrowLeft size={15}/>{safeStep?'Peeche':'Home'}</Link>
  <ErrorBox error={home.error} retry={home.reload}/>
  {!bank&&!home.error&&<p className="ch-muted" data-testid="choice-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>}
  {thin&&<section className="ch-card ch-empty" role="status" data-testid="choice-soon"><h1>Sawaal jaldi aa rahe hain</h1><p>Student Choice khul gaya hai: jaise hi sawaal publish honge, yahin apne chapter chun sakoge.</p>
   <Link className="ch-btn" to={`/exams/${HOME_EXAM}/mocks`} data-testid="choice-soon-mocks">Tab tak Mock Tests</Link></section>}
  {bank&&!ways&&<section className="ch-card ch-empty" data-testid="choice-closed"><h1>Student Choice abhi band hai</h1>{chaptersOn&&<><p>Tab tak {PROFILE.key} ke chapter-wise tests do: har chapter ka poora test.</p>
   <Link className="ch-btn" to={`/exams/${HOME_EXAM}/chapters`} data-testid="choice-closed-chapters">Chapter-wise tests</Link></>}
   {!chaptersOn&&<Link className="ch-btn" to={`/exams/${HOME_EXAM}/mocks`} data-testid="choice-closed-mocks">Mock Tests</Link>}</section>}
  {open&&!safeStep&&<ChoiceStart bank={bank} ticked={ticked} picked={pickedCount()} onRandom={()=>setRandom(true)}/>}
  {open&&safeStep==='chapters'&&<ChooseChapters bank={bank} go={go}/>}
  {open&&safeStep==='questions'&&<ChooseQuestions bank={bank} go={go}/>}
  {open&&safeStep==='tests'&&<ChapterTests bank={bank} go={go}/>}
  {open&&safeStep==='shuffle'&&<ShuffleCounts bank={bank} go={go} onMade={id=>nav('/sets/'+id,{state:{returnTo:'/choice'}})}/>}
  {open&&bank.random&&random&&<RandomDialog open={random} onOpenChange={setRandom} bank={bank} onMade={id=>{setRandom(false);nav('/sets/'+id,{state:{returnTo:'/choice'}});}}/>}
 </div>;
}
