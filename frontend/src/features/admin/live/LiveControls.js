import React, { useState } from 'react';
import { toast } from 'sonner';
import { Power, Megaphone } from 'lucide-react';
import { put, post } from '../../../lib/api';
import { Button } from '../../../components/ui/button';

const HELP = {
  starts: 'Sirf naye test rukte hain. Jo test chal rahe hain, unke save aur submit chalte rehte hain.',
  pdf: 'Report PDF ka button "thodi der baad" dikhata hai. Baaki sab waisa hi.',
  share: 'Scorecard share ka button "thodi der baad" dikhata hai. Baaki sab waisa hi.',
  analysis: 'Students ko score dikhta hai, analysis ki jagah ek shaant note.',
  board: 'Students ko score dikhta hai, leaderboard ki jagah ek shaant note.',
};

function Switch({ name, label, on, reload }) {
  const [busy, setBusy] = useState(false);
  async function flip() {
    setBusy(true);
    try { const r = await put('/admin/live-day/switch', { name, on: !on }); toast.success(r.message); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <div className="ld-switch">
    <div><strong>{label}</strong><small>{HELP[name]}</small><small data-testid={'live-switch-' + name + '-state'} className={on ? 'ld-on' : ''}>{on ? ' · On' : ' · Off'}</small></div>
    <Button type="button" variant={on ? 'default' : 'outline'} disabled={busy} onClick={flip} data-testid={'live-switch-' + name}>{on ? 'Off karo' : 'On karo'}</Button>
  </div>;
}

function BannerForm({ value, reload }) {
  const [text, setText] = useState(value);
  const [busy, setBusy] = useState(false);
  async function save(next) {
    setBusy(true);
    try { const r = await put('/admin/live-day/banner', { text: next }); toast.success(r.message); setText(next); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <section className="ld-card" data-testid="live-banner-card"><h2><Megaphone size={16} aria-hidden="true" /> Students ke liye banner</h2>
    <p className="ld-muted">Sign-in kiye students ko 30 second ke andar dikhta hai. Shaant aur chhota rakho.</p>
    <div className="ld-form">
      <input className="ld-wide" value={text} maxLength={200} onChange={e => setText(e.target.value)} placeholder="Server par kaam chal raha hai, aapke answers safe hain" aria-label="Banner ke shabd" data-testid="live-banner-input" />
      <Button type="button" disabled={busy || !text.trim()} onClick={() => save(text)} data-testid="live-banner-save">Banner lagao</Button>
      <Button type="button" variant="outline" disabled={busy || !value} onClick={() => save('')} data-testid="live-banner-clear">Hatao</Button>
    </div>
    <p className="ld-muted" data-testid="live-banner-current">{value ? 'Abhi: ' + value : 'Abhi koi banner nahi.'}</p>
  </section>;
}

function AllClear({ d, reload }) {
  const [ask, setAsk] = useState(false), [busy, setBusy] = useState(false);
  const any = Object.entries(d.switches).some(([k, v]) => k !== 'email' && v) || !!d.banner;
  async function go() {
    setBusy(true);
    try { const r = await post('/admin/live-day/all-clear', {}); toast.success(r.message); setAsk(false); await reload(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  if (!ask) return <Button type="button" variant="outline" onClick={() => setAsk(true)} disabled={!any} data-testid="live-all-clear">Sab theek</Button>;
  return <div className="ld-confirm" role="alertdialog" aria-label="Sab theek" data-testid="live-all-clear-confirm">
    <p>Sab switch band aur banner hatayein?</p><small className="ld-muted">Din ka badhaya samay waisa hi rahega.</small>
    <div className="ld-form"><Button type="button" disabled={busy} onClick={go} data-testid="live-all-clear-yes">Haan, sab band karo</Button>
      <Button type="button" variant="outline" disabled={busy} onClick={() => setAsk(false)} data-testid="live-all-clear-no">Rehne do</Button></div>
  </div>;
}

export function LiveControls({ d, reload }) {
  return <div className="ld-grid">
    <section className="ld-card" data-testid="live-switches"><h2><Power size={16} aria-hidden="true" /> Switches (sab Off se shuru)</h2>
      <AllClear d={d} reload={reload} />
      {['starts', 'pdf', 'share', 'analysis', 'board'].map(k => <Switch key={k} name={k} label={d.names[k]} on={d.switches[k]} reload={reload} />)}
    </section>
    <BannerForm key={d.banner} value={d.banner} reload={reload} />
  </div>;
}
