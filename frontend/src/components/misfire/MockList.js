import React from 'react';
import {Link} from 'react-router-dom';
import {ArrowRight,Loader2} from 'lucide-react';
import {timeLabel} from '../../lib/choice';
import {useMockList,sumOf} from '../../lib/misfireMock';

const RETURN={state:{returnTo:'/misfire?tab=mock'}};

function state(a){
 if(!a)return ['Shuru nahi hua','warn','Start','/sets/'];
 if(a.resumable)return ['Chal raha hai','warn','Resume','/attempts/'];
 if(a.status==='completed')return [`Score ${a.summary.score} / ${a.summary.maximum}`,'good','Result','/results/'];
 return [a.status==='expired'?'Time khatam':'Result ban raha hai','info','Result','/results/'];
}

function MockCard({m}){
 const [label,tone,action,path]=state(m.attempt),asked=sumOf(m.asked),given=sumOf(m.given);
 return <li className="mk-card" data-testid={'mock-card-'+m.number}>
  <div className="mk-card-main"><strong data-testid={'mock-card-title-'+m.number}>{m.title}</strong>
   <small data-testid={'mock-card-facts-'+m.number}>{new Date(m.created_at*1000).toLocaleDateString('en-IN',{day:'numeric',month:'short'})} · maange {asked}, mile {given} · {timeLabel(m.minutes)}</small></div>
  <span className={'mk-state '+tone} data-testid={'mock-card-state-'+m.number}>{label}</span>
  <Link className="mf-btn ghost" to={path+(m.attempt?m.attempt.id:m.set_id)} {...RETURN} data-testid={'mock-card-action-'+m.number}>{action}<ArrowRight size={15}/></Link>
 </li>;
}

/** Every mock he made, newest first, with one action each (Start, Resume or Result). */
export function MockList(){
 const l=useMockList();
 if(l.error)return <p className="mf-bad" role="alert" data-testid="mock-list-error">{l.error}</p>;
 if(!l.d)return <p className="mf-muted" data-testid="mock-list-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <section className="mk-list-wrap" data-testid="mock-list">
  <h2 className="mk-h2">Aapke mocks</h2>
  {!l.items.length?<p className="mf-empty" data-testid="mock-list-empty">Abhi koi Misfire Mock nahi bana. Upar ginti chuno aur "Mock banao" dabao.</p>
   :<ul className="mk-list">{l.items.map(m=><MockCard key={m.set_id} m={m}/>)}</ul>}
  {l.hasMore&&<button type="button" className="mf-btn ghost mf-more" onClick={l.more} data-testid="mock-list-more">Aur dikhao</button>}
 </section>;
}
