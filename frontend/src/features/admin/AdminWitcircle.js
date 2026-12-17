// Super Admin › Witcircle feed (Phase 83): the NEET supply feed for Witcircle's server. Switch (Off by default), whether the shared key
// is set (never its value), the last pull and the errors of the last 24 hours.
import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, Radio } from 'lucide-react';
import { toast } from 'sonner';
import { api, put } from '../../lib/api';
import { usePageTitle } from '../../lib/pageMeta';
import { ErrorBox } from '../../components/Shared';
import { Button } from '../../components/ui/button';
import '../../components/player/solution.css';
import '../../witcircle.css';
import { WitcircleReady } from './WitcircleReady';
import { AdminWitcard } from './AdminWitcard';

const when = (t) => (t ? new Date(t * 1000).toLocaleString('en-IN') : 'Abhi tak koi pull nahi');

function Log({ rows }) {
  if (!rows.length) return <p className="sol-admin-empty" data-testid="witcircle-log-empty">Abhi tak Witcircle ne kuch nahi maanga.</p>;
  return <ol className="sol-admin-top" data-testid="witcircle-log">
    {rows.map((r, i) => <li key={i}><span>{when(r.at)} · {r.door} · cursor {r.cursor ?? '-'}</span><b>{r.outcome} · {r.count}</b></li>)}
  </ol>;
}

function Relays({ r, reload }) {
  const [busy, setBusy] = useState('');
  if (!r) return null;
  const ready = r.server_set && r.key_set !== false;
  async function flip(k) {
    setBusy(k);
    try { await put('/admin/witcircle-relays', { [k]: !r[k] }); toast.success(`${k === 'rank' ? 'Rank' : 'Rapid Fire'} ${r[k] ? 'Off' : 'On'}`); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(''); }
  }
  return <div data-testid="witcircle-relays">
    <h2 className="wc-admin-sub">Witcircle se wapas (Rank, Rapid Fire)</h2>
    {!ready && <p className="ch-muted" data-testid="witcircle-relays-hint">Server aur key set hone par hi On ho sakta hai.</p>}
    <div className="sol-admin-row"><div><strong>Server</strong><small data-testid="witcircle-server-state">{r.server_set ? 'Server: set' : 'Server: not set'}</small></div></div>
    {[['rank', 'Rank (NEET rank & college predictor, Dream, Mission)'], ['rapid_fire', 'Rapid Fire']].map(([k, label]) => <div className="sol-admin-row" key={k}>
      <div><strong>{label}</strong><small data-testid={'witcircle-' + k + '-state'}>{r[k] ? 'On' : 'Off'}</small></div>
      <Button type="button" disabled={!!busy || (!r[k] && !ready)} onClick={() => flip(k)} data-testid={'witcircle-' + k + '-switch'}>{r[k] ? 'Off karo' : 'On karo'}</Button>
    </div>)}
    <div className="sol-admin-row"><div><strong>Relay errors (24 ghante)</strong><small data-testid="witcircle-relay-errors">{r.relay_errors_24h}</small></div></div>
    <div className="sol-admin-row"><div><strong>Breaker</strong><small data-testid="witcircle-breaker">{r.breaker.state === 'open' ? `Khula (${when(r.breaker.open_until)} tak)` : 'Band (theek)'}</small></div></div>
  </div>;
}

export default function AdminWitcircle() {
  usePageTitle('Witcircle feed');
  const [d, setD] = useState(null), [busy, setBusy] = useState(false), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/witcircle-feed').then((x) => { setD(x); setError(''); }).catch((e) => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);
  if (error && !d) return <ErrorBox message={error} />;
  if (!d) return <Loader2 className="spin" />;
  async function flip() {
    setBusy(true);
    try { await put('/admin/witcircle-feed', { on: !d.on }); toast.success(d.on ? 'Witcircle feed Off' : 'Witcircle feed On'); await load(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <>
  <section className="sol-admin" data-testid="witcircle-feed-card">
    <header><span className="solution-kicker"><Radio size={15} aria-hidden="true" /> NEET UG → Witcircle</span><h1>Witcircle feed</h1>
      <p>NEET ka saara Live content Witcircle ke server ko, signed aur version {d.version}. Off ho ya key na ho to har door 503 off deta hai.</p></header>
    <div className="sol-admin-row">
      <div><strong>Switch</strong><small data-testid="witcircle-switch-state">{d.on ? 'On' : 'Off'}</small></div>
      <Button type="button" disabled={busy || (!d.on && !d.key_set)} onClick={flip} data-testid="witcircle-switch">{d.on ? 'Off karo' : 'On karo'}</Button>
    </div>
    {!d.key_set && !d.on && <p className="ch-muted" data-testid="witcircle-switch-hint">Pehle shared key set karni hai, tabhi On ho sakta hai.</p>}
    <div className="sol-admin-row"><div><strong>Key</strong><small data-testid="witcircle-key-state">{d.key_set ? 'Key: set' : 'Key: not set'}</small></div></div>
    <div className="sol-admin-row"><div><strong>Last pull</strong><small data-testid="witcircle-last-pull">{when(d.last_pull?.at)}</small></div></div>
    <div className="sol-admin-row"><div><strong>Errors (24 ghante)</strong><small data-testid="witcircle-errors">{d.errors_24h}</small></div></div>
    <div className="sol-admin-row"><div><strong>Mana kiye (aaj)</strong><small data-testid="witcircle-refused">{Object.entries(d.refused_today || {}).map(([k, v]) => `${k} ${v}`).join(' · ') || '0'}</small></div></div>
    <WitcircleReady d={d} reload={load} />
    <Relays r={d.relays} reload={load} />
    <Log rows={d.log} />
  </section>
  <AdminWitcard />
  </>;
}
