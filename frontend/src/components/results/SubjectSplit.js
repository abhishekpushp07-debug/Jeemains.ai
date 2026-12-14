import { subjectSlug as slug } from '../../lib/examProfile';
import React from 'react';


// Per-subject score in paper order; on NEET a Biology total (Botany + Zoology) is shown beside them, never instead of them.
export const SubjectSplit = ({ subjects, order, counts, correct }) => {
  const rows = (order || Object.keys(subjects || {})).filter(n => subjects?.[n])
    .map(n => ({ name: n, ...subjects[n], maximum: subjects[n].maximum ?? (counts?.[n] && correct ? counts[n] * correct : null) }));   // maximum = questions × marks when the summary has none
  if (rows.length < 2) return null;
  const bot = rows.find(x => x.name === 'Botany'), zoo = rows.find(x => x.name === 'Zoology');
  const bio = bot && zoo ? { score: bot.score + zoo.score, maximum: bot.maximum != null && zoo.maximum != null ? bot.maximum + zoo.maximum : null } : null;
  return <section className="subject-split" aria-label="Subject scores" data-testid="results-subject-split">
    {rows.map(x => <div key={x.name} className={'subject-split-row subject-tone-' + slug(x.name)} data-testid={'results-subject-' + slug(x.name)}>
      <span>{x.name}</span><strong>{x.score}{x.maximum != null && <small> / {x.maximum}</small>}</strong></div>)}
    {bio && <div className="subject-split-row subject-split-total subject-tone-botany" data-testid="results-subject-biology-total">
      <span>Biology total <small>(Botany + Zoology)</small></span><strong>{bio.score}{bio.maximum != null && <small> / {bio.maximum}</small>}</strong></div>}
  </section>;
};
