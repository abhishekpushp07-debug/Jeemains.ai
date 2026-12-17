import React, { useEffect, useState } from 'react';
import { Search, Trophy, CalendarDays, Users } from 'lucide-react';
import { api } from '../../lib/api';
import { mmss, pc } from '../analysis/parts';
import { FriendCompare } from './FriendCompare';
import { DisplayName } from '../DisplayName';
import { RankShare } from './SeriesShare';
import {SERIES_PATH} from '../../lib/exams';

// The whole All India series: total marks of the days whose result is out, one row a student. Names and totals only.
function useSeriesBoard(term, tick) {
  const [d, setD] = useState(null);
  useEffect(() => {
    let live = true;
    const t = setTimeout(() => api(SERIES_PATH + '/leaderboard' + (term ? '?q=' + encodeURIComponent(term) : ''))
      .then(x => live && setD(x)).catch(e => live && setD({ state: 'error', message: e.message, rows: [], around: [], found: [] })), term ? 350 : 0);
    return () => { live = false; clearTimeout(t); };
  }, [term, tick]);
  return d;
}

const Row = ({ r, testId, onCompare }) => (
  <tr className={r.is_you ? 'you' : ''} data-testid={testId + '-' + r.handle}>
    <td><b>#{r.rank}</b></td><td>{r.is_you ? <b>Aap{r.named ? ' · ' + r.name : ''}</b> : r.name}</td><td><b>{r.score}</b></td><td>{r.days}</td><td>{pc(r.accuracy)}</td><td>{mmss(r.time)}</td>
    <td>{!r.is_you && <button type="button" className="fc-open" onClick={() => onCompare(r.handle)} data-testid={testId + '-compare-' + r.handle}><Users size={13} aria-hidden="true" />Compare</button>}</td>
  </tr>
);

const Table = ({ rows, testId, onCompare }) => (
  <div className="a2-scroll" tabIndex={0}><table className="a2-table" data-testid={testId}>
    <thead><tr><th>Rank</th><th>Student</th><th>Kul marks</th><th>Din</th><th>Accuracy</th><th>Time</th><th>Dost se</th></tr></thead>
    <tbody>{rows.map(r => <Row key={r.handle} r={r} testId={testId + '-row'} onCompare={onCompare} />)}</tbody>
  </table></div>
);
const Hint = () => <p className="sb-scroll-hint" data-testid="series-board-scroll-hint">Accuracy aur Time ke liye table ko side mein khiskaayein →</p>;

export function SeriesBoard() {
  const [q, setQ] = useState(''), term = q.trim(), [friend, setFriend] = useState(''), [tick, setTick] = useState(0);
  const d = useSeriesBoard(term, tick);
  if (!d) return <p className="sh-dates" data-testid="series-board-loading">Poori series ka leaderboard khul raha hai…</p>;
  if (d.state === 'error') return <p className="sh-dates" data-testid="series-board-error">{d.message || 'Leaderboard abhi nahi khula. Thodi der baad dobara dekho.'}</p>;
  if (d.state !== 'ready') return <div className="sh-card sh-empty" data-testid="series-board-none"><span><CalendarDays size={26} /></span><h3>Abhi kisi din ka result nahi khula.</h3><p>Pehle din ka result khulte hi poori series ka leaderboard yahan banega.</p></div>;
  const rows = term ? d.found : d.rows;
  return (
    <section className="sh-board" data-testid="series-board">
      <div className="sh-card sh-board-head" data-testid="series-board-head">
        <div><small>DIN GINE GAYE</small><strong data-testid="series-board-days">{d.days_counted}</strong></div>
        <div><small>ZYADA SE ZYADA MARKS</small><strong data-testid="series-board-maximum">{d.maximum}</strong></div>
        <div><small>STUDENTS</small><strong data-testid="series-board-n">{d.n}</strong></div>
      </div>
      {d.you && <div className="sh-card sh-board-you" data-testid="series-board-you"><Trophy size={18} aria-hidden="true" /><span>Aapka rank <b data-testid="series-board-you-rank">#{d.you.rank}</b> / {d.n}</span><span><b>{d.you.score}</b> marks · {d.you.days} din</span><RankShare d={d} /></div>}
      {d.you && <div className="a2-name-ask" data-testid="series-board-name-ask"><p>{d.you.named ? <>Leaderboard par aapka naam <b>{d.you.name}</b> hai.</> : <>Leaderboard par aap abhi <b>{d.you.name}</b> dikh rahe ho. Apna naam likh do, dost aapko dhoondh payenge.</>}</p><DisplayName onSaved={() => setTick(v => v + 1)} /></div>}
      <div className="sh-board-tools">
        <p>Sirf live attempt, sirf un dinon ke jinka result khul chuka hai, har din ka pehla attempt. Kisi ka phone number kabhi nahi dikhta. Dost ka naam dhoondo aur Compare dabao: din-ba-din dono ke marks.</p>
        <label className="a2-search"><Search size={14} aria-hidden="true" /><input value={q} onChange={e => setQ(e.target.value.slice(0, 20))} placeholder="Naam ya Rank" aria-label="Poori series mein dhoondo" data-testid="series-board-search" /></label>
      </div>
      {friend && <FriendCompare key={friend} handle={friend} onClose={() => setFriend('')} />}
      {rows.length ? <><Table rows={rows} testId="series-board-top" onCompare={setFriend} /><Hint /></> : <p className="a2-empty" data-testid="series-board-not-found">Is naam ya Rank ka koi student nahi mila.</p>}
      {!term && d.around.length > 0 && !d.rows.some(r => r.is_you) && <><h4 className="a2-subhead">Aapke aas-paas</h4><Table rows={d.around} testId="series-board-around" onCompare={setFriend} /></>}
    </section>
  );
}
