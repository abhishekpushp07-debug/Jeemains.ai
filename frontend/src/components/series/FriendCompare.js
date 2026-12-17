import React, { useEffect, useRef, useState } from 'react';
import { Users, X } from 'lucide-react';
import { api } from '../../lib/api';
import {SERIES_PATH} from '../../lib/exams';

// AITS: you and one friend from the whole-series leaderboard, day by day (each released live day's marks and Rank). Names and numbers only.
function useCompare(handle) {
  const [d, setD] = useState(null);
  useEffect(() => {
    let live = true;
    setD(null);
    api(SERIES_PATH + '/compare?with=' + encodeURIComponent(handle)).then(x => live && setD(x)).catch(e => live && setD({ error: e.message }));
    return () => { live = false; };
  }, [handle]);
  return d;
}

const cell = x => (x ? <><b>{x.score}</b><small> / {x.maximum ?? '—'} · #{x.rank}</small></> : <small>—</small>);

function Tally({ rows, them }) {
  const both = rows.filter(r => r.you && r.them);
  const ahead = both.filter(r => r.you.score > r.them.score).length, behind = both.filter(r => r.them.score > r.you.score).length;
  const sum = k => both.reduce((n, r) => n + r[k].score, 0);
  if (!both.length) return <p className="sh-dates" data-testid="friend-compare-none-both">Abhi aisa koi din nahi jo dono ne live diya ho aur jiska result khul chuka ho.</p>;
  return <div className="sh-card sh-board-head fc-tally" data-testid="friend-compare-tally">
    <div><small>DONO NE DIYE</small><strong data-testid="friend-compare-both">{both.length} din</strong></div>
    <div><small>AAP AAGE</small><strong data-testid="friend-compare-ahead">{ahead} din</strong></div>
    <div><small>{them.toUpperCase()} AAGE</small><strong data-testid="friend-compare-behind">{behind} din</strong></div>
    <div><small>IN DINON KE MARKS</small><strong data-testid="friend-compare-totals">{sum('you')} · {sum('them')}</strong></div>
  </div>;
}

export function FriendCompare({ handle, onClose }) {
  const d = useCompare(handle), box = useRef(null);
  useEffect(() => { box.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, [handle]);
  const head = <div className="fc-head"><h3><Users size={18} aria-hidden="true" />{d?.them ? `Aap vs ${d.them.name}` : 'Dost se compare'}</h3>
    <button type="button" className="fc-close" onClick={onClose} aria-label="Compare band karo" data-testid="friend-compare-close"><X size={16} /></button></div>;
  if (!d) return <section ref={box} className="sh-card fc" data-testid="friend-compare">{head}<p className="sh-dates" data-testid="friend-compare-loading">Dono ke din khul rahe hain…</p></section>;
  if (d.error) return <section ref={box} className="sh-card fc" data-testid="friend-compare">{head}<p className="sh-dates" data-testid="friend-compare-error">{d.error}</p></section>;
  const days = {};
  d.you.days.forEach(x => { days[x.day] = { ...(days[x.day] || {}), day: x.day, date: x.date, you: x }; });
  d.them.days.forEach(x => { days[x.day] = { ...(days[x.day] || {}), day: x.day, date: x.date, them: x }; });
  const rows = Object.values(days).sort((a, b) => b.day - a.day);
  return <section ref={box} className="sh-card fc" data-testid="friend-compare">{head}
    <p className="sh-dates">Sirf live attempt, sirf un dinon ke jinka result khul chuka hai. Har din ke marks aur us din ka Rank. Phone number kabhi nahi dikhta.</p>
    <Tally rows={rows} them={d.them.name} />
    {rows.length ? <div className="a2-scroll" tabIndex={0}><table className="a2-table" data-testid="friend-compare-table">
      <thead><tr><th>Din</th><th>Aap</th><th>{d.them.name}</th></tr></thead>
      <tbody>{rows.map(r => {
        const win = r.you && r.them ? (r.you.score > r.them.score ? 'you' : r.them.score > r.you.score ? 'them' : '') : '';
        return <tr key={r.day} data-testid={'friend-compare-day-' + r.day}><td><b>Day {r.day}</b><small> · {r.date}</small></td>
          <td className={win === 'you' ? 'fc-win' : ''} data-testid={'friend-compare-you-' + r.day}>{cell(r.you)}</td>
          <td className={win === 'them' ? 'fc-win' : ''} data-testid={'friend-compare-them-' + r.day}>{cell(r.them)}</td></tr>;
      })}</tbody>
    </table></div> : <p className="sh-dates" data-testid="friend-compare-empty">Abhi kisi din ka result nahi khula.</p>}
  </section>;
}
