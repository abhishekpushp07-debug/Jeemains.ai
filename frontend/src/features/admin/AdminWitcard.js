// Super Admin › Witcircle feed › Wit Card (Phase 105): the second partner app on the same feed v1. Pull-only (no relays, no pings).
// Switch (Off by default), health, lag, cursors, key fingerprints (never a key) and retire. Rank / Dream / Mission / Rapid Fire come from Witcircle.
import React, { useCallback, useEffect, useState } from 'react';
import { CreditCard } from 'lucide-react';
import { toast } from 'sonner';
import { api, put } from '../../lib/api';
import { Button } from '../../components/ui/button';

const HEALTH = { ok: 'Theek', check: 'Dekho (errors ya der)', off: 'Off', waiting_for_first_pull: 'Pehle pull ka intezaar' };
const ago = (s) => (s == null ? 'abhi tak koi pull nahi' : s < 120 ? `${s} second pehle` : `${Math.round(s / 60)} minute pehle`);
const Row = ({ label, id, children }) => <div className="sol-admin-row"><div><strong>{label}</strong><small data-testid={id}>{children}</small></div></div>;

function Keys({ d, reload }) {
  const [busy, setBusy] = useState('');
  async function retire(slot) {
    setBusy(slot);
    try { const r = await put('/admin/witcard-feed/keys', { retire: slot }); toast.success(`Wit Card key retire ho gayi (${r.fingerprint})`); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(''); }
  }
  return ['current', 'next'].map((slot) => {
    const k = d.keys[slot];
    return <div className="sol-admin-row" key={slot}>
      <div><strong>{slot === 'current' ? 'Key (abhi)' : 'Nayi key (badalte waqt)'}</strong>
        <small data-testid={'witcard-key-' + slot}>{!k.set ? 'not set' : `set · ${k.fingerprint}${k.retired ? ' · retired' : ''}${k.clash ? ' · mana' : ''}${d.last_key_used === slot && !k.retired ? ' · last used' : ''}`}</small></div>
      {k.set && !k.retired && !k.clash && <Button type="button" variant="outline" disabled={!!busy} onClick={() => retire(slot)} data-testid={'witcard-key-retire-' + slot}>Retire karo</Button>}
    </div>;
  });
}

export function AdminWitcard() {
  const [d, setD] = useState(null), [busy, setBusy] = useState(false), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/witcard-feed').then((x) => { setD(x); setError(''); }).catch((e) => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);
  if (!d) return error ? <p className="ch-muted" data-testid="witcard-error">{error}</p> : null;
  async function flip() {
    setBusy(true);
    try { await put('/admin/witcard-feed', { on: !d.on }); toast.success(d.on ? 'Wit Card feed Off' : 'Wit Card feed On'); await load(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <section className="sol-admin" data-testid="witcard-feed-card">
    <header><span className="solution-kicker"><CreditCard size={15} aria-hidden="true" /> NEET UG → Wit Card</span><h1>Wit Card feed</h1>
      <p>Wahi NEET feed version {d.version}, Wit Card ke server ko, apni alag key se. Sirf pull: Rank, Dream, Mission aur Rapid Fire Wit Card ko Witcircle ke server se milte hain.</p></header>
    {d.clash && <p className="ch-muted" data-testid="witcard-clash">{d.clash_message}</p>}
    <div className="sol-admin-row">
      <div><strong>Switch</strong><small data-testid="witcard-switch-state">{d.on ? 'On' : 'Off'}</small></div>
      <Button type="button" disabled={busy || (!d.on && !d.key_set)} onClick={flip} data-testid="witcard-switch">{d.on ? 'Off karo' : 'On karo'}</Button>
    </div>
    {!d.key_set && !d.on && <p className="ch-muted" data-testid="witcard-switch-hint">Pehle Wit Card ki key set karni hai, tabhi On ho sakta hai.</p>}
    <Row label="Health" id="witcard-health">{HEALTH[d.health] || d.health}</Row>
    <Row label="Puller lag" id="witcard-lag">{ago(d.lag_seconds)}</Row>
    <Keys d={d} reload={load} />
    <Row label="Sandbox key" id="witcard-sandbox">{d.sandbox_set ? 'set (sirf TEST sandbox data)' : 'not set'}</Row>
    <Row label="Rate limit" id="witcard-rate">{d.rate_per_minute} requests / minute / key, phir 429 + Retry-After</Row>
    <Row label="Errors (24 ghante)" id="witcard-errors">{d.errors_24h}</Row>
    <Row label="Mana kiye (aaj)" id="witcard-refused">{Object.entries(d.refused_today || {}).map(([k, v]) => `${k} ${v}`).join(' · ') || '0'}</Row>
    <ol className="sol-admin-top" data-testid="witcard-cursors">
      {Object.entries(d.cursors).map(([f, c]) => <li key={f}><span>{f}</span><b>{c.last_cursor ?? '—'} / {c.head} · {c.behind} peeche</b></li>)}
    </ol>
  </section>;
}
