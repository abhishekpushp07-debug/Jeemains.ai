// NEET rank & college predictor (Phase 84): Witcircle hosts it; NeetLive shows it through the relays. States: off (calm shell),
// not connected (Try again), loading, connected. A failure never signs the student out.
import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { GraduationCap, Loader2, RefreshCw, Target, Users } from 'lucide-react';
import { useAuth } from '../lib/auth';
import { CALM, relay } from '../lib/witcircle';
import '../witcircle.css';
import { RealNeetRank } from '../components/rank/RealNeetRank';

export function Calm({ onRetry, testId = 'wc-calm' }) {
  return <div className="wc-calm" role="status" data-testid={testId}>
    <p>{CALM}</p>
    {onRetry && <button type="button" className="wc-btn" onClick={onRetry} data-testid={testId + '-retry'}><RefreshCw size={16} aria-hidden="true" /> Try again</button>}
  </div>;
}

function Meter({ m }) {
  const pct = Math.max(0, Math.min(100, (m.score / 720) * 100));
  return <div className="wc-card" data-testid="wc-dream">
    <h2><Target size={18} aria-hidden="true" /> Dream meter</h2>
    <div className="wc-meter" role="meter" aria-valuemin={0} aria-valuemax={720} aria-valuenow={m.score} aria-label="Dream meter, 720 mein se">
      <i style={{ width: pct + '%' }} />
    </div>
    <p className="wc-big" data-testid="wc-dream-score"><b>{m.score}</b> / 720</p>
    {m.mocks != null && <small>{m.mocks} full mock ke hisaab se</small>}
  </div>;
}

function Mission({ c }) {
  return <div className="wc-card" data-testid="wc-mission">
    <h2><Users size={18} aria-hidden="true" /> Mission</h2>
    <ul className="wc-counts">{Object.entries(c).map(([k, v]) => <li key={k} data-testid={'wc-mission-' + k}><b>{v}</b><span>{k}</span></li>)}</ul>
  </div>;
}

function Predictor() {
  const [score, setScore] = useState(''), [cat, setCat] = useState('General'), [r, setR] = useState(null), [busy, setBusy] = useState(false);
  const go = async (e) => {
    e?.preventDefault();
    const n = Number(score);
    if (!Number.isInteger(n) || n < 0 || n > 720) { setR({ state: 'bad' }); return; }
    setBusy(true); setR(await relay('/rank/predict', { score: n, category: cat })); setBusy(false);
  };
  return <div className="wc-card wc-wide" data-testid="wc-predictor">
    <h2><GraduationCap size={18} aria-hidden="true" /> Rank aur college</h2>
    <form onSubmit={go} className="wc-form">
      <label>NEET score (0–720)<input inputMode="numeric" value={score} onChange={(e) => setScore(e.target.value.replace(/\D/g, '').slice(0, 3))} data-testid="wc-score-input" /></label>
      <label>Category<select value={cat} onChange={(e) => setCat(e.target.value)} data-testid="wc-category">{['General', 'OBC', 'SC', 'ST', 'EWS'].map((c) => <option key={c}>{c}</option>)}</select></label>
      <button type="submit" className="wc-btn" disabled={busy} data-testid="wc-predict">{busy ? <Loader2 className="spin" size={16} /> : 'Rank dekho'}</button>
    </form>
    {r?.state === 'bad' && <p className="wc-note" data-testid="wc-score-bad">Score 0 se 720 ke beech likhiye.</p>}
    {r && (r.state === 'retry' || r.state === 'off') && <Calm onRetry={go} testId="wc-predict-calm" />}
    {r?.state === 'ok' && <div data-testid="wc-rank-result">
      <p className="wc-big">Expected rank <b data-testid="wc-rank-expected">{r.data.rank.expected.toLocaleString('en-IN')}</b>
        {r.data.rank.low && <small> ({r.data.rank.low.toLocaleString('en-IN')}–{r.data.rank.high.toLocaleString('en-IN')})</small>}</p>
      <ol className="wc-colleges">{r.data.colleges.map((c, i) => <li key={i} data-testid={'wc-college-' + i}><b>{c.name}</b>
        <span>{[c.state, c.quota, c.course].filter(Boolean).join(' · ')}{c.closing_rank ? ` · closing rank ${c.closing_rank.toLocaleString('en-IN')}` : ''}</span></li>)}</ol>
    </div>}
  </div>;
}

export default function NeetRank() {
  const { user } = useAuth();
  const [meta, setMeta] = useState({ state: 'loading' }), [dream, setDream] = useState(null), [mission, setMission] = useState(null);
  const [real, setReal] = useState(null);   // Phase 109: true = the real Rank API serves, so the Phase 84 relay is not asked (no 503 noise)
  const load = useCallback(async () => {
    setMeta({ state: 'loading' });
    const m = await relay('/rank/meta');
    setMeta(m);
    if (m.state === 'ok' && user) {
      const [d, s] = await Promise.all([relay('/dream'), relay('/mission')]);
      setDream(d); setMission(s);
    }
  }, [user]);
  useEffect(() => { if (real === false) load(); else if (real) setMeta({ state: 'real' }); }, [load, real]);
  return <main className="wc-page container" data-testid="neet-rank-page">
    <header className="wc-head"><span className="wc-kicker">NEET UG · Witcircle</span><h1>NEET rank &amp; college predictor</h1></header>
    <RealNeetRank onServing={setReal} />
    {meta.state === 'loading' && <div className="wc-calm" data-testid="wc-loading"><Loader2 className="spin" size={18} /> Jud rahe hain…</div>}
    {(meta.state === 'off' || meta.state === 'retry') && <Calm onRetry={load} testId="wc-rank-calm" />}
    {meta.state === 'ok' && <div className="wc-grid">
      <Predictor />
      {!user && <div className="wc-card" data-testid="wc-signin"><p>Dream meter aur Mission dekhne ke liye <Link to="/login">sign in</Link> kariye.</p></div>}
      {dream && (dream.state === 'ok' ? <Meter m={dream.data.meter} /> : <Calm onRetry={load} testId="wc-dream-calm" />)}
      {mission && (mission.state === 'ok' ? <Mission c={mission.data.counts} /> : <Calm onRetry={load} testId="wc-mission-calm" />)}
    </div>}
  </main>;
}
