// Super Admin › Solution: during a JEE Main paper, which kinds of paper show the Solution button (Off / test accounts / everyone).
import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, Save, BookOpenCheck } from 'lucide-react';
import { toast } from 'sonner';
import { api, put } from '../../lib/api';
import { usePageTitle } from '../../lib/pageMeta';
import { ErrorBox } from '../../components/Shared';
import { Button } from '../../components/ui/button';
import { OneSolution } from './OneSolution';
import '../../components/player/solution.css';

const NAMES = { off: 'Off', test: 'Sirf test accounts', all: 'Sab students' };

function KindRow({ k, value, onPick }) {
  return <div className="sol-admin-row" data-testid={'solution-kind-' + k.key}>
    <div><strong>{k.label}</strong><small>{k.opens} baar khula</small></div>
    <div className="sol-admin-seg" role="radiogroup" aria-label={k.label}>
      {Object.entries(NAMES).map(([s, n]) => <button key={s} type="button" role="radio" aria-checked={value === s} className={value === s ? 'on is-' + s : ''}
        data-testid={`solution-kind-${k.key}-${s}`} onClick={() => onPick(s)}>{n}</button>)}
    </div>
  </div>;
}

function Top({ top }) {
  if (!top.length) return <p className="sol-admin-empty" data-testid="solution-top-empty">Abhi kisi ne paper mein solution nahi khola.</p>;
  return <ol className="sol-admin-top" data-testid="solution-top">
    {top.map((t) => <li key={t.question_id + t.set_id}><span>{t.title} · Q{t.number ?? '?'}</span><b>{t.opens}</b></li>)}
  </ol>;
}

export default function AdminSolution() {
  usePageTitle('Solution button');
  const [d, setD] = useState(null), [pick, setPick] = useState({}), [busy, setBusy] = useState(false), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/solution').then((x) => { setD(x); setPick(Object.fromEntries(x.kinds.map((k) => [k.key, k.state]))); setError(''); })
    .catch((e) => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);
  if (error && !d) return <ErrorBox message={error} />;
  if (!d) return <Loader2 className="spin" />;
  const changed = Object.fromEntries(Object.entries(pick).filter(([k, v]) => d.kinds.find((x) => x.key === k)?.state !== v));
  async function save() {
    setBusy(true);
    try { const r = await put('/admin/solution/switches', { switches: changed, expected_revision: d.revision }); setD(r); toast.success('Solution switches save ho gaye.'); }
    catch (e) { toast.error(e.message); load(); } finally { setBusy(false); }
  }
  return <div className="sol-admin" data-testid="admin-solution-page">
    <header><span className="solution-kicker"><BookOpenCheck size={15} /> JEE Main</span><h1>Solution button (paper ke dauraan)</h1>
      <p>Solution kholte hi us sawaal ka jawab pakka hota hai, paper ki ghadi rukti hai, har sawaal ke liye {Math.round(d.rules.per_question_seconds / 60)} minute,
        aur kul samay = {d.rules.total_hours} ghante − paper ka samay. AITS, Live exam aur competition papers mein yeh button kabhi nahi aata.</p></header>
    <div className="sol-admin-counts"><span data-testid="solution-opens-today"><b>{d.opens_today}</b> aaj</span><span data-testid="solution-opens-total"><b>{d.opens_total}</b> kul</span></div>
    <section className="card">{d.kinds.map((k) => <KindRow key={k.key} k={k} value={pick[k.key]} onPick={(s) => setPick({ ...pick, [k.key]: s })} />)}</section>
    <Button className="btn btn-primary" data-testid="solution-switches-save" disabled={busy || !Object.keys(changed).length} onClick={save}>
      {busy ? <Loader2 className="spin" size={16} /> : <Save size={16} />} Save ({Object.keys(changed).length} badlav)
    </Button>
    <section className="card"><h2>Sabse zyada khule solution</h2><Top top={d.top} /></section>
    <OneSolution />
  </div>;
}
