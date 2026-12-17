// Super Admin › Handbook (Phase 102 U): read-only, the same words as memory/neetlive/handbook/*.md. A tiny renderer: headings, lists, bold, code.
import React, { useEffect, useState } from 'react';
import { BookOpen } from 'lucide-react';
import { api } from '../../lib/api';
import { AdminHeading } from '../../components/admin/AdminShared';

const inline = (t) => t.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((p, i) => (p.startsWith('**') ? <b key={i}>{p.slice(2, -2)}</b> : p.startsWith('`') ? <code key={i}>{p.slice(1, -1)}</code> : p));

function Text({ text }) {
  const out = [];
  let list = null;
  text.split('\n').forEach((ln, i) => {
    const li = ln.match(/^\s*(?:-|\d+\.)\s+(.*)$/);
    if (li) { (list = list || []).push(<li key={i}>{inline(li[1])}</li>); return; }
    if (list) { out.push(<ul key={'l' + i}>{list}</ul>); list = null; }
    if (ln.startsWith('## ')) out.push(<h3 key={i}>{inline(ln.slice(3))}</h3>);
    else if (ln.startsWith('# ')) out.push(<h2 key={i}>{inline(ln.slice(2))}</h2>);
    else if (ln.trim()) out.push(<p key={i}>{inline(ln)}</p>);
  });
  if (list) out.push(<ul key="end">{list}</ul>);
  return <div className="handbook-text">{out}</div>;
}

export default function Handbook() {
  const [d, setD] = useState(null), [open, setOpen] = useState(''), [error, setError] = useState('');
  useEffect(() => { api('/admin/handbook').then((x) => { setD(x); setOpen(x.sections[0]?.id || ''); }).catch((e) => setError(e.message)); }, []);
  const s = d?.sections.find((x) => x.id === open);
  return <div className="admin-page handbook-page" data-testid="handbook-page">
    <AdminHeading testId="handbook-title" title="Handbook" text="Upload se regrade tak har kaam, seedhi bhasha mein. Sirf padhne ke liye." />
    {error && <p className="admin-note" data-testid="handbook-error">{error}</p>}
    {d && <div className="handbook-layout">
      <nav className="handbook-toc" aria-label="Handbook" data-testid="handbook-sections">
        {d.sections.map((x) => <button type="button" key={x.id} className={x.id === open ? 'is-active' : ''} onClick={() => setOpen(x.id)} data-testid={'handbook-section-' + x.id}><BookOpen size={14} aria-hidden="true" /> {x.title}</button>)}
      </nav>
      {s && <article data-testid={'handbook-body-' + s.id}><Text text={s.text} /></article>}
    </div>}
  </div>;
}
