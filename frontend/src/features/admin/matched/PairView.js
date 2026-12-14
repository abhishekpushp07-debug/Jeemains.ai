// Matched › Jaanch: one pair side by side, the seven fields with the AI's reason and points, the differences and the %.
import {nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import {MathText,QuestionContent} from '../../../components/QuestionContent';
import {Dialog,DialogContent,DialogTitle,DialogDescription} from '../../../components/ui/dialog';
import {BY,STATE} from './MatchedPairs';

function Side({title,q,testId}){
 return <section className="mt-side" data-testid={testId}><h3>{title}</h3>
  {q?.question?<QuestionContent question={q.question} base={q.base}/>:<MathText text={q?.text||'—'}/>}
  {q?.options&&<ol className="mt-opts">{Object.entries(q.options).filter(([,v])=>v).map(([k,v])=><li key={k}><b>{k}.</b> <MathText text={String(v)}/></li>)}</ol>}
 </section>;
}

function Fields({rows,testId}){
 if(!rows?.length)return <p className="ch-muted" data-testid={testId+'-none'}>AI ne yeh jodi abhi gehrai se nahi jaanchi: % tags se hai.</p>;
 return <div className="mt-scroll"><table className="mt-table" data-testid={testId}><thead><tr><th>Khaana</th><th>Faisla</th><th>Ank</th><th>Wajah</th></tr></thead>
  <tbody>{rows.map(f=><tr key={f.key}><td>{f.name}</td><td>{f.say}</td><td>{f.points} / {f.weight}</td><td>{f.why}</td></tr>)}</tbody></table></div>;
}

export default function PairView({card,real,onClose}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{api(`/admin/matched/pair?card=${card}&real=${encodeURIComponent(real)}`).then(setD).catch(e=>setError(e.message));},[card,real]);
 return <Dialog open onOpenChange={x=>!x&&onClose()}><DialogContent className="tejas-dialog admin-dialog mt-panel" data-testid="pair-view">
  <DialogTitle>{d?nl(`${d.aits_id} ↔ ${d.shift} · Q${d.number}`):'Jodi'}</DialogTitle>
  <DialogDescription>{d?`${d.pct!=null?d.pct+'%':'koi % nahi'} · ${BY[d.by]||'—'} · ${STATE[d.status]}${d.counted?' · ginti mein':''}`:'Khul rahi hai…'}</DialogDescription>
  <ErrorBox error={error}/>
  {!d?!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>:<div className="mt-panel-body">
   <div className="mt-sides"><Side title={nl(`Real: ${d.shift} · Q${d.number}`)} q={d.real_q} testId="pair-view-real"/><Side title={nl(`AITS: ${d.aits_id}`)} q={d.aits_q} testId="pair-view-aits"/></div>
   <h3>7 khaane {d.score!=null&&<span data-testid="pair-view-score">· server ka score {d.score}</span>}</h3><Fields rows={d.fields} testId="pair-view-fields"/>
   {d.transfer&&<p className="ch-muted" data-testid="pair-view-transfer">AITS hal karke seedha real: {d.transfer==='DIRECT'?'haan, seedha':d.transfer==='ONE_STEP'?'ek kadam aur':'nahi'}{d.same_data?' · data bhi wahi':''}</p>}
   {d.differences.length>0&&<><h3>Farq</h3><ul className="mt-fp" data-testid="pair-view-differences">{d.differences.map((x,i)=><li key={i}>{x}</li>)}</ul></>}
   {d.second&&<><h3 data-testid="pair-view-second">Doosra AI ({d.second.model}): {d.agree==='CONFIRMED'?'dono sehmat':'alag, aap dekhiye'}</h3><Fields rows={d.second.fields} testId="pair-view-second-fields"/></>}
  </div>}
 </DialogContent></Dialog>;
}
