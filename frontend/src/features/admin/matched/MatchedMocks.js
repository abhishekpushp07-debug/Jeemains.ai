// Matched › 50 Mocks: each mock's number by named pairs and match % ("47 / 75 (63%)"), the bar it used, and each shift's coverage.
import {HAS_SHIFTS,PROFILE,nl} from '../../../lib/examProfile';
import React,{useEffect,useState} from 'react';
import {Download,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {api,downloadFile} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';
import MatchedPairs from './MatchedPairs';

function Tile({m,open,onOpen}){
 return <button type="button" className={`mt-tile st-${m.state}${open?' is-on':''}`} onClick={onOpen} data-testid={'matched-mock-'+m.mock}>
  <span>Mock {String(m.mock).padStart(2,'0')}</span><strong data-testid={'matched-mock-count-'+m.mock}>{m.matched}<small>/{m.questions} ({m.share}%)</small></strong>
  <em data-testid={'matched-mock-avg-'+m.mock}>{m.avg!=null?`ausat ${m.avg}%`:'abhi koi jodi nahi'}</em>
  <small data-testid={'matched-mock-bar-'+m.mock}>{m.lowered?`bar ${m.bar}% tak aaya`:`bar ${m.bar}%`} · AI ki jaanchi {m.ai}</small>
 </button>;
}

function Shifts({d}){
 if(!d.shifts.length)return <p className="ch-muted" data-testid="matched-no-shifts">Abhi koi real paper count mein nahi. "Real papers" mein paper aate hi yahan dikhega.</p>;
 return <div className="mt-scroll"><table className="mt-table" data-testid="matched-shifts"><thead><tr><th>{HAS_SHIFTS?"Shift":"Din"}</th><th>Paper</th><th>Padhe</th><th>{nl("AITS mein")}</th></tr></thead>
  <tbody>{d.shifts.map(s=><tr key={s.set_id} data-testid={'matched-shift-'+s.set_id}><td>{s.shift}</td><td>{s.origin==='nta'?'NTA':'Memory'} · {s.title}</td><td>{s.read}/{s.questions}</td>
   <td data-testid={'matched-shift-found-'+s.set_id}><b>{s.questions} mein se {s.found} {nl('sawaal AITS mein mile')}</b></td></tr>)}</tbody></table></div>;
}

export default function MatchedMocks(){
 const [d,setD]=useState(null),[error,setError]=useState(''),[open,setOpen]=useState(null);
 useEffect(()=>{api('/admin/matched/count').then(setD).catch(e=>setError(e.message));},[]);
 if(!d)return <><ErrorBox error={error}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Gin rahe hain…</p>}</>;
 const {bar,aim,floor}=d.settings;
 const sheet=()=>downloadFile('/admin/matched/report.xlsx','Matched_report.xlsx').catch(()=>toast.error('Report nahi bani. Dobara dabaiye.'));
 return <div data-testid="matched-mocks">
  <p className="ch-muted" data-testid="matched-count-rule">{!HAS_SHIFTS&&<span data-testid="matched-mock-size">Har mock {PROFILE.paper} sawaal ka. </span>}Bar {bar}%: har mock mein {aim} jodiyan chahiye (kam se kam {floor}). Kam padein to sirf us mock ka bar 10-10 neeche aata hai ({d.bars.slice(1).join('%, ')}%), 20 se neeche kabhi nahi. Kisi jodi ka % nahi badalta. {d.papers} {nl('shift count mein')}, {d.reals} real sawaal padhe.</p>
  {d.two_chapters>0&&<p className="mt-say" data-testid="matched-two-chapters">{d.two_chapters} AITS sawaal par dono Excel alag chapter bolte hain: inka milaan dono chapter se hota hai (Cards › "Do Excel, alag chapter").</p>}
  <div className="mt-row"><div className="mt-legend"><span className="st-ok">aim pura</span><span className="st-low">kam se kam tak</span><span className="st-short">kam</span></div>
   <button type="button" className="ch-btn ghost" onClick={sheet} data-testid="matched-report-export"><Download size={15} aria-hidden="true"/>Excel report</button></div>
  <div className="mt-grid">{d.mocks.map(m=><Tile key={m.mock} m={m} open={open===m.mock} onOpen={()=>setOpen(open===m.mock?null:m.mock)}/>)}</div>
  {open&&<MatchedPairs mock={open}/>}
  <h2 className="ch-h2">{nl("Real shifts")}</h2><Shifts d={d}/>
 </div>;
}
