// Matched › 50 Mocks: the named pairs of one mock, each with its match %. One pair per AITS question; a real question once per mock.
import React,{useEffect,useState} from 'react';
import {Loader2} from 'lucide-react';
import {api} from '../../../lib/api';
import {ErrorBox} from '../../../components/Shared';

export const BY={ai:'AI ki jaanch',tags:'tags se',owner:'Owner ne joda'};
export const STATE={SUGGESTED:'Khuli',CONFIRMED:'Pass',REMOVED:'Hatayi'};

export default function MatchedPairs({mock}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{let live=true;setD(null);setError('');api(`/admin/matched/mocks/${mock}/pairs`).then(x=>{if(live)setD(x);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[mock]);
 if(!d)return <div className="ch-card" data-testid="matched-pairs"><ErrorBox error={error}/>{!error&&<p className="ch-muted"><Loader2 size={15} className="spin"/>Jodiyan ban rahi hain…</p>}</div>;
 return <div className="ch-card" data-testid="matched-pairs"><b data-testid="matched-pairs-title">Mock {String(d.mock).padStart(2,'0')}: {d.matched} / {d.questions} ({d.share}%){d.avg!=null?` · ausat ${d.avg}%`:''}</b>
  <p className="ch-muted" data-testid="matched-pairs-bar">Bar {d.bar}%{d.lowered?` (aim ke liye ${d.top}% se neeche aaya)`:''}. Har AITS sawaal ki ek hi jodi, uski sabse zyada % wali; ek real sawaal is mock mein ek hi baar. % server nikalta hai: AI ki jaanchi jodi ka 7 khaanon se, baaki ka tags se (50 se upar kabhi nahi).</p>
  <p className="mt-bars" data-testid="matched-pairs-bars">{d.at.map(b=><span key={b.bar}>{b.bar}% ya upar: <b data-testid={'matched-pairs-bar-'+b.bar}>{b.pairs}</b></span>)}</p>
  {d.pairs.length?<ol className="mt-pairs" data-testid="matched-pairs-list">{d.pairs.map(p=><li key={p.card} className={p.pct>=d.bar?'is-in':''} data-testid={'matched-pair-row-'+p.card}>
   <span>{p.name}</span><span><span className={'mt-badge by-'+p.by}>{BY[p.by]}</span><span className={'mt-badge s-'+p.status.toLowerCase()}>{STATE[p.status]}</span></span></li>)}</ol>
   :<p className="ch-muted" data-testid="matched-pairs-none">Is mock ki abhi koi jodi nahi. Real paper ke sawaal padhe jaate hi yahan aati hain.</p>}
 </div>;
}
