// Shared pieces of the JEE Advanced / WBJEE tools: the details form, round-by-round cells, one college-branch row, the college picker.
import React, { useEffect, useMemo, useState } from 'react';
import { Search, X } from 'lucide-react';
import { Chip, Err, Field, RankSheet, Tag } from './RankUi';
import { fmt, fmtRange } from './rankApi';
import { xMeta } from './xApi';

export function useXMeta(e) {
  const [meta, setMeta] = useState(null), [error, setError] = useState(''), [tries, setTries] = useState(0);
  useEffect(() => {
    let live = true;
    setMeta(null); setError('');
    xMeta(e).then(m => { if (live) setMeta(m); }).catch(err => { if (live) setError(err.message); });
    return () => { live = false; };
  }, [e, tries]);
  return { meta, error, retry: () => setTries(t => t + 1) };
}

export function XGate({ exam, prefix, children }) {
  const { meta, error, retry } = useXMeta(exam);
  if (meta) return children(meta);
  return error ? <Err error={error} retry={retry} testId={`${prefix}-meta-error`} /> : <div className="rk-loading" data-testid={`${prefix}-loading`} />;
}

export function ProfileFields({ m, p, set, prefix }) {
  const f = m.fields || {};
  return <>
    <div className="rk-chips">{(m.categories || []).map(c => <Chip key={c.key} on={p.category === c.key} onClick={() => set({ category: c.key })} testId={`${prefix}-cat-${c.key}`}>{c.label}</Chip>)}</div>
    <div className="rk-chips">
      <Chip on={p.pwd} onClick={() => set({ pwd: !p.pwd })} testId={`${prefix}-pwd`}>PwD</Chip>
      {f.female ? <Chip on={p.female} onClick={() => set({ female: !p.female })} testId={`${prefix}-female`}>Female</Chip> : null}
      {f.home ? <Chip on={p.home} onClick={() => set({ home: !p.home })} testId={`${prefix}-home`}>West Bengal domicile</Chip> : null}
      {f.tfw && p.home ? <Chip on={p.tfw} onClick={() => set({ tfw: !p.tfw })} testId={`${prefix}-tfw`}>TFW eligible</Chip> : null}
    </div>
  </>;
}

export function ScoreFields({ m, p, set, prefix, marksOnly }) {
  const f = m.fields || {}, cat = (m.categories || []).find(c => c.key === p.category)?.label || p.category;
  const num = (k, label, ph, testId) => <Field label={label} value={p[k]} inputMode="numeric" placeholder={ph} onChange={e => set({ [k]: e.target.value.replace(/[^0-9-]/g, '').slice(0, 7) })} testId={testId} />;
  return <>
    <div className="rk-two">{num('marks', m.score?.marks || 'Marks', m.exam === 'adv' ? 'e.g. 180' : 'e.g. 120', `${prefix}-marks`)}
      {marksOnly ? null : num('rank', m.score?.rank || 'Rank', 'e.g. 4500', `${prefix}-rank`)}</div>
    {marksOnly ? null : <div className="rk-two">
      {f.cat_rank && p.category !== 'GEN' ? num('catRank', `${cat} rank (optional)`, 'rank card se', `${prefix}-cat-rank`) : null}
      {f.pwd_rank && p.pwd ? num('pwdRank', `${p.category === 'GEN' ? 'CRL-PwD' : `${cat}-PwD`} rank (optional)`, 'rank card se', `${prefix}-pwd-rank`) : null}
      {f.jee_rank ? num('jeeRank', 'JEE Main CRL (optional)', 'JEE Main seats ke liye', `${prefix}-jee-rank`) : null}
    </div>}
    {!marksOnly && String(p.marks).trim() && String(p.rank).trim() ? <small className="rk-dim">Dono bhare hain, to rank se dikhayenge.</small> : null}
  </>;
}

/** Every round's closing rank; with a score the rounds the student is inside light up; `need` adds the marks for each. */
export function Cells({ rounds, cells, need, testId }) {
  return <div className="rk-x-cells" data-testid={testId}>{(cells || []).map((c, i) => {
    const sure = c.in && c.hi != null && c.close != null && c.close >= c.hi;
    return <span key={rounds[i] || i} className={'rk-x-cell' + (c.in ? (sure ? ' is-in' : ' is-edge') : '')}>
      <small>{rounds[i]}</small><b>{c.close ? fmt(c.close) : '—'}</b>{need && c.need != null && c.close ? <small>{c.need}+ marks</small> : null}</span>;
  })}</div>;
}

export function RowCard({ row, rounds, title, sub, trend, testId, big, children }) {
  return <article className={'rk-x-row' + (row.tag ? ' tag-' + row.tag : '')} data-testid={testId}>
    <div className="rk-x-head"><div><b>{title}</b><small>{sub}</small><small className="rk-dim">{row.path} · {row.rank_type}</small></div>{big || null}</div>
    <div className="rk-chips"><Tag tag={row.tag} />{row.final ? <small className="rk-dim">Final {fmt(row.final.close)} ({row.final.label}){row.y25 ? ` · ${trend}: ${fmt(row.y25)}` : ''}</small> : null}</div>
    {children}
  </article>;
}

export function YouLine({ r, testId }) {
  return <div className="rk-x-you" data-testid={testId}><b>{r.summary}</b>
    {(r.lines || []).map(l => <small key={l.label}>{l.label}: {fmtRange(l.range)}</small>)}
    {!(r.lines || []).length ? <small className="rk-problem">Is score se koi rank list nahi bani.</small> : null}
    {[r.spread, r.check].filter(Boolean).map(n => <small key={n} className="rk-dim">{n}</small>)}
  </div>;
}

export const collegeOptions = m => (m.colleges || []).map(c => ({ key: String(c.id), title: c.short, sub: `${c.kind} · ${c.city}${c.programs ? ` · ${c.programs} branches` : ''}`, find: c.name }));

const squash = t => String(t || '').toLowerCase().replace(/[.\-,()&/]/g, ' ').replace(/\s+/g, ' ');
export function XPicker({ open, title, options, hint, picked, onPick, onClose, testId }) {
  const [text, setText] = useState('');
  const index = useMemo(() => options.map(o => [o, squash(`${o.title} ${o.sub} ${o.find || ''}`)]), [options]);
  const words = squash(text).trim().split(' ').filter(Boolean);
  const hits = index.filter(([, h]) => words.every(w => h.includes(w))).slice(0, 60).map(([o]) => o);
  return <RankSheet open={open} onClose={onClose} title={title} sub={`${options.length} mein se chuno`} testId={testId}>
    <label className="rk-search-box"><Search size={18} /><input value={text} onChange={e => setText(e.target.value)} placeholder={hint} aria-label={title} data-testid={testId + '-input'} />
      {text ? <button type="button" onClick={() => setText('')} aria-label="Clear" data-testid={testId + '-clear'}><X size={16} /></button> : null}</label>
    {hits.length ? <ul className="rk-search-list" role="listbox">{hits.map((o, i) => <li key={o.key}><button type="button" aria-pressed={picked?.has(o.key)} onClick={() => onPick(o.key)} data-testid={`${testId}-hit-${i}`}>
      <b>{o.title}</b><small>{o.sub}</small></button></li>)}</ul> : <p className="rk-dim" data-testid={testId + '-empty'}>Kuch nahi mila. Naam thoda chhota likh kar dekho.</p>}
  </RankSheet>;
}
