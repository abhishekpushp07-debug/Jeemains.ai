// JEE Main's page: the big "High chance questions" button and the PHY 100 / CHEM 100 / MATHS 100 boxes. Until the owner opens a
// subject its box says "Jald aa raha hai"; the big button opens only when all three are open.
import React from 'react';
import {Link} from 'react-router-dom';
import {Flame} from 'lucide-react';
import {SUBJECTS} from '../../lib/choice';
import {BOX,isOpen,useHcBank} from '../../lib/highChance';
import {isGlimpse} from '../../lib/api';
import '../../highchance.css';

export function HighChanceStrip(){
 const {data:bank}=useHcBank(!isGlimpse());  // the bank needs sign-in; the signed-out glimpse shows the boxes without asking
 const all=bank&&SUBJECTS.every(s=>isOpen(bank,s));
 const big=<><Flame size={26} aria-hidden="true"/><div><strong>High chance questions</strong><small>Questions based on highly repetitive concepts</small></div><em data-testid="hc-strip-state">{all?'MOCK BANAO':'JALD AA RAHA HAI'}</em></>;
 return <section className="hc-strip" data-testid="hc-strip">
  {all?<Link to="/high-chance" className="hc-big" data-testid="hc-strip-big">{big}</Link>:<span className="hc-big" aria-disabled="true" data-testid="hc-strip-big">{big}</span>}
  <div className="hc-boxes">{SUBJECTS.map(s=>isOpen(bank,s)
   ?<Link key={s} to={'/high-chance?subject='+s.toLowerCase()} className={'hc-box is-'+s.toLowerCase()} data-testid={'hc-strip-'+s.toLowerCase()}><b>{BOX[s]}</b><small>{bank.subjects[s].count} sawaal</small></Link>
   :<span key={s} className={'hc-box is-soon is-'+s.toLowerCase()} data-testid={'hc-strip-'+s.toLowerCase()}><b>{BOX[s]}</b><small>Jald aa raha hai</small></span>)}</div>
 </section>;
}
