// Super Admin › Guides (owner, 5 Dec): upload JEE Guides articles yourself (.md / .txt / .docx, many at once, or paste), then
// Publish. A published guide is public at /guides/<slug>; the next deploy also writes it as static HTML and into sitemap.xml.
import React, {useCallback, useEffect, useState} from 'react';
import {Link} from 'react-router-dom';
import {Eye, EyeOff, FileUp, Loader2, Newspaper, Trash2} from 'lucide-react';
import {toast} from 'sonner';
import {api, del, post, put} from '../../lib/api';
import {usePageTitle} from '../../lib/pageMeta';
import {ErrorBox} from '../../components/Shared';
import {Button} from '../../components/ui/button';
import {readTime} from '../Guides';
import {HAS_SHIFTS, nl} from '../../lib/examProfile';
import './guides-admin.css';

const FORMAT = `slug: jee-main-mock-score-leak
practice: Free JEE Main mock tests | /jee-main/free-mock-tests
# Where your JEE Main mock score leaks
First paragraph (it becomes the Google description if you skip "description:").
## A section heading
- a bullet point        1. a numbered step
**bold words** and [a link](/jee-main/pyq)`;
// NeetLive (Phase 87): the same format with NEET's own addresses; a .docx also keeps its pictures and tables
const FORMAT_NEET = `slug: neet-ug-mock-score-leak
practice: Free NEET UG mock tests | /neet-ug/free-mock-tests
# Where your NEET UG mock score leaks
First paragraph (it becomes the Google description if you skip "description:").
## A section heading
- a bullet point        1. a numbered step
| Subject | Questions |   (a table: one | row | per line)
**bold words** and [a link](/neet-ug/pyq)`;

const pictures = {};   // a .docx's pictures kept (shown in the log line)
async function textOf(file) {
  if (/\.docx$/i.test(file.name)) {
    const form = new FormData(); form.append('file', file);
    const r = await api('/admin/guides/docx', {method: 'POST', body: form});
    pictures[file.name] = r.pictures || 0;
    return r.text;
  }
  if (!/\.(md|markdown|txt)$/i.test(file.name)) throw new Error('Sirf .md, .txt ya .docx file chalegi.');
  return file.text();
}

function Upload({onDone}) {
  const [publish, setPublish] = useState(false), [busy, setBusy] = useState(false), [paste, setPaste] = useState(''), [log, setLog] = useState([]);
  async function run(jobs) {
    setBusy(true); const out = [];
    for (const [name, get] of jobs) {
      try { const r = await post('/admin/guides', {text: await get(), publish}); out.push({name, ok: true, msg: `${r.updated ? 'Update' : 'Naya'} · ${r.status === 'published' ? 'Published' : 'Draft'} · /guides/${r.slug}${pictures[name] ? ` · ${pictures[name]} tasveer` : ''}`}); }
      catch (e) { out.push({name, ok: false, msg: e.message}); }
      setLog([...out]);
    }
    setBusy(false); onDone();
    const bad = out.filter(x => !x.ok).length;
    bad ? toast.error(`${bad} article save nahi hue. Neeche wajah dekho.`) : toast.success(`${out.length} article save ho gaye.`);
    return out;
  }
  const files = e => { const list = [...e.target.files]; e.target.value = ''; if (list.length) run(list.map(f => [f.name, () => textOf(f)])); };
  return <section className="ga-card" data-testid="guides-upload">
    <h2><FileUp size={18}/>Articles daalo</h2>
    <label className="ga-check"><input type="checkbox" checked={publish} onChange={e => setPublish(e.target.checked)} data-testid="guides-publish-now"/>Save karte hi publish karo</label>
    <label className={'ga-drop' + (busy ? ' is-busy' : '')} data-testid="guides-file-label">
      <input type="file" multiple accept=".md,.markdown,.txt,.docx" disabled={busy} onChange={files} data-testid="guides-file-input"/>
      {busy ? <Loader2 size={18} className="spin"/> : <FileUp size={18}/>}<span>Files chuno (.md, .txt, .docx), ek saath kai bhi</span></label>
    <textarea value={paste} onChange={e => setPaste(e.target.value)} placeholder="Ya poora article yahan paste karo…" rows={7} data-testid="guides-paste"/>
    <Button type="button" disabled={busy || paste.trim().length < 20} onClick={() => run([['Pasted article', async () => paste]]).then(out => { if (out.every(x => x.ok)) setPaste(''); })} data-testid="guides-paste-save">Paste wala save karo</Button>
    {log.length > 0 && <ul className="ga-log" data-testid="guides-log">{log.map((x, i) => <li key={i} className={x.ok ? 'is-ok' : 'is-bad'} data-testid={'guides-log-' + i}><b>{x.name}</b> {x.msg}</li>)}</ul>}
    <details className="ga-help" data-testid="guides-format"><summary>Article ka format</summary><pre>{HAS_SHIFTS ? FORMAT : FORMAT_NEET}</pre>
      <p>Sirf "# Heading" zaroori hai. Upar wali lines (slug, title, description, kicker, practice) chahe to likho. Word file mein Heading 1 / Heading 2 aur bullet list wahi kaam karte hain. Same slug dobara daalne par article update hota hai.</p></details>
  </section>;
}

function Row({g, onChange}) {
  const [busy, setBusy] = useState(false), live = g.status === 'published';
  async function act(fn, ok) { setBusy(true); try { await fn(); toast.success(ok); onChange(); } catch (e) { toast.error(e.message); } finally { setBusy(false); } }
  return <li className="ga-row" data-testid={'guide-row-' + g.slug}>
    <div className="ga-row-main"><Link to={'/guides/' + g.slug} target="_blank" data-testid={'guide-open-' + g.slug}>{g.h1}</Link>
      <small>/guides/{g.slug} · {readTime(g.words)}</small></div>
    <span className={'ga-status' + (live ? ' is-live' : '')} data-testid={'guide-status-' + g.slug}>{live ? 'Published' : 'Draft'}</span>
    <Button type="button" variant="outline" size="sm" disabled={busy} data-testid={'guide-toggle-' + g.slug}
      onClick={() => act(() => put(`/admin/guides/${g.slug}/status`, {status: live ? 'draft' : 'published'}), live ? 'Draft mein wapas.' : 'Publish ho gaya.')}>
      {live ? <EyeOff size={15}/> : <Eye size={15}/>}{live ? 'Unpublish' : 'Publish'}</Button>
    <Button type="button" variant="ghost" size="sm" disabled={busy} aria-label={'Hide ' + g.h1} data-testid={'guide-hide-' + g.slug}
      onClick={() => window.confirm(`"${g.h1}" chhupa dein? Website se hat jayega (data delete nahi hota).`) && act(() => del('/admin/guides/' + g.slug), 'Chhupa diya.')}><Trash2 size={15}/></Button>
  </li>;
}

export default function AdminGuides() {
  usePageTitle('Guides · Super Admin');
  const [d, setD] = useState(null), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/guides').then(x => { setD(x); setError(''); }, e => setError(e.message)), []);
  useEffect(() => { load(); }, [load]);
  return <div className="ga-page" data-testid="admin-guides">
    <header className="ga-head"><Newspaper size={22}/><div><h1>{nl('JEE Guides')}</h1>
      <p data-testid="guides-counts">{d ? `${d.published} published · ${d.total - d.published} draft` : 'Loading…'} · public page <Link to="/guides" target="_blank" data-testid="guides-public-link">/guides</Link></p></div></header>
    <p className="ga-note">Publish hote hi article website par dikhta hai. Agle deploy par woh bina JavaScript wale HTML aur sitemap.xml mein bhi aa jata hai.</p>
    <Upload onDone={load}/>
    {error && <ErrorBox error={error} retry={load}/>}
    {d && (d.items.length ? <ul className="ga-list" data-testid="guides-list-admin">{d.items.map(g => <Row key={g.slug} g={g} onChange={load}/>)}</ul>
      : <p className="ga-empty" data-testid="guides-admin-empty">Abhi koi article nahi. Upar se pehla article daalo.</p>)}
  </div>;
}
