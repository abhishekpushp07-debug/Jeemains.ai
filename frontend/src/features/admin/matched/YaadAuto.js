// Matched › Yaad › the no-hands reading's card: where it stands, the machine's five checks, cards, money and the finish day.
import React from 'react';
import {Check,X,Pause} from 'lucide-react';

const STAGE={start:'shuru hone wali',sample:'sample padha ja raha hai',full:'poora database padha ja raha hai',done:'poori ho gayi',
 failed:'ruki: sample do baar fail',preview:'preview: sirf ek sample (poora run live site par)'};
const money=x=>'$'+Number(x||0).toFixed(2);
const day=s=>s?new Date(s+'T00:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short'}):'—';

function Box({label,value,id}){
 return <div className="ya-box" data-testid={id}><b>{value}</b><span>{label}</span></div>;
}

function Checks({list}){
 if(!list.length)return null;
 const said=c=>c.key==='key'?'haan':c.key==='stuck'?`${c.value} ruke (seema ${c.need})`:c.value==null?'kam data, isliye rukawat nahi':`${c.value}% (chahiye ${c.need}%) · ${c.n} card`;
 return <ul className="ya-checks" data-testid="padhai-auto-checks">{list.map(c=><li key={c.key} className={c.ok?'ok':'no'} data-testid={`padhai-auto-check-${c.key}`}>
  {c.ok?<Check size={14}/>:<X size={14}/>}<span>{c.name}: {said(c)}</span></li>)}</ul>;
}

export function YaadAuto({a}){
 if(!a)return null;
 const c=a.cards;
 return <div className="yc-view ya-auto" data-testid="padhai-auto">
  <p style={{margin:0}}><b>Apne aap padhai</b> · <span data-testid="padhai-auto-stage">{a.on===false?'band hai (upar "Padhai" switch se)':STAGE[a.stage]||a.stage}</span>{a.on!==false&&a.tries>1&&a.stage!=='done'?' · doosra sample (zyada dhyan se)':''}</p>
  <div className="ya-boxes">
   <Box id="padhai-auto-total" label="kul card" value={c.total}/><Box id="padhai-auto-full" label="poore" value={c.full}/>
   <Box id="padhai-auto-left" label="baaki" value={c.left}/><Box id="padhai-auto-stuck" label="ruke" value={c.stuck}/>
  </div>
  <p className="ch-muted" style={{margin:0}} data-testid="padhai-auto-money">Kharcha ab tak {money(a.spent)} · baaki ka andaaza ~{money(a.left_cost)} (zyada se zyada {money(a.left_cap)}, {a.cap_x} guna)</p>
  <p className="ch-muted" style={{margin:0}} data-testid="padhai-auto-pace">Aaj {a.today.read} / {a.today.share} card ({day(a.target)} tak ki raftaar; roz ki seema {a.today.a_day}) · khatam ~{a.cards.left?day(a.finish):'ho gaya'}</p>
  {a.aits>=a.busy_at&&<p className="mt-note" data-testid="padhai-auto-aits"><Pause size={13}/> AITS abhi {a.aits} students de rahe hain: padhai unke baad.</p>}
  {a.note&&<p className="mt-note" data-testid="padhai-auto-note">{a.note}</p>}
  {a.line&&<p style={{margin:0}} data-testid="padhai-auto-line"><b>{a.line}</b></p>}
  <Checks list={a.checks}/>
 </div>;
}
