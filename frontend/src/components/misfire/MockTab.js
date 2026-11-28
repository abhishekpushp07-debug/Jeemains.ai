import React from 'react';
import {Loader2} from 'lucide-react';
import {MockSetup} from './MockSetup';
import {MockList} from './MockList';

/** The Mock tab: make a new mock from his open questions, and every mock he made. */
export function MockTab({home}){
 if(home.error)return <p className="mf-bad" role="alert" data-testid="mock-home-error">{home.error}</p>;
 if(!home.d)return <p className="mf-muted" data-testid="mock-home-loading"><Loader2 size={15} className="spin"/>Load ho raha hai…</p>;
 return <div className="mk-tab" data-testid="mock-tab">
  {home.d.on?<MockSetup home={home.d}/>:<p className="mf-empty" data-testid="mock-closed">Misfire Mock abhi band hai.</p>}
  <MockList/>
 </div>;
}
