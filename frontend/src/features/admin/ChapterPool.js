// Content check › Chapter pool (Phase 102 I): ready Student Choice questions per subject and chapter vs the limits in use.
import React, { useEffect, useState } from 'react';
import { api } from '../../lib/api';

export function ChapterPool() {
  const [d, setD] = useState(null), [error, setError] = useState('');
  useEffect(() => { api('/admin/content-check/chapters').then(setD).catch((e) => setError(e.message)); }, []);
  if (error) return <p className="admin-note" data-testid="chapter-pool-error">{error}</p>;
  if (!d) return null;
  return <section className="admin-panel" data-testid="chapter-pool">
    <h2>Chapter pool (Student Choice)</h2>
    <p className="admin-note">{d.rule}</p>
    {d.subjects.map((s) => <details key={s.subject} className="cc-pool" data-testid={'chapter-pool-' + s.subject.toLowerCase()}>
      <summary className={s.short ? 'is-bad' : 'is-ok'}><b>{s.subject}</b> · {s.ready} taiyaar / {s.need} chahiye{s.short_chapters ? ` · ${s.short_chapters} chapter mein kam` : ''}</summary>
      <ul>{s.chapters.map((c) => <li key={c.name} className={c.short ? 'is-bad' : 'is-ok'}>{c.name}: {c.ready} / {c.min}{c.outside_syllabus ? ' (syllabus ke bahar)' : ''}</li>)}</ul>
    </details>)}
  </section>;
}
