// Super Admin › Infra (Phase 100, NeetLive only): each scale piece, its env NAMES and its state. Never a value.
import React, { useEffect, useState } from 'react';
import { Loader2, Server } from 'lucide-react';
import { api } from '../../lib/api';
import { usePageTitle } from '../../lib/pageMeta';
import { ErrorBox } from '../../components/Shared';
import '../../live-day.css';

const WORDS = { connected: 'Connected', fallback: 'Fallback (aaj wala raasta)', 'not set': 'Not set (aaj wala raasta)' };

export default function AdminInfra() {
  usePageTitle('Infra');
  const [d, setD] = useState(null), [error, setError] = useState('');
  useEffect(() => {
    const load = () => api('/admin/infra').then(setD).catch(e => setError(e.message));
    load(); const t = setInterval(load, 15000); return () => clearInterval(t);
  }, []);
  if (error && !d) return <ErrorBox message={error} />;
  if (!d) return <Loader2 className="spin" data-testid="infra-loading" />;
  return <div className="ld" data-testid="infra-page">
    <header className="ld-head"><div><span className="solution-kicker"><Server size={15} aria-hidden="true" /> NEET UG · INFRA</span><h1>Infra</h1>
      <p>Har piece ka haal. Kuch set nahi hai to sab aaj ke raaste se chalta hai. Yahan kabhi koi secret value nahi dikhti, sirf env ke naam.</p></div></header>
    {d.alerts.map((a, i) => <div key={i} className="ld-alert high" data-testid={'infra-alert-' + i}>{a.text}</div>)}
    <div className="ld-grid">{d.pieces.map(p => <section className="ld-card" key={p.piece} data-testid={'infra-piece-' + p.piece}>
      <h2>{p.piece.replace('_', ' ')}</h2>
      <div className="ld-kv"><small>State</small><b data-testid={'infra-state-' + p.piece} className={p.status === 'fallback' ? 'ld-on' : ''}>{WORDS[p.status] || p.status}</b></div>
      {p.kind && <div className="ld-kv"><small>Kind</small><b>{p.kind}</b></div>}
      {p.ping_ms != null && <div className="ld-kv"><small>Ping</small><b>{p.ping_ms} ms</b></div>}
      {p.errors != null && <div className="ld-kv"><small>Errors / hits</small><b>{p.errors} / {p.hits}</b></div>}
      <p className="ld-muted">Env: {p.env.join(', ')}</p>{p.note && <p className="ld-muted">{p.note}</p>}
    </section>)}</div>
  </div>;
}
