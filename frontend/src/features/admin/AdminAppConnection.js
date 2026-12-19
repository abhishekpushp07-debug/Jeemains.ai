// Super Admin › App connection (Phase 107 D, NeetLive only): the key the Witcircle app's server sends in X-JL-Relay.
// "Naya app key banao" shows the key ONCE (copy button); afterwards only fingerprint / created / last used. Max 2 working keys.
import React, { useCallback, useEffect, useState } from 'react';
import { KeyRound, Copy, Download } from 'lucide-react';
import { toast } from 'sonner';
import { api, post, downloadFile } from '../../lib/api';
import { Button } from '../../components/ui/button';
import { RapidFireKeys } from '../../components/admin/RapidFireKeys';

// Phase 109 D: the files the app team needs, owner-only (no key in any of them).
function TeamFiles() {
  const [files, setFiles] = useState(null), [open, setOpen] = useState(null);
  useEffect(() => { api('/admin/app-files').then((d) => { setFiles(d.files); setOpen(d.open_questions); }).catch(() => setFiles([])); }, []);
  const get = async (n) => { try { await downloadFile(`/admin/app-files/${n}`, n); } catch (e) { toast.error(e.message); } };
  return <div className="sol-admin-row" data-testid="app-files"><div><strong>App team ke liye files</strong>
    <small>Contract, handover message{open != null && <span data-testid="app-files-open"> ({open} khule sawaal)</span>} aur chapter files. Inmein koi key nahi hai: keys alag se bhejo.</small></div>
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>{(files || []).map((f) => <Button key={f.name} type="button" variant="outline" onClick={() => get(f.name)}
      data-testid={`app-file-${f.name.replace(/[^a-z0-9]+/gi, '-').toLowerCase()}`}><Download size={16} /> {f.name}</Button>)}</div></div>;
}

const when = (t) => (t ? new Date(t).toLocaleString('en-IN') : 'abhi tak nahi');

function Fresh({ k, done }) {
  const copy = async () => { try { await navigator.clipboard.writeText(k.key); toast.success('Key copy ho gayi'); } catch (e) { toast.error('Copy nahi hua, haath se select karo'); } };
  return <div className="sol-admin-row" data-testid="app-key-fresh">
    <div><strong>Nayi key (sirf abhi dikhegi)</strong>
      <small>Isse abhi copy karke app ki team ko alag se (secure tareeke se) bhejo. Yeh dobara kabhi nahi dikhegi.</small>
      <code data-testid="app-key-fresh-value" style={{ wordBreak: 'break-all', userSelect: 'all' }}>{k.key}</code></div>
    <div style={{ display: 'flex', gap: 8 }}>
      <Button type="button" onClick={copy} data-testid="app-key-copy"><Copy size={16} /> Copy</Button>
      <Button type="button" variant="outline" onClick={done} data-testid="app-key-fresh-done">Ho gaya, chhupao</Button>
    </div>
  </div>;
}

function KeyRow({ k, canRetire, retire, busy }) {
  return <div className="sol-admin-row" data-testid={'app-key-row-' + k.fingerprint}>
    <div><strong>Key · {k.fingerprint}{k.active ? '' : ' · retired'}</strong>
      <small data-testid={'app-key-meta-' + k.fingerprint}>Bani: {when(k.created_at)} · Aakhri use: {when(k.last_used_at)}{k.retired_at ? ` · Retire: ${when(k.retired_at)}` : ''}</small></div>
    {k.active && <Button type="button" variant="outline" disabled={!canRetire || busy} onClick={() => retire(k)} data-testid={'app-key-retire-' + k.fingerprint}>Retire karo</Button>}
  </div>;
}

export default function AdminAppConnection() {
  const [d, setD] = useState(null);
  const [fresh, setFresh] = useState(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => { try { setD(await api('/admin/app-keys')); } catch (e) { toast.error(e.message); } }, []);
  useEffect(() => { load(); }, [load]);
  async function make() {
    setBusy(true);
    try { setFresh(await post('/admin/app-keys', {})); await load(); } catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  async function retire(k) {
    setBusy(true);
    try { await post(`/admin/app-keys/${k.id}/retire`, {}); toast.success(`Key ${k.fingerprint} retire ho gayi`); await load(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <section className="admin-page" data-testid="app-connection-page"><div className="sol-admin">
    <h1 style={{ display: "flex", alignItems: "center", gap: 8 }}><KeyRound size={22} /> App connection</h1>
    <p className="admin-note">Witcircle app ka server is key se aapke students ki taraf se NeetLive se baat karta hai. Ek waqt mein zyada se zyada 2 key chalti hain: nayi banao, app mein lagao, phir purani retire karo.</p>
    {fresh && <Fresh k={fresh} done={() => setFresh(null)} />}
    <div className="sol-admin-row"><div><strong>Chalti keys: <span data-testid="app-key-active-count">{d ? d.active : '…'}</span> / {d ? d.max_active : 2}</strong>
      <small>Purani key retire karne se pehle nayi key app mein lagwa lo. Aakhri chalti key retire nahi hoti.</small></div>
      <Button type="button" disabled={busy || !d || d.active >= d.max_active} onClick={make} data-testid="app-key-create">Naya app key banao</Button></div>
    {d && d.keys.length === 0 && <p className="admin-note" data-testid="app-key-empty">Abhi koi key nahi bani.</p>}
    {d && d.keys.map((k) => <KeyRow key={k.id} k={k} canRetire={d.active > 1} retire={retire} busy={busy} />)}
    <RapidFireKeys />
    <TeamFiles />
  </div></section>;
}
