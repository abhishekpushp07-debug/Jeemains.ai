// Phase 108 F + 109 (NeetLive): the real Witcircle Rank API. Asks only while the owner's Rank switch is On, shows only when the app server answers.
// NTA tables and marks→AIR come from /api/rank/neet(/estimate); the college tools reuse the JEE X tools for exam "neet" and show
// "Jaldi aa raha hai" while the app server has not published them (our relay turns its 4xx into 423). Never signs anyone out.
import React, { useEffect, useState } from 'react';
import { Loader2, Medal } from 'lucide-react';
import { api } from '../../lib/api';
import { useWitcircle } from '../../lib/witcircle';
import { Calm } from '../../features/NeetRank';
import { XPanel } from './XTools';
import { xMeta } from './xApi';
import '../../rank.css';

const NEET = [{ key: 'neet', label: 'NEET' }];
const num = (x) => (typeof x === 'number' ? x.toLocaleString('en-IN') : x);
const range = (r) => (r ? (r.low != null && r.high != null ? `${num(r.low)}–${num(r.high)}` : num(r.mid)) : '—');

function Tables({ tables }) {
  return <div className="nr-tables" data-testid="nr-tables">{tables.map((t, i) => <details key={t.id || i} data-testid={`nr-table-${i}`}>
    <summary>{t.title}</summary>
    <table className="nr-table"><tbody>{(t.rows || []).map((r, j) => <tr key={j}>{(Array.isArray(r) ? r : Object.values(r)).map((c, k) => k ? <td key={k}>{String(c)}</td> : <th key={k} scope="row">{String(c)}</th>)}</tr>)}</tbody></table>
    {t.source && <small className="nr-credits">Source: {t.source.url ? <a href={t.source.url} target="_blank" rel="noreferrer noopener">{t.source.name}</a> : t.source.name}{t.source.pages ? `, p. ${t.source.pages}` : ''}</small>}
  </details>)}</div>;
}

function Estimate() {
  const [marks, setMarks] = useState(''), [r, setR] = useState(null), [busy, setBusy] = useState(false);
  const go = async (e) => {
    e?.preventDefault();
    const n = Number(marks);
    if (marks === '' || !Number.isInteger(n) || n < -180 || n > 720) { setR({ state: 'bad' }); return; }
    setBusy(true);
    try { setR({ state: 'ok', d: await api('/rank/neet/estimate', { method: 'POST', body: JSON.stringify({ mode: 'marks', value: n }) }) }); }
    catch (err) { setR({ state: err?.status === 423 ? 'soon' : 'retry' }); }
    setBusy(false);
  };
  const d = r?.d;
  return <div data-testid="nr-estimate">
    <form onSubmit={go} className="wc-form">
      <label>NEET marks (−180 to 720)<input inputMode="numeric" value={marks} onChange={(e) => setMarks(e.target.value.replace(/[^\d-]/g, '').slice(0, 4))} data-testid="nr-marks" /></label>
      <button type="submit" className="wc-btn" disabled={busy} data-testid="nr-go">{busy ? <Loader2 className="spin" size={16} aria-label="Loading" /> : 'AIR dekho'}</button>
    </form>
    {r?.state === 'bad' && <p className="wc-note" data-testid="nr-bad">Marks −180 se 720 ke beech likhiye.</p>}
    {r?.state === 'soon' && <p className="nr-soon" role="status" data-testid="nr-est-soon">Jaldi aa raha hai.</p>}
    {r?.state === 'retry' && <Calm onRetry={go} testId="nr-calm" />}
    {d && <div data-testid="nr-result"><dl className="nr-ranks">{(d.years || []).map((y) => <div key={y.year} data-testid={`nr-year-${y.year}`}>
      <dt>AIR {y.year}</dt><dd data-testid={`nr-air-${y.year}`}>{y.ok ? range(y.rank) : '—'}</dd>
      {y.ok && y.percentile != null && <small>{y.percentile} percentile</small>}
      {!y.ok && y.why && <small>{y.why}</small>}
      {y.qualifies && <small>{y.qualifies.ok ? 'Qualify' : 'Qualify nahi'} (cut off {y.qualifies.cutoff})</small>}</div>)}</dl>
      {(d.sources || []).length > 0 && <small className="nr-credits" data-testid="nr-credits">Source: {d.sources.map((s, i) => <span key={i}>{i ? ' · ' : ''}{s.url ? <a href={s.url} target="_blank" rel="noreferrer noopener">{s.name}</a> : s.name}</span>)}</small>}
    </div>}
  </div>;
}

function Colleges() {
  const [st, setSt] = useState(null), [tries, setTries] = useState(0);
  useEffect(() => { xMeta('neet').then(() => setSt('ok')).catch((e) => setSt(e?.status === 423 ? 'soon' : 'retry')); }, [tries]);
  if (!st) return <div className="rk-loading" data-testid="nr-colleges-loading" />;
  if (st === 'soon') return <p className="nr-soon" role="status" data-testid="nr-colleges-soon">College predictor, cut off aur compare: jaldi aa raha hai.</p>;
  if (st === 'retry') return <Calm onRetry={() => setTries((n) => n + 1)} testId="nr-colleges-calm" />;
  return <XPanel exams={['neet']} items={NEET} />;
}

export function RealNeetRank({ onServing }) {   // onServing(true | false): the page skips the Phase 84 relay while this one serves
  const wc = useWitcircle(), on = wc?.rank;   // the owner's Rank switch: Off = no request at all
  const [tables, setTables] = useState(null);
  useEffect(() => {
    if (wc && !on) { onServing?.(false); return; }
    if (on) api('/rank/neet').then((d) => { setTables(d?.tables || []); onServing?.(true); }).catch(() => { setTables(false); onServing?.(false); });
  }, [wc, on, onServing]);
  if (!on || !tables) return null;   // unset, switched off or not answering: the page is exactly as before
  return <div className="wc-card wc-wide" data-testid="nr-card">
    <h2><Medal size={18} aria-hidden="true" /> Witcircle rank</h2>
    <Estimate />
    <h3 className="nr-h3">NTA tables</h3><Tables tables={tables} />
    <h3 className="nr-h3">Colleges</h3><Colleges />
  </div>;
}
