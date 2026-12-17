// Super Admin › Content check (Phase 102 H / J): is each NEET UG paper ready? Bulk publish shows a preview first; only passing papers go Live.
import React, { useEffect, useState } from 'react';
import { CheckCircle2, XCircle, ClipboardList } from 'lucide-react';
import { toast } from 'sonner';
import { api, post } from '../../lib/api';
import { Button } from '../../components/ui/button';
import { AdminHeading } from '../../components/admin/AdminShared';
import { ChapterPool } from './ChapterPool';

const STATE = { published: 'Live / Off', draft: 'Draft', held: 'Fix baaki', ready: 'Live ke liye taiyaar', checking: 'Jaanch chal rahi hai', reading: 'Padh raha hai' };

export function Checks({ r, id }) {
  return <ul className="cc-checks" data-testid={'content-check-result-' + id}>
    {r.checks.map((c) => <li key={c.key} className={c.ok ? 'is-ok' : 'is-bad'} data-testid={`content-check-${id}-${c.key}`}>
      {c.ok ? <CheckCircle2 size={15} aria-hidden="true" /> : <XCircle size={15} aria-hidden="true" />}<b>{c.title}</b><span>{c.line}</span></li>)}
  </ul>;
}

function PaperRow({ p, picked, toggle, result, check }) {
  return <li className="cc-row" data-testid={'content-check-paper-' + p.id}>
    <label><input type="checkbox" checked={picked} onChange={() => toggle(p.id)} data-testid={'content-check-pick-' + p.id} /> <b>{p.title || p.id}</b> <small>{p.kind === 'book_mock' ? 'upload' : 'paper'} · {STATE[p.state] || p.state}</small></label>
    <Button type="button" variant="outline" onClick={() => check(p.id)} data-testid={'content-check-run-' + p.id}>Jaancho</Button>
    {result && <div className={'cc-verdict ' + (result.ok ? 'is-ok' : 'is-bad')} data-testid={'content-check-verdict-' + p.id}>{result.ok ? 'Taiyaar: Live ho sakta hai' : 'Abhi Live nahi ho sakta'}</div>}
    {result && <Checks r={result} id={p.id} />}
  </li>;
}

function Preview({ pre, busy, publish }) {
  return <section className="admin-panel" data-testid="content-check-preview">
    <h2>Preview: yeh paper Live honge</h2>
    <ol>{pre.items.map((r) => <li key={r.id} data-testid={'content-check-preview-' + r.id}>{r.ok ? <CheckCircle2 size={14} /> : <XCircle size={14} />} {r.title || r.id}: {r.ok ? 'paas' : 'fail, Off rahega'}</li>)}</ol>
    <Button type="button" disabled={busy || !pre.publishable.length} onClick={publish} data-testid="content-check-publish">Sirf paas wale Live karo ({pre.publishable.length})</Button>
  </section>;
}

export default function ContentCheck() {
  const [papers, setPapers] = useState(null), [picked, setPicked] = useState([]), [results, setResults] = useState({}), [pre, setPre] = useState(null), [busy, setBusy] = useState(false);
  const load = () => api('/admin/content-check/papers').then((d) => setPapers(d.items)).catch((e) => toast.error(e.message));
  useEffect(() => { load(); }, []);
  const toggle = (id) => { setPre(null); setPicked((x) => (x.includes(id) ? x.filter((i) => i !== id) : [...x, id])); };
  const check = (id) => api('/admin/content-check/sets/' + encodeURIComponent(id)).then((r) => setResults((x) => ({ ...x, [id]: r }))).catch((e) => toast.error(e.message));
  async function preview() { setBusy(true); try { setPre(await post('/admin/content-check/bulk-preview', { items: picked })); } catch (e) { toast.error(e.message); } finally { setBusy(false); } }
  async function publish() {
    setBusy(true);
    try { const r = await post('/admin/content-check/bulk-publish', { items: picked }); toast.success(`${r.message} ${r.blocked.length ? r.blocked.length + ' paper Off rahe (check fail).' : ''}`); setPre(null); setPicked([]); load(); }
    catch (e) { toast.error(e.message); } finally { setBusy(false); }
  }
  return <div className="admin-page" data-testid="content-check-page">
    <AdminHeading testId="content-check-title" title="Content check" text="Har NEET UG paper Live hone se pehle: 180 sawaal (45 × 4), A–D, poori key, pictures, koi khaali ya dohraya sawaal nahi, +4 / −1 total 720. Fail paper Live nahi hota." />
    <section className="admin-panel">
      <h2><ClipboardList size={16} aria-hidden="true" /> Paper</h2>
      {!papers ? <p className="admin-note">Load ho raha hai…</p> : !papers.length ? <p className="admin-note" data-testid="content-check-empty">Abhi koi NEET UG paper nahi hai. Pehle Upload se paper lagao.</p>
        : <ul className="cc-list">{papers.map((p) => <PaperRow key={p.id} p={p} picked={picked.includes(p.id)} toggle={toggle} result={results[p.id]} check={check} />)}</ul>}
      <Button type="button" disabled={busy || !picked.length} onClick={preview} data-testid="content-check-preview-button">Preview dekho ({picked.length})</Button>
    </section>
    {pre && <Preview pre={pre} busy={busy} publish={publish} />}
    <ChapterPool />
  </div>;
}
