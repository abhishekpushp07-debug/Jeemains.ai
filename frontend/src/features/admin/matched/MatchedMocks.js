// Matched › 50 Mocks: each mock's matched count, the rung the gate stopped at, and the real shifts that were counted.
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

function Tile({m,names,aim,onOpen,open}){
 return <button type="button" className={`mt-tile st-${m.state}${open?' is-on':''}`} onClick={onOpen} data-testid={'matched-mock-'+m.mock}>
  <span>Mock {String(m.mock).padStart(2,'0')}</span><strong data-testid={'matched-mock-count-'+m.mock}>{m.matched}<small>/{aim}</small></strong>
  <em>{names[m.gate]}{m.loosened?' · dheela':''}</em><small>{m.attached}/{m.cards} jude · {m.read} padhe</small>
 </button>;
}

function Breakdown({m,names,ladder}){
 return <div className="ch-card" data-testid="matched-mock-breakdown"><b>Mock {m.mock}: seedhi dar seedhi</b>
  <table className="mt-table"><thead><tr><th>Seedhi</th><th>Is par</th><th>Yahan tak kul</th></tr></thead>
   <tbody>{ladder.map(t=><tr key={t} className={t===m.gate?'is-gate':''}><td>{names[t]}</td><td>{m.each[t]}</td><td>{m.upto[t]}</td></tr>)}</tbody></table>
  <p className="ch-muted">Gate "{names[m.gate]}" par ruka{m.loosened?' (aim tak pahunchne ke liye apne aap dheela hua)':''}. Har match apni seedhi ke naam se dikhta hai.</p>
 </div>;
}

function Shifts({d}){
 if(!d.shifts.length)return <p className="ch-muted" data-testid="matched-no-shifts">Abhi koi real paper count mein nahi. "Real papers" mein website ka JEE Main paper jodiye.</p>;
 return <div className="mt-scroll"><table className="mt-table" data-testid="matched-shifts"><thead><tr><th>Shift</th><th>Paper</th><th>Padhe</th><th>Hits (gate tak)</th>{d.ladder.slice(0,5).map(t=><th key={t}>{d.names[t]}</th>)}</tr></thead>
  <tbody>{d.shifts.map(s=><tr key={s.set_id}><td>{s.date} · S{s.shift}</td><td>{s.origin==='nta'?'NTA':'Memory'} · {s.title}</td><td>{s.read}/{s.questions}</td><td><b>{s.hits}</b></td>{d.ladder.slice(0,5).map(t=><td key={t}>{s.each[t]}</td>)}</tr>)}</tbody></table></div>;
}

export default function MatchedMocks(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null);
 useEffect(()=>{api('/admin/matched/ladder').then(setD).catch(e=>setError(e.message));},[]);
 if(!d)return <><ErrorBox error={error}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Gin rahe hain…</p>}</>;
 const {aim,floor,gate}=d.settings,cur=d.mocks.find(m=>m.mock===open);
 return <div data-testid="matched-mocks">
  <p className="ch-muted" data-testid="matched-ladder-rule">Aim har mock mein {aim} (kam se kam {floor}). Pehle gate "{d.names[gate]}" tak; kam pade to gate khud dheela: {d.ladder.slice(d.ladder.indexOf(gate)+1).map(t=>d.names[t]).join(' → ')}. {d.papers_counted} shift count mein, {d.reals_read} real sawaal padhe.</p>
  <div className="mt-legend"><span className="st-ok">aim pura</span><span className="st-low">kam se kam tak</span><span className="st-short">kam</span></div>
  <div className="mt-grid">{d.mocks.map(m=><Tile key={m.mock} m={m} names={d.names} aim={aim} open={open===m.mock} onOpen={()=>setOpen(open===m.mock?null:m.mock)}/>)}</div>
  {cur&&<Breakdown m={cur} names={d.names} ladder={d.ladder}/>}
  <h2 className="ch-h2">Real shifts</h2><Shifts d={d}/>
 </div>;
}
