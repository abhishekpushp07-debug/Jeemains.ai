// Super Admin home (Phase 102 N / O): "Ab kya karna hai" from real state, and a fast owner search (masked phones only). NeetLive only.
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CheckCircle2, Circle, Search } from 'lucide-react';
import { api } from '../../lib/api';
import { Input } from '../ui/input';

export function NextSteps() {
  const [d, setD] = useState(null);
  useEffect(() => { api('/admin/next-steps').then(setD).catch(() => setD(null)); }, []);
  if (!d) return null;
  return <section className="admin-panel desk-next" data-testid="next-steps">
    <h2>Ab kya karna hai {d.todo ? <small data-testid="next-steps-count">({d.todo})</small> : null}</h2>
    <ul>{d.items.map((i) => <li key={i.key} className={i.done ? 'is-done' : 'is-todo'}>
      <Link to={i.go} data-testid={'next-step-' + i.key}>{i.done ? <CheckCircle2 size={15} aria-hidden="true" /> : <Circle size={15} aria-hidden="true" />} {i.line}</Link></li>)}</ul>
  </section>;
}

export function OwnerSearch() {
  const [q, setQ] = useState(''), [d, setD] = useState(null);
  useEffect(() => {
    if (q.trim().length < 2) { setD(null); return undefined; }
    const t = setTimeout(() => api('/admin/search?' + new URLSearchParams({ q: q.trim() })).then(setD).catch(() => setD(null)), 250);
    return () => clearTimeout(t);
  }, [q]);
  const none = d && !d.papers.length && !d.students.length;
  return <section className="admin-panel desk-search" data-testid="owner-search">
    <label className="desk-search-box"><Search size={15} aria-hidden="true" />
      <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Paper ka naam / id, ya student ka naam / phone ke aakhri 4 ank" aria-label="Super Admin search" data-testid="owner-search-input" /></label>
    {none && <p className="admin-note" data-testid="owner-search-none">Kuch nahi mila.</p>}
    {d && !none && <ul className="desk-results" data-testid="owner-search-results">
      {d.papers.map((p) => <li key={'p' + p.id}><Link to={p.go} data-testid={'owner-search-paper-' + p.id}>{p.title} <small>paper · {p.state}</small></Link></li>)}
      {d.students.map((s) => <li key={'s' + s.id}><Link to={s.go} data-testid={'owner-search-student-' + s.id}>{s.name} <small>{s.phone}</small></Link></li>)}
    </ul>}
  </section>;
}
