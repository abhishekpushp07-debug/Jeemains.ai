// Matched › Rehearsal: 21 Jan 2026 Shift 1, the engine's pairs beside the pack's 75 hand grades.
import {nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

function Grades({d}){
 return <div className="mt-scroll"><table className="mt-table" data-testid="rehearsal-grades"><thead><tr><th>Haath ka grade</th><th>Sawaal</th><th>Us jodi ka engine %</th><th>Engine ki top jodi wahi</th><th>Ginti mein</th></tr></thead>
  <tbody>{d.by_grade.map(g=><tr key={g.grade} data-testid={'rehearsal-grade-'+g.grade}><td>{g.name}</td><td>{g.n}</td><td>{g.avg!=null?g.avg+'%':'—'}</td><td>{g.same}</td><td>{g.kept}</td></tr>)}</tbody></table></div>;
}

function Items({d}){
 return <div className="mt-scroll"><table className="mt-table" data-testid="rehearsal-items"><thead><tr><th>Q</th><th>Subject</th><th>Haath</th><th>Engine</th><th>Haath wali jodi</th></tr></thead>
  <tbody>{d.items.map(i=><tr key={i.n} className={i.same?'is-gate':''} data-testid={'rehearsal-q-'+i.n}><td>{i.n}</td><td>{i.subject}</td><td>{i.hand_name}{i.hand_aits?' · '+i.hand_aits:''}</td>
   <td>{i.engine_aits?`${i.engine_aits} · ${i.engine_pct}%`:i.read?'koi jodi nahi':'abhi padha nahi'}</td><td>{i.hand_pct!=null?i.hand_pct+'%':'—'}{i.kept?' · ginti mein':''}</td></tr>)}</tbody></table></div>;
}

export default function MatchedRehearsal(){
 const [d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{api('/admin/matched/rehearsal').then(setD).catch(e=>setError(e.message));},[]);
 if(!d)return <div data-testid="matched-rehearsal"><ErrorBox error={error}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>…</p>}</div>;
 if(d.state!=='ready')return <div data-testid="matched-rehearsal"><p className="mt-say" data-testid="rehearsal-wait">{d.say}</p></div>;
 return <div data-testid="matched-rehearsal"><h2 className="ch-h2">Rehearsal: {d.paper.title||nl('21 Jan 2026 · Shift 1')}</h2>
  <p className="ch-muted" data-testid="rehearsal-summary">{d.rows} haath ke grade, {d.read} sawaal engine ne padhe. Engine ki top jodi haath wali se {d.same} baar mili; haath wali jodi {d.kept} baar ginti mein aayi.</p>
  <p className="ch-muted">{d.note}</p><Grades d={d}/><Items d={d}/></div>;
}
