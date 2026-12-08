// Super Admin › Solution › "Sirf mera hal dikhao": where a question has its own solution, students see only that one. Off = as before.
import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, ShieldCheck } from 'lucide-react';
import { toast } from 'sonner';
import { api, put } from '../../lib/api';
import { Switch } from '../../components/ui/switch';

const Place = ({ p }) => <li className="sol-one-place" data-testid={'one-solution-place-' + p.key}>
  <div><strong>{p.name}</strong><small>{p.both ? `${p.both} sawaal mein aaj dono hal dikhte hain` : 'Kahin dono hal nahi dikhte'}</small></div>
  {p.examples.length > 0 && <ul>{p.examples.map((x, i) => <li key={i}>{x.paper} · Q{x.number ?? '?'}</li>)}</ul>}
</li>;

export function OneSolution() {
  const [d, setD] = useState(null), [busy, setBusy] = useState(false), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/one-solution').then((x) => { setD(x); setError(''); }).catch((e) => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);
  async function flip(on) {
    setBusy(true);
    try { const r = await put('/admin/one-solution', { on }); toast.success(r.message); await load(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  if (error && !d) return <section className="card" data-testid="one-solution-error"><p>{error}</p></section>;
  if (!d) return <section className="card"><Loader2 className="spin" /></section>;
  return <section className="card sol-one" data-testid="one-solution">
    <div className="sol-one-head">
      <div><h2><ShieldCheck size={18} /> Sirf mera hal dikhao</h2>
        <p>On: jis sawaal ka apna hal hai (upload mein likha, ya hal ki photo), student ko sirf wahi dikhega. AI ka hal delete nahi hota, bas chhupta hai. Off: sab pehle jaisa.</p></div>
      <Switch checked={d.on} disabled={busy} onCheckedChange={flip} aria-label="Sirf mera hal dikhao" data-testid="one-solution-switch" />
    </div>
    <p className="sol-one-state" data-testid="one-solution-state">{d.on ? 'On' : 'Off'}{d.at ? ` · ${new Date(d.at * 1000).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })}` : ''}</p>
    <h3>Aaj kahan dono hal dikhte hain</h3>
    <ul className="sol-one-places">{d.places.map((p) => <Place key={p.key} p={p} />)}</ul>
    <p className="sol-one-note" data-testid="one-solution-note">{d.note}</p>
  </section>;
}
