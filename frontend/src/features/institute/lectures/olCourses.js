import React,{useCallback,useEffect,useState} from 'react';
import {useSearchParams} from 'react-router-dom';
import {PlayCircle,Plus} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {ChapterView} from './olChapter';
import {LectureDetail,LectureForm,dateOf} from './olDialogs';
import {Bar,SearchResults,Thumb,useDebounced} from './olLectures';
import {Player} from './olPlayer';
import {clockOf} from './olYT';

const slug=k=>k.replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'other';

function SubjectTabs({data,go}){
 return <div className="oc-subjects" role="tablist" aria-label="Subjects">{data.subjects.map(s=><button key={s.id} type="button" role="tab" aria-selected={s.id===data.subject}
  className={'oc-subject'+(s.id===data.subject?' is-on':'')} onClick={()=>go({subject:s.id})} data-testid={'oc-subject-'+s.id}>
  <strong>{s.name}</strong><small>{s.watched!=null?`${s.watched}/${s.lectures} watched`:`${s.lectures} lecture${s.lectures===1?'':'s'}`}</small></button>)}</div>;
}

function ContinueRow({items,onPlay}){
 return <section className="oc-continue" data-testid="oc-continue"><h3>Continue watching</h3>
  <ul>{items.map(x=><li key={x.id}><button type="button" className="oc-cont" onClick={()=>onPlay(x.id)} data-testid={'oc-continue-'+x.id}>
   <span className="oc-cont-thumb"><Thumb v={{thumb:x.thumb,kind:x.kind}}/><Bar n={x.at} of={x.length||x.at}/></span>
   <span className="oc-cont-body"><strong>{x.title}</strong><small>{x.chapter} · resume at {clockOf(x.at)}</small></span></button></li>)}</ul></section>;
}

function ChapterCard({c,n,staff,onOpen,onPlay}){
 const id=slug(c.key),all=!staff&&c.watched===c.lectures;
 return <li className="oc-chapter" data-testid={'oc-chapter-'+id}>
  <button type="button" className="oc-ch-main" onClick={onOpen} data-testid={'oc-chapter-open-'+id}>
   <span className="oc-ch-thumb"><Thumb v={{thumb:c.thumb,kind:c.kind}}/><span className="oc-ch-n"><b>{c.lectures}</b>lecture{c.lectures===1?'':'s'}</span></span>
   <span className="oc-ch-body">{c.key&&<small className="oc-ch-no">Chapter {n}</small>}<strong data-testid={'oc-chapter-name-'+id}>{c.name}</strong>
    {staff?<small data-testid={'oc-chapter-stat-'+id}>{c.watched_pct==null?'No students yet':`${c.watched_pct}% watched`} · last added {dateOf(c.latest)}</small>
     :<><Bar n={c.watched} of={c.lectures}/><small data-testid={'oc-chapter-stat-'+id}>{c.watched} of {c.lectures} watched</small></>}</span></button>
  {!staff&&<Button className={all?'oc-ch-play':'btn btn-primary oc-ch-play'} variant={all?'outline':'default'} onClick={onPlay} data-testid={'oc-chapter-play-'+id}>
   <PlayCircle size={15}/>{all?'Watch again':c.started?'Continue':'Start'}</Button>}
 </li>;
}

function Chapters({data,staff,go}){
 let n=0;
 return <ol className="oc-chapters" data-testid="oc-chapters">{data.chapters.map(c=>{if(c.key)n+=1;
  return <ChapterCard key={c.key} c={c} n={n} staff={staff} onOpen={()=>go({subject:data.subject,chapter:c.key})}
   onPlay={()=>go({subject:data.subject,chapter:c.key,lecture:c.next.id})}/>;})}</ol>;
}

function CourseHome({inst,subject,tick,go,play,onAdd}){
 const staff=inst.role!=='student';
 const [q,setQ]=useState(''),[data,setData]=useState(null),[error,setError]=useState('');
 const text=useDebounced(q.trim(),300);
 const load=useCallback(()=>api(`/institutes/${inst.id}/online/course${subject?`?subject=${subject}`:''}`).then(v=>{setData(v);setError('');}).catch(e=>setError(e.message)),[inst.id,subject]);
 useEffect(()=>{load();},[load,tick]);
 return <>
  <div className="ol-tools">
   <Input type="search" value={q} maxLength={60} onChange={e=>setQ(e.target.value)} placeholder="Search every lecture" aria-label="Search lectures" data-testid="ol-search"/>
   {staff&&<Button className="btn btn-primary" onClick={onAdd} data-testid="ol-add"><Plus size={16}/>Add lecture</Button>}
  </div>
  {text?<SearchResults inst={inst} q={text} tick={tick} onOpen={play}/>:<>
   <ErrorBox error={error} retry={load}/>{!data&&!error&&<Loading/>}
   {data&&!data.total&&<p className="inst-muted dv-empty" data-testid="ol-lectures-empty">{staff?'No recorded lectures yet. Paste a YouTube link to add the first one: lectures with the same chapter become one course.':'No recorded lectures for your batch yet.'}</p>}
   {data?.continue?.length>0&&<ContinueRow items={data.continue} onPlay={play}/>}
   {data?.subjects.length>0&&<SubjectTabs data={data} go={go}/>}
   {data?.chapters.length>0&&<Chapters data={data} staff={staff} go={go}/>}
  </>}
 </>;
}

// Recorded lectures as courses: subject, then chapter, then its lectures in order; the address keeps the place, so Back and links work.
export function Courses({inst}){
 const [params,setParams]=useSearchParams();
 const subject=params.get('subject')||'',inChapter=params.has('chapter'),chapter=params.get('chapter')||'',open=params.get('lecture');
 const [tick,setTick]=useState(0),[adding,setAdding]=useState(null);
 const changed=useCallback(()=>setTick(t=>t+1),[]);
 const go=useCallback(p=>{const s={view:'recordings'};for(const [k,v] of Object.entries(p))if(v!=null&&v!==false)s[k]=v;setParams(s);},[setParams]);
 const here={subject:subject||null,chapter:inChapter?chapter:null};
 const play=id=>go({...here,lecture:id});
 const staff=inst.role!=='student';
 return <>
  {inChapter?<ChapterView inst={inst} subject={subject} chapter={chapter} tick={tick} onBack={()=>go({subject:subject||null})} onOpen={play} onAdd={setAdding}/>
   :<CourseHome inst={inst} subject={subject} tick={tick} go={go} play={play} onAdd={()=>setAdding({})}/>}
  {adding&&<LectureForm iid={inst.id} role={inst.role} preset={adding} onClose={()=>setAdding(null)} onSaved={changed}/>}
  {open&&(staff?<LectureDetail key={open} iid={inst.id} id={open} role={inst.role} onClose={()=>go(here)} onChanged={changed}/>
   :<Player key={open} iid={inst.id} id={open} onGo={play} onClose={()=>{go(here);changed();}} onChanged={changed}/>)}
 </>;
}
