// In the solutions: under a question of ours, the JEE Main question it matched, with its own answer and solution (tags door's `matched`).
import React from 'react';
import {shiftName,useShift} from '../../lib/matched';
import {QuestionBlock} from '../matched/MatchedParts';
import '../../matched-student.css';

function One({p,qn}){
 const d=useShift(p.shift);
 const it=d?.items?.find(x=>x.n===p.n);
 if(!it)return null;
 return <div className="mx-under" data-testid={'solution-matched-'+qn}>
  <span className="mx-label">JEE MAIN {p.shift.slice(0,4)} MEIN AAYA · {shiftName(p.shift,true).replace(/ S(\d)$/,' · Shift $1')} · Q{p.n}{p.tag?' · '+p.tag.toUpperCase():''}</span>
  <QuestionBlock q={it.jee} answer testId={'solution-matched-q-'+qn}/>
 </div>;
}

export function MatchedUnder({t,qn}){
 if(!t?.matched?.length)return null;
 return <>{t.matched.slice(0,2).map((p,i)=><One key={i} p={p} qn={qn+(i?'-'+i:'')}/>)}</>;
}
