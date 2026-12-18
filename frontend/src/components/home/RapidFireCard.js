import React from 'react';
import {ChevronRight} from 'lucide-react';
import {ARENA,IN_BROWSER,arenaHref,useRapidOneSignIn} from '../../lib/rapidFire';
import {useAuth} from '../../lib/auth';
import '../../rapidfire.css';

// Rapid Fire card on Home and the landing page (owner, 5 Dec 2026): laptop, desktop, iPhone and iPad only; it opens the app's
// browser Rapid Fire in the same tab (app book 5.3). Android phones and tablets never see it. Line from the app's reply (rf v1, R2, 6 Dec 2026): for everyone, no match link needed.
// One sign-in (owner's plan, 7 Dec 2026): once the owner's switch is On (the app team's half is live) the line says there is no sign-in step.
const TODAY='Rapid Fire khelo — apne NeetLive.ai mobile number aur PIN se sign in karo.';

export function RapidFireCard({testId='home-rapid-fire-card'}){
 const one=useRapidOneSignIn();
 const {user}=useAuth();
 if(!IN_BROWSER||!ARENA)return null;
 const line=one!==true?TODAY:user?'Rapid Fire khelo':'Rapid Fire khelo, no sign-up needed';
 return <a href={arenaHref()} className="rf-card" aria-label="Rapid Fire: play now in your browser" data-testid={testId}>
  <span className="rf-gem" aria-hidden="true"><img src="/brand/rapid-fire.webp" alt="" width="177" height="300" decoding="async"/></span>
  <span className="rf-body"><span className="rf-title">RAPID FIRE</span><span className="rf-sub" data-testid={testId+'-sub'}>{line}</span></span>
  <span className="rf-play" data-testid={testId+'-play'}>Play now<ChevronRight size={18} aria-hidden="true"/></span>
 </a>;
}
