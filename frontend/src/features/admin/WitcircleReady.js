// Super Admin › Witcircle feed › connection readiness (Phase 99): health, puller lag, cursors per feed, the two key slots (fingerprints only,
// retire one), the sandbox, the rate limit and the optional "changed" pings. Never a key value.
import React, { useState } from 'react';
import { toast } from 'sonner';
import { put } from '../../lib/api';
import { Button } from '../../components/ui/button';

const HEALTH = { ok: 'Theek', check: 'Dekho (errors ya der)', off: 'Off', waiting_for_first_pull: 'Pehle pull ka intezaar' };
const ago = (s) => (s == null ? 'abhi tak koi pull nahi' : s < 120 ? `${s} second pehle` : `${Math.round(s / 60)} minute pehle`);

function Keys({ keys, used, reload }) {
  const [busy, setBusy] = useState('');
  async function retire(slot) {
    setBusy(slot);
    try { const r = await put('/admin/witcircle-feed/keys', { retire: slot }); toast.success(`Key retire ho gayi (${r.fingerprint})`); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(''); }
  }
  return ['current', 'next'].map((slot) => {
    const k = keys[slot];
    return <div className="sol-admin-row" key={slot}>
      <div><strong>{slot === 'current' ? 'Key (abhi)' : 'Nayi key (badalte waqt)'}</strong>
        <small data-testid={'witcircle-key-' + slot}>{!k.set ? 'not set' : `set · ${k.fingerprint}${k.retired ? ' · retired' : ''}${used === slot && !k.retired ? ' · last used' : ''}`}</small></div>
      {k.set && !k.retired && <Button type="button" variant="outline" disabled={!!busy} onClick={() => retire(slot)} data-testid={'witcircle-key-retire-' + slot}>Retire karo</Button>}
    </div>;
  });
}

function Pings({ p, reload }) {
  const [busy, setBusy] = useState(false);
  async function flip() {
    setBusy(true);
    try { await put('/admin/witcircle-feed/pings', { on: !p.on }); toast.success(p.on ? 'Pings Off' : 'Pings On'); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <div className="sol-admin-row">
    <div><strong>"Changed" pings (Witcircle ko)</strong><small data-testid="witcircle-pings-state">{p.on ? 'On' : 'Off'} · bheje {p.sent}, fail {p.failed}</small></div>
    <Button type="button" variant="outline" disabled={busy || (!p.on && !p.server_set)} onClick={flip} data-testid="witcircle-pings-switch">{p.on ? 'Off karo' : 'On karo'}</Button>
  </div>;
}

export function WitcircleReady({ d, reload }) {
  if (!d.keys) return null;
  return <div data-testid="witcircle-ready">
    <h2 className="wc-admin-sub">Connection readiness</h2>
    <div className="sol-admin-row"><div><strong>Health</strong><small data-testid="witcircle-health">{HEALTH[d.health] || d.health}</small></div></div>
    <div className="sol-admin-row"><div><strong>Puller lag</strong><small data-testid="witcircle-lag">{ago(d.lag_seconds)}</small></div></div>
    <Keys keys={d.keys} used={d.last_key_used} reload={reload} />
    <div className="sol-admin-row"><div><strong>Sandbox key</strong><small data-testid="witcircle-sandbox">{d.sandbox_set ? 'set (sirf TEST sandbox data)' : 'not set'}</small></div></div>
    <div className="sol-admin-row"><div><strong>Rate limit</strong><small data-testid="witcircle-rate">{d.rate_per_minute} requests / minute / key, phir 429 + Retry-After</small></div></div>
    <Pings p={d.pings} reload={reload} />
    <ol className="sol-admin-top" data-testid="witcircle-cursors">
      {Object.entries(d.cursors).map(([f, c]) => <li key={f}><span>{f}</span><b>{c.last_cursor ?? '—'} / {c.head} · {c.behind} peeche</b></li>)}
    </ol>
  </div>;
}
