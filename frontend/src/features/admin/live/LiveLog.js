import React, { useState } from 'react';
import { toast } from 'sonner';
import { Bell, ScrollText } from 'lucide-react';
import { post } from '../../../lib/api';
import { Button } from '../../../components/ui/button';

const when = t => new Date(t * 1000).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata', day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });

export function LiveAlerts({ d }) {
  return <section className="ld-card" data-testid="live-alerts"><h2><Bell size={16} aria-hidden="true" /> Alerts</h2>
    {d.alerts.length ? d.alerts.map((a, i) => <div key={i} className={'ld-alert ' + a.level} data-testid={'live-alert-' + i}>{a.text}</div>)
      : <p className="ld-muted" data-testid="live-alerts-none">Sab theek hai. Koi alert nahi.</p>}
    <p className="ld-muted" data-testid="live-email-state">Email alerts: Off · {d.email.pending}</p>
  </section>;
}

export function LiveLog({ rows, reload }) {
  const [note, setNote] = useState(''), [busy, setBusy] = useState(false);
  async function add() {
    setBusy(true);
    try { await post('/admin/live-day/incident', { note: note.trim() }); setNote(''); await reload(); toast.success('Note jud gaya.'); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <section className="ld-card" data-testid="live-incidents"><h2><ScrollText size={16} aria-hidden="true" /> Incident log</h2>
    <div className="ld-form"><input className="ld-wide" value={note} maxLength={500} onChange={e => setNote(e.target.value)} placeholder="Kya hua, kya kiya" aria-label="Incident note" data-testid="live-incident-input" />
      <Button type="button" disabled={busy || !note.trim()} onClick={add} data-testid="live-incident-save">Jodo</Button></div>
    {rows.length ? <ol className="ld-log" data-testid="live-incident-list">{rows.map((r, i) => <li key={i}><small>{when(r.at)} · {r.kind}</small>{r.text}</li>)}</ol>
      : <p className="ld-muted" data-testid="live-incident-empty">Abhi tak kuch nahi likha.</p>}
  </section>;
}
