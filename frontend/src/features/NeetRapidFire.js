// Rapid Fire on NeetLive (Phase 84): Witcircle hosts the game; the entry exists only while the owner's Rapid Fire switch is On,
// and it opens through the relay (an https play link from Witcircle). Off or not connected = a calm shell.
import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, Zap } from 'lucide-react';
import { relay } from '../lib/witcircle';
import { Calm } from './NeetRank';
import '../witcircle.css';

export default function NeetRapidFire() {
  const [r, setR] = useState({ state: 'loading' });
  const load = useCallback(async () => { setR({ state: 'loading' }); setR(await relay('/rapid-fire')); }, []);
  useEffect(() => { load(); }, [load]);
  return <main className="wc-page container" data-testid="neet-rapid-fire-page">
    <header className="wc-head"><span className="wc-kicker">NEET UG · Witcircle</span><h1><Zap size={22} aria-hidden="true" />Rapid Fire</h1></header>
    {r.state === 'loading' && <div className="wc-calm" data-testid="wc-loading"><Loader2 className="spin" size={18} /> Jud rahe hain…</div>}
    {(r.state === 'off' || r.state === 'retry') && <Calm onRetry={load} testId="wc-rapid-calm" />}
    {r.state === 'ok' && <div className="wc-card wc-wide" data-testid="wc-rapid">
      <p>15 second mein ek concept, doston se seedha muqabla.{r.data.live_players ? ` Abhi ${r.data.live_players} khel rahe hain.` : ''}</p>
      <a className="wc-btn" href={r.data.play_url} rel="noopener noreferrer" data-testid="wc-rapid-play">Khelo</a>
    </div>}
  </main>;
}
