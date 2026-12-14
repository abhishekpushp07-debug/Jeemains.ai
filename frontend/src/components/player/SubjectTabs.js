import { subjectSlug as slug } from '../../lib/examProfile';
import React from 'react';


// The paper's subject parts in paper order (Physics → Chemistry → Botany → Zoology on NEET), each with its first index.
export const subjectParts = qs => {
  const parts = [];
  qs.forEach((x, i) => { const p = parts[parts.length - 1]; if (p && p.subject === x.subject) p.count += 1; else parts.push({ subject: x.subject, first: i, count: 1 }); });
  return parts;
};

export const SubjectTabs = ({ parts, current, answered, onPick }) => parts.length < 2 ? null :
  <div className="player-subject-tabs" role="group" aria-label="Subjects" data-testid="player-subject-tabs">
    {parts.map(p => <button type="button" key={p.subject + p.first} aria-pressed={current === p.subject}
      className={'player-subject-tab subject-tone-' + slug(p.subject) + (current === p.subject ? ' current' : '')} data-testid={'player-subject-tab-' + slug(p.subject)}
      onClick={e => { onPick(p.first); e.currentTarget.blur(); }}>
      <span>{p.subject}</span><small>{answered(p)} / {p.count}</small></button>)}
  </div>;
