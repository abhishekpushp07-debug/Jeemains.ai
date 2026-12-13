import React from 'react';
import { Activity, AlertTriangle, Database, Gauge, Layers, Clock } from 'lucide-react';

const hhmm = t => new Date(t * 1000).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Kolkata' });
const Kv = ({ k, v, id }) => <div className="ld-kv"><small>{k}</small><b data-testid={id}>{v}</b></div>;

function Minutes({ rows }) {
  return <div className="ld-scroll"><table className="ld-table" data-testid="live-minutes">
    <thead><tr><th>Minute</th><th>Start</th><th>Save</th><th>Submit</th><th>Requests</th></tr></thead>
    <tbody>{rows.map(r => <tr key={r.minute}><td>{hhmm(r.minute)}</td><td>{r.starts}</td><td>{r.saves}</td><td>{r.submits}</td><td>{r.requests}</td></tr>)}</tbody>
  </table></div>;
}

function Paths({ rows }) {
  if (!rows.length) return <p className="ld-muted" data-testid="live-paths-empty">Pichhle 5 minute mein koi error ya dheemi request nahi.</p>;
  return <div className="ld-scroll"><table className="ld-table" data-testid="live-paths">
    <thead><tr><th>Path</th><th>Errors</th><th>Dheemi (&gt;1 s)</th></tr></thead>
    <tbody>{rows.map(p => <tr key={p.path}><td>{p.path}</td><td>{p.errors}</td><td>{p.slow}</td></tr>)}</tbody>
  </table></div>;
}

const rate = c => (c.rate == null ? 'abhi koi read nahi' : `${c.rate}% (${c.hits} / ${c.hits + c.misses})`);

export function LiveNumbers({ d }) {
  const n = d.numbers, q = d.queues, sum = k => n.minutes.reduce((a, r) => a + r[k], 0);
  return <div className="ld-grid" data-testid="live-numbers">
    <section className="ld-card"><h2><Activity size={16} aria-hidden="true" /> Abhi test mein</h2><div className="ld-big" data-testid="live-in-test">{d.in_test}</div>
      <Kv k="Start (5 min)" v={sum('starts')} id="live-starts-5m" /><Kv k="Save (5 min)" v={sum('saves')} id="live-saves-5m" /><Kv k="Submit (5 min)" v={sum('submits')} id="live-submits-5m" />
      <Kv k="Servers jinke numbers aaye" v={n.workers} id="live-workers" /></section>
    <section className="ld-card"><h2><AlertTriangle size={16} aria-hidden="true" /> Errors aur dheemi (5 min)</h2>
      <Kv k="Errors" v={n.errors} id="live-errors" /><Kv k="Dheemi requests" v={n.slow} id="live-slow" /><Paths rows={n.paths} /></section>
    <section className="ld-card"><h2><Layers size={16} aria-hidden="true" /> Queues</h2>
      <Kv k="Grading: intezaar / chal rahi" v={`${q.grade.queued} / ${q.grade.running}`} id="live-queue-grade" />
      <Kv k="Dobara jaanch: intezaar / chal rahi" v={`${q.regrade.queued} / ${q.regrade.running}`} id="live-queue-regrade" />
      <Kv k="PDF ban rahi (abhi)" v={q.pdf_in_flight} id="live-queue-pdf" /></section>
    <section className="ld-card"><h2><Gauge size={16} aria-hidden="true" /> Cache hits (5 min)</h2>
      <Kv k="Paper pack" v={rate(n.cache.pack)} id="live-cache-pack" /><Kv k="Board" v={rate(n.cache.board)} id="live-cache-board" /><Kv k="Public pages" v={rate(n.cache.public)} id="live-cache-public" /></section>
    <section className="ld-card"><h2><Database size={16} aria-hidden="true" /> Backup</h2><p className="ld-muted" data-testid="live-backup">{d.backup.available ? d.backup.words : 'Platform se nahi milta'}</p></section>
    <section className="ld-card"><h2><Clock size={16} aria-hidden="true" /> Late start ka niyam</h2><p data-testid="live-late-start">{d.late_start.words}</p></section>
    <section className="ld-card" style={{ gridColumn: '1 / -1' }}><h2>Har minute (sab servers)</h2><Minutes rows={n.minutes} /></section>
  </div>;
}
