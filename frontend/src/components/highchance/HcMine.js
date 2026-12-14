// "Mere High Chance mocks": the student's own High Chance mocks, newest first, with Start / Resume / Result and made / taken / best.
import React, { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, History, Loader2, Play, Trophy } from 'lucide-react';
import { api } from '../../lib/api';
import {HOME_EXAM} from '../../lib/exams';

const ACT = { start: ['Start', Play], resume: ['Resume', ArrowRight], result: ['Result', Trophy] };

function Row({ m, onGo }) {
  const [label, Icon] = ACT[m.state] || ACT.start;
  const subjects = Object.entries(m.subjects || {}).map(([s, n]) => `${s.slice(0, 4)} ${n}`).join(' · ');
  return <li className="hc-mine-row" data-testid={'hc-mine-row-' + m.number}>
    <span className="hc-mine-no">#{m.number}</span>
    <div className="hc-mine-main"><strong>{m.kind} · {m.questions} sawaal{m.minutes ? ` · ${m.minutes} min` : ''}</strong>
      <small>{subjects}{m.tries ? ` · ${m.tries} baar diya` : ''}{m.score != null ? ` · last ${m.score}/${m.maximum}` : ''}{m.best != null && m.tries > 1 ? ` · best ${m.best}` : ''}</small></div>
    <button type="button" className={'hc-mine-go is-' + m.state} data-testid={'hc-mine-go-' + m.number} onClick={() => onGo(m)}><Icon size={15} />{label}</button>
  </li>;
}

export function HcMine() {
  const nav = useNavigate();
  const [d, setD] = useState(null), [items, setItems] = useState([]), [busy, setBusy] = useState(false), [hidden, setHidden] = useState(false);
  const page = useCallback(async (n) => {
    setBusy(true);
    try { const r = await api('/high-chance/my-mocks?exam='+HOME_EXAM+'&page=' + n); setD(r); setItems((old) => (n === 1 ? r.items : [...old, ...r.items])); }
    catch { setHidden(true); } finally { setBusy(false); }
  }, []);
  useEffect(() => { page(1); }, [page]);
  if (hidden || (d && !d.total)) return null;
  const go = (m) => nav(m.state === 'start' ? '/sets/' + m.paper_id : m.state === 'resume' ? '/attempts/' + m.attempt.id : '/results/' + m.attempt.id,
    { state: { returnTo: '/high-chance' } });
  const c = d?.counts;
  return <section className="ch-card hc-mine" data-testid="hc-mine">
    <h2 className="ch-h2"><History size={16} />Mere High Chance mocks</h2>
    {c && <div className="hc-mine-counts" data-testid="hc-mine-counts"><span><b>{c.made}</b> banaye</span><span><b>{c.taken}</b> diye</span>
      {c.best && <span data-testid="hc-mine-best"><b>{c.best.percent}%</b> best (#{c.best.number})</span>}</div>}
    {!d ? <p className="ch-muted"><Loader2 size={15} className="spin" />Load ho raha hai…</p> : <ol className="hc-mine-list">{items.map((m) => <Row key={m.paper_id} m={m} onGo={go} />)}</ol>}
    {d && d.page < d.pages && <button type="button" className="hc-mine-more" data-testid="hc-mine-more" disabled={busy} onClick={() => page(d.page + 1)}>
      {busy ? <Loader2 size={14} className="spin" /> : null}Aur dikhao</button>}
  </section>;
}
