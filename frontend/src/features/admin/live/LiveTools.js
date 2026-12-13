import React, { useState } from 'react';
import { toast } from 'sonner';
import { CheckCircle2, XCircle, ClipboardCheck, TimerReset, ShieldCheck } from 'lucide-react';
import { post } from '../../../lib/api';
import { Button } from '../../../components/ui/button';

export const today = () => new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });
const when = t => new Date(t * 1000).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });

function Rows({ rows, id }) {
  return <ul className="ld-rows" data-testid={id}>{rows.map((r, i) => <li key={i} data-testid={`${id}-${r.key}`} data-ok={r.ok ? 'pass' : 'fail'}>
    {r.ok ? <CheckCircle2 size={16} className="ld-pass" aria-label="Pass" /> : <XCircle size={16} className="ld-fail" aria-label="Fail" />}<span><b>{r.key}</b> · {r.why}</span></li>)}</ul>;
}

function useRun(fn, reload) {
  const [busy, setBusy] = useState(false);
  const run = async (...a) => {
    setBusy(true);
    try { const r = await fn(...a); await reload(); return r; } catch (e) { toast.error(e.message); return null; } finally { setBusy(false); }
  };
  return [busy, run];
}

function Checklists({ runs, reload }) {
  const [day, setDay] = useState(today());
  const [busy, run] = useRun(kind => post('/admin/live-day/checklist', { kind, day }), reload);
  return <section className="ld-card" data-testid="live-checklists"><h2><ClipboardCheck size={16} aria-hidden="true" /> Checklists</h2>
    <div className="ld-form"><input type="date" value={day} onChange={e => setDay(e.target.value)} aria-label="Series ka din" data-testid="live-checklist-day" />
      <Button type="button" disabled={busy} onClick={() => run('pre')} data-testid="live-checklist-pre">Khulne se pehle</Button>
      <Button type="button" variant="outline" disabled={busy} onClick={() => run('post')} data-testid="live-checklist-post">Band hone ke baad</Button></div>
    {['pre', 'post'].map(k => runs[k] && <div key={k}><p className="ld-muted" data-testid={'live-checklist-' + k + '-head'}>{k === 'pre' ? 'Khulne se pehle' : 'Band hone ke baad'} · {runs[k].day} · {when(runs[k].at)} · {runs[k].ok ? 'sab pass' : 'kuch fail'}</p>
      <Rows rows={runs[k].rows} id={'live-checklist-' + k + '-rows'} /></div>)}
  </section>;
}

function ExtendForm({ extensions, reload }) {
  const [day, setDay] = useState(today()), [minutes, setMinutes] = useState(15), [reason, setReason] = useState('');
  const [busy, run] = useRun(() => post('/admin/live-day/extend', { day, minutes: Number(minutes), reason: reason.trim() }), reload);
  const go = async () => { const r = await run(); if (r) { toast.success(r.message); setReason(''); } };
  return <section className="ld-card" data-testid="live-extend"><h2><TimerReset size={16} aria-hidden="true" /> Din ka samay badhao</h2>
    <p className="ld-muted">Sirf us din ka aakhri Start aur band hona aage jaata hai (kabhi peeche nahi). Jo test band hone se kat rahe the unhe utne minute milte hain.</p>
    <div className="ld-form"><input type="date" value={day} onChange={e => setDay(e.target.value)} aria-label="Din" data-testid="live-extend-day" />
      <input type="number" min={1} max={120} value={minutes} onChange={e => setMinutes(e.target.value)} aria-label="Minute" style={{ width: 90 }} data-testid="live-extend-minutes" />
      <input className="ld-wide" value={reason} maxLength={300} onChange={e => setReason(e.target.value)} placeholder="Wajah (jaise: server 12 minute dheema tha)" aria-label="Wajah" data-testid="live-extend-reason" />
      <Button type="button" disabled={busy || reason.trim().length < 5} onClick={go} data-testid="live-extend-save">Badhao</Button></div>
    {extensions.length > 0 && <ul className="ld-rows" data-testid="live-extend-list">{extensions.map(x => <li key={x.day}>{x.day}: kul +{x.minutes} minute</li>)}</ul>}
  </section>;
}

function Integrity({ last, reload }) {
  const [day, setDay] = useState(today());
  const [busy, run] = useRun(() => post('/admin/live-day/integrity', { day }), reload);
  return <section className="ld-card" data-testid="live-integrity"><h2><ShieldCheck size={16} aria-hidden="true" /> Roz ki integrity jaanch</h2>
    <p className="ld-muted">Sirf padhti hai: attempts, answers aur results milte hain ya nahi. Kuch badalti nahi.</p>
    <div className="ld-form"><input type="date" value={day} onChange={e => setDay(e.target.value)} aria-label="Din" data-testid="live-integrity-day" />
      <Button type="button" disabled={busy} onClick={() => run()} data-testid="live-integrity-run">Jaancho</Button></div>
    {last && <><p data-testid="live-integrity-summary">{last.day}: {last.checked} attempts jaanche, <b>{last.count}</b> mismatch.</p>
      {last.mismatches.length > 0 && <ul className="ld-rows" data-testid="live-integrity-list">{last.mismatches.map((m, i) => <li key={i}><XCircle size={16} className="ld-fail" aria-hidden="true" />{m.label} · {m.attempt_id}</li>)}</ul>}</>}
  </section>;
}

export function LiveTools({ d, reload }) {
  return <div className="ld-grid"><Checklists runs={d.runs} reload={reload} /><ExtendForm extensions={d.extensions} reload={reload} /><Integrity last={d.runs.integrity} reload={reload} /></div>;
}
