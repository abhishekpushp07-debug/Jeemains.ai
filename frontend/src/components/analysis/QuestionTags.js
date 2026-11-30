// A question's tags from its card (topic, sub-topic, concept, type, skill, source), its notes, and the "Topic-wise" table.
import React from 'react';
import { Block, pc } from './parts';
import { chipsOf } from '../../lib/questionTags';
import { MathText } from '../QuestionContent';
import './questionTags.css';

export const QuestionChips = ({ t, max, testId }) => {
  const chips = chipsOf(t, max);
  if (!chips.length) return null;
  return <span className="qt-chips" data-testid={testId}>{chips.map(([k, v], i) => <span key={k + i} className={'qt-chip qt-' + k}>{v}</span>)}</span>;
};

export const QuestionNotes = ({ t }) => (t?.notes?.length
  ? <div className="qt-notes" data-testid="question-tag-notes">{t.notes.map((n, i) => <p key={i}><b>{n.title}</b><MathText text={n.text} /></p>)}</div>
  : null);

const OUT = { correct: 'correct', incorrect: 'incorrect' };

export function TopicTable({ an, tags, onDrill }) {
  if (!tags) return null;
  const rows = {};
  for (const q of an.questions) {
    for (const name of [].concat(tags[q.id]?.tags?.topic || [])) {
      const r = rows[name] || (rows[name] = { name, count: 0, correct: 0, incorrect: 0, skipped: 0, ids: [] });
      r.count += 1; r.ids.push(q.id); r[OUT[q.outcome] || 'skipped'] += 1;
    }
  }
  const list = Object.values(rows).sort((a, b) => b.count - a.count);
  if (list.length < 2 || list.length > 40 || !list.some(r => r.count >= 2)) return null;
  return <Block id="topics" kicker="TOPIC-WISE" title="Topic ke hisaab se" note="Topic sawaal ke card se aata hai. Row par tap karo, us topic ke sawaal khulenge.">
    <div className="a2-scroll"><table className="a2-table" data-testid="a2-topic-table">
      <thead><tr><th>Topic</th><th>Sawaal</th><th>Sahi</th><th>Galat</th><th>Chhode</th><th>Accuracy</th></tr></thead>
      <tbody>{list.map(r => <tr key={r.name} className="tap" onClick={() => onDrill(r.name, r.ids)} data-testid={'a2-topic-row-' + r.name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}>
        <td><b>{r.name}</b></td><td>{r.count}</td><td>{r.correct}</td><td>{r.incorrect}</td><td>{r.skipped}</td><td>{pc(r.correct + r.incorrect ? Math.round(100 * r.correct / (r.correct + r.incorrect)) : null)}</td></tr>)}</tbody>
    </table></div>
  </Block>;
}
