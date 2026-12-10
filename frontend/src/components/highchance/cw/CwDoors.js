// High chance page: the two big chapter-wise buttons. Only a student the chapter-wise switch lets in sees them; for everyone else
// (switch Off, or only the test account) nothing at all is shown and today's page is exactly as before.
import React from 'react';
import {Link} from 'react-router-dom';
import {Layers,ListChecks} from 'lucide-react';
import {allChapters,useHcChapters} from '../../../lib/hcChapterwise';

import {PROFILE} from '../../../lib/examProfile';
export function CwDoors({enabled}){
 const {data}=useHcChapters(enabled===true);
 const n=allChapters(data).length,open=(data?.subjects||[]).length;
 if(!n)return null;
 return <section className="hc-cw-doors" aria-label="Chapter-wise" data-testid="hc-cw-doors">
  <Link to="/high-chance?cw=weightage" className="hc-cw-door is-weightage" data-testid="hc-cw-door-weightage"><Layers size={24} aria-hidden="true"/>
   <div><strong>Weightage mock</strong><small>Chapters chuno, ginti batao: har chapter apne hisse ke sawaal dega</small></div></Link>
  <Link to="/high-chance?cw=pick" className="hc-cw-door is-pick" data-testid="hc-cw-door-pick"><ListChecks size={24} aria-hidden="true"/>
   <div><strong>Chapter-wise: sawaal khud chuno</strong><small>Chune chapters ke sawaal{({4:', chaaron subjects se',3:', teeno subjects se',2:', dono subjects se'})[open]||''}, {PROFILE.paper} tak</small></div></Link>
 </section>;
}
