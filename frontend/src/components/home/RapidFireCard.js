import React from 'react';
import {ChevronRight} from 'lucide-react';
import {ARENA,IN_BROWSER} from '../../lib/rapidFire';
import '../../rapidfire.css';

// Rapid Fire card on Home and the landing page (owner, 5 Dec 2026): laptop, desktop, iPhone and iPad only; it opens the app's
// browser Rapid Fire in the same tab (app book 5.3). Android phones and tablets never see it. Line from the app's reply (rf v1, R2, 6 Dec 2026): for everyone, no match link needed.
export function RapidFireCard({testId='home-rapid-fire-card'}){
 if(!IN_BROWSER)return null;
 return <a href={ARENA} className="rf-card" aria-label="Rapid Fire: play now in your browser" data-testid={testId}>
  <span className="rf-gem" aria-hidden="true"><img src="/brand/rapid-fire.webp" alt="" width="177" height="300" decoding="async"/></span>
  <span className="rf-body"><span className="rf-title">RAPID FIRE</span><span className="rf-sub" data-testid={testId+'-sub'}>Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo.</span></span>
  <span className="rf-play" data-testid={testId+'-play'}>Play now<ChevronRight size={18} aria-hidden="true"/></span>
 </a>;
}
