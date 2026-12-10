import React, { lazy, Suspense } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { HOME_EXAM } from '../lib/exams';
import { PROFILE } from '../lib/examProfile';
import { Loading } from '../components/Shared';

const JeeRank = lazy(() => import('./JeeRank'));

// NeetLive (Phase 31): marks out of 720 and the app rank live on each result; the NEET UG rank and MBBS / BDS college tools wait for
// official NTA / MCC data the owner approves (PENDING_OWNER.md). No JEE counselling words, no college names.
function NeetRank() {
  const max = PROFILE.paper * 4;
  return <div className="rk-night rk-screen"><div className="rk-page" data-testid="rank-page">
    <header className="rk-hero">
      <small className="rk-kicker"><i aria-hidden="true" />NeetLive.ai · RANK</small>
      <h1 data-testid="rank-title">{PROFILE.key} marks aur rank</h1>
      <p>Marks {max} mein se, aur us par expected rank. <span className="rk-free">Free · bina login ke</span></p>
    </header>
    <section className="rk-stage" data-testid="rank-coming-soon">
      <div className="rk-stage-head"><div><h2>{PROFILE.key} rank aur MBBS / BDS college tools jald aa rahe hain</h2>
        <p>Tab tak har mock ke result mein aapke marks ({max} mein se), subject-wise split aur app rank dikhte hain.</p></div></div>
      <Button asChild><Link to="/my-tests" data-testid="rank-my-tests">Mere results dekho</Link></Button>
    </section>
    <p className="rk-foot" data-testid="rank-disclaimer">Saare numbers estimate honge, guarantee nahi. Counselling ke liye hamesha MCC aur NTA ke official portal dekho. NTA ya MCC se affiliated nahi.</p>
  </div></div>;
}

export default function Rank() {
  return HOME_EXAM === 'jee-main' ? <Suspense fallback={<Loading />}><JeeRank /></Suspense> : <NeetRank />;
}
