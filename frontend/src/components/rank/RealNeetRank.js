// Phase 108 F (NeetLive): the real Witcircle Rank API. Shows nothing until the app server answers, so the page stays as before while unset.
// AIR, state and UT ranks are shown exactly as the app server typed them, with its source credits. A failure never signs the student out.
import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, Medal } from 'lucide-react';
import { api } from '../../lib/api';
import { useWitcircle } from '../../lib/witcircle';
import { Calm } from '../../features/NeetRank';

const TOOLS = [['estimate', 'Rank'], ['college', 'College'], ['branch', 'Branch'], ['compare', 'Compare']];
const typed = (v) => v == null ? null : typeof v === 'object' && !Array.isArray(v)
  ? ('low' in v || 'high' in v ? [v.low, v.high].filter((x) => x != null).map((x) => typeof x === 'number' ? x.toLocaleString('en-IN') : x).join('–') : JSON.stringify(v))
  : Array.isArray(v) ? v.join(', ') : String(v);

async function call(path, body) {
  try {
    return { state: 'ok', data: await api('/rank/' + path, body ? { method: 'POST', body: JSON.stringify(body) } : undefined) };
  } catch (e) {
    return { state: e?.status === 423 ? 'soon' : 'retry', words: e?.status === 423 ? e.message : '' };
  }
}

function Answer({ r }) {
  const d = r.data || {}, list = d.colleges || d.branches || d.items || (Array.isArray(d) ? d : null);
  const rows = [['AIR', d.air], ['State rank', d.state_rank], ['UT rank', d.ut_rank]].filter(([, v]) => v != null);
  return <div data-testid="nr-result">
    {rows.length > 0 && <dl className="nr-ranks">{rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd data-testid={'nr-' + k.toLowerCase().replace(' ', '-')}>{typed(v)}</dd></div>)}</dl>}
    {list && <ol className="wc-colleges">{list.map((c, i) => <li key={i} data-testid={'nr-item-' + i}><b>{typeof c === 'object' ? c.name || c.college || c.branch : c}</b>
      {typeof c === 'object' && <span>{[c.state, c.quota, c.course, c.closing_rank != null && `closing rank ${typed(c.closing_rank)}`].filter(Boolean).join(' · ')}</span>}</li>)}</ol>}
    {(d.credits || d.source) && <small className="nr-credits" data-testid="nr-credits">Source: {typed(d.credits || d.source)}</small>}
  </div>;
}

export function RealNeetRank() {
  const [meta, setMeta] = useState(null), [marks, setMarks] = useState(''), [tool, setTool] = useState('estimate');
  const [state, setState] = useState(''), [r, setR] = useState(null), [busy, setBusy] = useState(false);
  const on = useWitcircle()?.rank;   // the owner's Rank switch: Off = no request at all
  useEffect(() => { if (on) call('x/neet/meta').then(setMeta); }, [on]);
  const go = useCallback(async (e) => {
    e?.preventDefault();
    const n = Number(marks);
    if (marks === '' || !Number.isInteger(n) || n < -180 || n > 720) { setR({ state: 'bad' }); return; }
    setBusy(true); setR(await call('x/neet/' + tool, { marks: n, ...(state && { state }) })); setBusy(false);
  }, [marks, tool, state]);
  if (!on || !meta || meta.state === 'retry') return null;   // unset, switched off or not answering: the page is exactly as before (no request either)
  if (meta.state === 'soon') return <div className="wc-card wc-wide" role="status" data-testid="nr-soon"><p>{meta.words || 'Jaldi aa raha hai.'}</p></div>;
  const states = meta.data?.states || [];
  return <div className="wc-card wc-wide" data-testid="nr-card">
    <h2><Medal size={18} aria-hidden="true" /> Witcircle rank</h2>
    <div className="nr-tools" role="group" aria-label="Rank tools">{TOOLS.map(([k, l]) =>
      <button key={k} type="button" className={'wc-chip' + (tool === k ? ' on' : '')} aria-pressed={tool === k} onClick={() => { setTool(k); setR(null); }} data-testid={'nr-tool-' + k}>{l}</button>)}</div>
    <form onSubmit={go} className="wc-form">
      <label>NEET marks (−180 to 720)<input inputMode="numeric" value={marks} onChange={(e) => setMarks(e.target.value.replace(/[^\d-]/g, '').slice(0, 4))} data-testid="nr-marks" /></label>
      {states.length > 0 && <label>State<select value={state} onChange={(e) => setState(e.target.value)} data-testid="nr-state"><option value="">All India</option>{states.map((s) => <option key={String(s)} value={String(s)}>{String(s)}</option>)}</select></label>}
      <button type="submit" className="wc-btn" disabled={busy} data-testid="nr-go">{busy ? <Loader2 className="spin" size={16} aria-label="Loading" /> : 'Dekho'}</button>
    </form>
    {r?.state === 'bad' && <p className="wc-note" data-testid="nr-bad">Marks −180 se 720 ke beech likhiye.</p>}
    {r?.state === 'soon' && <p role="status" data-testid="nr-tool-soon">{r.words || 'Jaldi aa raha hai.'}</p>}
    {r?.state === 'retry' && <Calm onRetry={go} testId="nr-calm" />}
    {r?.state === 'ok' && <Answer r={r} />}
  </div>;
}
