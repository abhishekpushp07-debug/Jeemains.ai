import React,{useEffect,useState} from 'react';
import {Link,Navigate,useParams,useSearchParams} from 'react-router-dom';
import {ArrowLeft,ArrowRight,Atom,FlaskConical,Calculator,BookOpen,Search,Leaf,PawPrint} from 'lucide-react';
import {api} from '../lib/api';
import {examBySlug,HOME_EXAM,SERIES_PATH} from '../lib/exams';
import {HOME_SUBJECTS} from '../lib/examProfile';
import {ExamBreadcrumbs,ExamDestinations,NavigationCard} from '../components/exams/ExamNavigation';
import {ClassTabs,byClass} from '../components/exams/ClassTabs';
import {SetCard,SetRow} from './Exams';
import {Empty,ErrorBox} from '../components/Shared';
import {Button} from '../components/ui/button';
import {Input} from '../components/ui/input';
import {Skeleton} from '../components/ui/skeleton';

export default function ExamSection({kind='chapters'}){
 const {examSlug,sectionSlug}=useParams();const slug=sectionSlug||kind;const [params,setParams]=useSearchParams();
 const subject=params.get('subject')||'',q=params.get('q')||'',page=Math.max(1,Math.min(10000,Number(params.get('page'))||1)),cls=['11','12'].includes(params.get('class'))?params.get('class'):'',year=/^\d{4}$/.test(params.get('year')||'')?params.get('year'):'';
 const whole=examSlug===HOME_EXAM&&slug==='chapters'&&!!subject;   // one subject's chapters on one page, so the Class tabs count all of them
 const [data,setData]=useState(null),[error,setError]=useState(''),[reload,setReload]=useState(0);
 const [search,setSearch]=useState(q);
 useEffect(()=>setSearch(q),[q]);
 useEffect(()=>{
  const controller=new AbortController();setData(null);setError('');
  const query=new URLSearchParams({section:slug,subject,q,page,...(whole?{per_page:100}:{}),...(year?{year}:{})});
  api(`/exam-navigation/${examSlug}/catalogue?${query}`,{signal:controller.signal}).then(d=>{if(!controller.signal.aborted)setData(d)}).catch(e=>{if(!controller.signal.aborted)setError(e.message)});
  return()=>controller.abort();
 },[examSlug,slug,subject,q,page,reload,whole,year]);
 const exam=examBySlug(examSlug)||(data&&{slug:examSlug,name:data.exam,custom:true});
 if(error&&!data&&/not available/i.test(error))return <div className="container page"><Empty title="This section is not available." action={<Button asChild><Link to={'/exams/'+examSlug} data-testid="catalogue-invalid-exam-home">Back to the exam</Link></Button>}>Choose another section from the exam page.</Empty></div>;
 if(examSlug==='jee-main'&&slug==='mocks'&&data&&!data.total&&!q)return <Navigate to="/exams/jee-main/pyq" replace/>;
 // Direct addresses (Phase 30): the series section opens the series hub (its own "coming soon" while hidden); the year's paper page waits calmly.
 if(data?.section?.kind==='aits'&&examSlug===HOME_EXAM)return <Navigate to={SERIES_PATH} replace/>;
 if(data?.section?.kind==='attempt'&&!data.total)return <div className="container page"><Empty title={`${data.section.name||'Is saal ka paper'} jald aa raha hai.`} action={<Button asChild variant="outline"><Link to={'/exams/'+examSlug} data-testid="attempt-soon-back">Back to {data.exam}</Link></Button>}><span data-testid="attempt-coming-soon">Asli paper exam ke baad yahan aayega, uske solutions ke saath. Tab tak mocks aur chapter tests se practice jaari rakhiye.</span></Empty></div>;
 const chapters=data?data.section?.layout==='chapters':slug==='chapters',base=`/exams/${examSlug}/${slug}`,label=data?.section?.name||(chapters?'Chapter-wise Tests':'Mock Tests');
 const subjects=Object.entries({...(examSlug===HOME_EXAM&&slug==='chapters'?Object.fromEntries(HOME_SUBJECTS.map(n=>[n,0])):{}),...(data?.subject_counts||{})}).sort((a,b)=>{const order=exam?.subjects||['Physics','Chemistry','Mathematics'];const ai=order.indexOf(a[0]),bi=order.indexOf(b[0]);return(ai<0?99:ai)-(bi<0?99:bi)||a[0].localeCompare(b[0])});
 const pickingSubject=chapters&&!subject;
 const examName=exam?.name||'';
 function update(values){const next=new URLSearchParams(params);Object.entries(values).forEach(([k,v])=>v?next.set(k,String(v)):next.delete(k));setParams(next)}
 const shown=data?byClass(data.items,data.items.some(s=>s.class_level)?cls:''):[];
 return <div className={'container page exam-section'+(examSlug==='bitsat'?' xb-bitsat':'')} data-testid={'exam-section-'+(chapters?'chapters':'mocks')}>
  {exam&&<ExamBreadcrumbs exam={exam} section={{label,to:base}} subject={subject}/>}
  <header className="exam-simple-heading"><span className="eyebrow" data-testid="exam-section-exam">{examName}</span><h1 data-testid="exam-section-title">{pickingSubject?'Choose a subject.':subject?subject:label}</h1><p data-testid="exam-section-description">{pickingSubject?'Start with one subject. Find your next chapter.':data?.section?.description||(chapters?'Pick a chapter. Check its rules, then begin.':'Only live tests in this section appear here.')}</p></header>
  {exam&&<ExamDestinations exam={exam}/>}
  <ErrorBox error={error} retry={()=>setReload(n=>n+1)}/>
  {pickingSubject?<>
   {!data&&!error&&<div className="exam-choice-grid" data-testid="subjects-loading">{[1,2,3].map(n=><Skeleton key={n} className="h-56"/>)}</div>}
   {data&&subjects.length>0&&<div className="exam-choice-grid subject-choice-grid" data-testid="chapters-subject-grid">{subjects.map(([name,count],i)=><NavigationCard key={name} to={base+'?subject='+encodeURIComponent(name)} title={name} description={`${count} live chapter test${count===1?'':'s'}`} Icon={{Physics:Atom,Chemistry:FlaskConical,Mathematics:Calculator,Botany:Leaf,Zoology:PawPrint}[name]||BookOpen} testId={'chapters-subject-'+name.toLowerCase().replace(/\s+/g,'-')} index={'0'+(i+1)}/>)}</div>}
   {data&&!subjects.length&&<Empty title="Tests here are not live yet." action={<Button asChild variant="outline"><Link to={'/exams/'+examSlug} data-testid="chapters-empty-back">Back to {examName}</Link></Button>}>Reviewed {examName} tests will appear here when published. Tests from other exams are kept separate.</Empty>}
  </>:<>
   <form className="exam-section-search" onSubmit={e=>{e.preventDefault();update({q:search.trim(),page:null})}} data-testid="exam-section-search-form"><Search size={18}/><Input value={search} onChange={e=>setSearch(e.target.value)} maxLength={100} placeholder={chapters?'Find a chapter…':'Find a test…'} aria-label="Search available tests" data-testid="exams-search-input"/><Button type="submit" variant="outline" data-testid="exam-section-search-submit">Search</Button>{q&&<Button type="button" variant="ghost" onClick={()=>update({q:null,page:null})} data-testid="exam-section-clear-search">Clear</Button>}</form>
   {data?.years?.length>0&&<div className="exam-year-filter" role="group" aria-label="Filter by year" data-testid="exam-year-filter"><Button size="sm" variant={year?'outline':'default'} onClick={()=>update({year:null,page:null})} data-testid="exam-year-all">All years</Button>{data.years.map(y=><Button key={y} size="sm" variant={String(y)===year?'default':'outline'} onClick={()=>update({year:String(y),page:null})} data-testid={'exam-year-'+y}>{y}</Button>)}</div>}
   {!data&&!error&&<div className="exam-library-list" data-testid="exam-section-loading">{[1,2,3].map(n=><Skeleton key={n} className="h-28"/>)}</div>}
   {chapters&&data?.items.length>0&&<ClassTabs items={data.items} value={cls} onChange={v=>update({class:v,page:null})}/>}
   {data?.items.length>0&&<><div className="exam-library-count"><p aria-live="polite" data-testid="exam-result-count">{shown.length===data.items.length?data.total:shown.length} live {chapters?'chapter tests':'tests'}</p>{chapters&&<Button asChild variant="ghost"><Link to={base} data-testid="chapters-change-subject"><ArrowLeft size={16}/>Subjects</Link></Button>}</div>{shown.length?<div className={chapters?'exam-library-list':'set-grid'} data-testid={chapters?'chapters-chapter-list':'mocks-list'}>{shown.map(s=>chapters?<SetRow key={s.id} s={s}/>:<SetCard key={s.id} s={s}/>)}</div>:<p className="class-tabs-empty" data-testid="chapters-class-empty">Is class ka koi chapter test abhi live nahi hai.</p>}</>}
   {data&&!data.items.length&&<Empty title={q?'No matching tests.':chapters?'No live tests for this subject.':'Tests here are not live yet.'} action={<Button asChild variant="outline"><Link to={chapters?base:'/exams/'+examSlug} data-testid="exam-section-empty-back">{chapters?'Choose a subject':'Back to '+examName}</Link></Button>}>{q?'Try another search.':`Reviewed ${examName} tests will appear here when published.`}</Empty>}
   {data&&data.pages>1&&<nav className="chapter-pagination" aria-label="Test pages"><Button variant="outline" data-testid="catalog-prev" disabled={page<=1} onClick={()=>update({page:page-1})}>Previous</Button><span data-testid="catalog-page">Page {page} of {data.pages}</span><Button variant="outline" data-testid="catalog-next" disabled={page>=data.pages} onClick={()=>update({page:page+1})}>Next<ArrowRight size={16}/></Button></nav>}
  </>}
 </div>;
}
