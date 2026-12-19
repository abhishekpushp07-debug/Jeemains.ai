// Phase 113 (NeetLive only): the Rapid Fire key the app's server sends on exchange / check, and NeetLive sends on the sign-out push.
// Shown once with Copy; afterwards only "key bana hua hai · date" and the last exchange / check / push. Separate from the app keys above.
import React, { useCallback, useEffect, useState } from 'react';
import { Zap, Copy } from 'lucide-react';
import { toast } from 'sonner';
import { api, post } from '../../lib/api';
import { Button } from '../ui/button';

const when = (t) => (t ? new Date(t * 1000).toLocaleString('en-IN') : 'abhi tak nahi');
const LABEL = { exchange: 'Aakhri sign-in (exchange)', check: 'Aakhri check', push: 'Aakhri sign-out push' };

function Fresh({ k, done }) {
  const copy = async () => { try { await navigator.clipboard.writeText(k.key); toast.success('Rapid Fire key copy ho gayi'); } catch (e) { toast.error('Copy nahi hua, haath se select karo'); } };
  return <div className="sol-admin-row" data-testid="rf-key-fresh">
    <div><strong>Nayi Rapid Fire key (sirf abhi dikhegi)</strong>
      <small>Abhi copy karke app ke Rapid Fire card mein paste karo. Yeh dobara kabhi nahi dikhegi.</small>
      <code data-testid="rf-key-fresh-value" style={{ wordBreak: 'break-all', userSelect: 'all' }}>{k.key}</code></div>
    <div style={{ display: 'flex', gap: 8 }}>
      <Button type="button" onClick={copy} data-testid="rf-key-copy"><Copy size={16} /> Copy</Button>
      <Button type="button" variant="outline" onClick={done} data-testid="rf-key-fresh-done">Ho gaya, chhupao</Button>
    </div>
  </div>;
}

function Meter({ m }) {
  return <small data-testid="rf-key-meter">{Object.entries(LABEL).map(([k, l]) => <span key={k} data-testid={`rf-key-meter-${k}`} style={{ display: 'block' }}>
    {l}: {m?.[k] ? `${when(m[k].at)} · ${m[k].result}` : 'abhi tak nahi'}</span>)}</small>;
}

export function RapidFireKeys() {
  const [d, setD] = useState(null), [fresh, setFresh] = useState(null), [busy, setBusy] = useState(false);
  const load = useCallback(async () => { try { setD(await api('/admin/rapid-fire-keys')); } catch (e) { toast.error(e.message); } }, []);
  useEffect(() => { load(); }, [load]);
  const act = async (fn) => { setBusy(true); try { await fn(); await load(); } catch (e) { toast.error(e.message); } finally { setBusy(false); } };
  const make = () => act(async () => setFresh(await post('/admin/rapid-fire-keys', {})));
  const retire = (k) => act(async () => { await post(`/admin/rapid-fire-keys/${k.id}/retire`, {}); toast.success(`Rapid Fire key ${k.fingerprint} retire ho gayi`); });
  return <div data-testid="rf-keys">
    <h2 style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 24 }}><Zap size={18} /> Rapid Fire key</h2>
    <p className="admin-note">Isse NEET Rapid Fire student ko uske NeetLive naam se khelne deta hai. Yeh upar wali app keys se alag hai. Banao, app ke Rapid Fire card mein paste karo, app team ko "keys ready" bolo, phir Redeploy.</p>
    {fresh && <Fresh k={fresh} done={() => setFresh(null)} />}
    <div className="sol-admin-row"><div><strong data-testid="rf-key-status">{!d ? '…' : d.active ? `Key bana hua hai · ${when(d.keys.find((k) => k.active)?.created_at)}` : 'Abhi koi Rapid Fire key nahi bani (Rapid Fire sab ko guest ki tarah kholta hai)'}</strong>
      <Meter m={d?.meter} /></div>
      <Button type="button" disabled={busy || !d || d.active >= d.max_active} onClick={make} data-testid="rf-key-create">Rapid Fire key banao</Button></div>
    {d && d.keys.map((k) => <div className="sol-admin-row" key={k.id} data-testid={'rf-key-row-' + k.fingerprint}>
      <div><strong>Key · {k.fingerprint}{k.active ? '' : ' · retired'}</strong>
        <small>Bani: {when(k.created_at)}{k.retired_at ? ` · Retire: ${when(k.retired_at)}` : ''}</small></div>
      {k.active && <Button type="button" variant="outline" disabled={busy || d.active < 2} onClick={() => retire(k)} data-testid={'rf-key-retire-' + k.fingerprint}>Retire karo</Button>}
    </div>)}
  </div>;
}
