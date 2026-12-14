// Matched's first page: how many cards stand at each of the four levels (Source A's score, your edits on top), by subject; Source B beside it.
import React from 'react';
import {LevelChip} from '../../../components/LevelChip';

const short=s=>s.toLowerCase().slice(0,4);

export default function MatchedLevels({lv,onGap}){
 const rest=lv.all.pending||0;
 return <section className="mt-levels" data-testid="matched-level-count-grid">
  <h2>Cards ke 4 level</h2>
  <p className="ch-muted">Level hamesha Difficulty /100 se banta hai. Excel mein likha band card par waise hi rakha hai, par level usse nahi banta.</p>
  <div className="mt-scroll"><table className="mt-table">
   <thead><tr><th>Level</th><th>Score</th>{lv.by_subject.map(s=><th key={s.name}>{s.name}</th>)}<th>Kul (A)</th><th>Source B</th></tr></thead>
   <tbody>{lv.order.map(k=><tr key={k} data-testid={'matched-level-row-'+k}>
     <td><LevelChip level={k} name={lv.names[k]}/></td><td>{lv.ranges[k].join('–')}</td>
     {lv.by_subject.map(s=><td key={s.name} data-testid={`matched-level-${k}-${short(s.name)}`}>{s.levels[k]}</td>)}
     <td><b data-testid={'matched-level-total-'+k}>{lv.all[k]}</b></td><td data-testid={'matched-level-b-'+k}>{lv.b[k]}</td></tr>)}
    <tr className="is-rest" data-testid="matched-level-row-pending"><td>Score baaki</td><td>—</td>{lv.by_subject.map(s=><td key={s.name}>{s.levels.pending}</td>)}
     <td><b data-testid="matched-level-total-pending">{rest}</b></td><td>{lv.b.pending}</td></tr></tbody>
  </table></div>
  <p className="ch-muted">A aur B mein 2 ya zyada level ka farq: <b data-testid="matched-level-gap">{lv.gap}</b> cards.
   {lv.gap>0&&<button type="button" className="mt-linkbtn" onClick={onGap} data-testid="matched-level-gap-open">Issues › Level A vs B kholo</button>}</p>
 </section>;
}
