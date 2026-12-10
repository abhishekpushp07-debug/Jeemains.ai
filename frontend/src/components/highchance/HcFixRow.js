// Super Admin › High chance › a PDF's "Theek karo" row: the owner fills the answer and the official chapter; the question joins the list.
import React, { useState } from 'react';
import { Loader2, Plus, Wrench } from 'lucide-react';
import { toast } from 'sonner';
import { post } from '../../lib/api';
import {HOME_EXAM} from '../../lib/exams';

function Answer({ h, value, onChange }) {
  const t = `hc-fix-answer-${h.page}-${h.number}`;
  if (h.type !== 'mcq') return <input className="hc-fix-num" inputMode="decimal" placeholder="Jawab (number)" value={value} onChange={(e) => onChange(e.target.value)} data-testid={t} />;
  return <span className="hc-seg" role="radiogroup" aria-label="Jawab" data-testid={t}>{['A', 'B', 'C', 'D'].map((x) => <button key={x} type="button" role="radio"
    aria-checked={value === x} className={value === x ? 'is-on' : ''} onClick={() => onChange(x)} data-testid={`${t}-${x}`}>{x}</button>)}</span>;
}

export function HcFixRow({ b, h, d, onPage }) {
  const units = (d.units || {})[h.subject] || [];
  const [open, setOpen] = useState(false), [busy, setBusy] = useState(false);
  const [answer, setAnswer] = useState(''), [chapter, setChapter] = useState(units.includes(h.chapter) ? h.chapter : '');
  const id = `${b.id}-${h.page}-${h.number}`;
  async function save() {
    setBusy(true);
    try {
      const r = await post(`/admin/high-chance/${HOME_EXAM}/held/${encodeURIComponent(h.id)}/fix`, { answer, chapter, expected_revision: d.revision });
      toast.success(r.message, { duration: 8000 });
      onPage(r);
    } catch (e) { toast.error(e.message, { duration: 10000 }); } finally { setBusy(false); }
  }
  return <li data-testid={`hc-admin-whole-fix-${id}`}>
    <span className="hc-fix-what"><Wrench size={13} />Page {h.page} · {h.label || `Q ${h.number}`} · {h.why}{h.text ? ` · ${h.text.slice(0, 70)}` : ''}</span>
    {!h.fixable ? <small className="ch-muted" data-testid={`hc-fix-cannot-${id}`}>{h.type ? 'Sawaal ki jagah page par nahi mili' : 'PDF dobara daalne par theek hogi'}</small>
      : !open ? <button type="button" className="hc-fix-btn" onClick={() => setOpen(true)} data-testid={`hc-fix-open-${id}`}><Wrench size={13} />Theek karo</button>
        : <div className="hc-fix-form" data-testid={`hc-fix-form-${id}`}>
          <Answer h={h} value={answer} onChange={setAnswer} />
          <select value={chapter} onChange={(e) => setChapter(e.target.value)} data-testid={`hc-fix-chapter-${id}`}>
            <option value="">Chapter chuniye</option>{units.map((u) => <option key={u} value={u}>{u}</option>)}
          </select>
          <button type="button" className="hc-fix-btn" disabled={busy || !answer.trim() || !chapter} onClick={save} data-testid={`hc-fix-save-${id}`}>
            {busy ? <Loader2 size={13} className="spin" /> : <Plus size={13} />}List mein jodo</button>
        </div>}
  </li>;
}
