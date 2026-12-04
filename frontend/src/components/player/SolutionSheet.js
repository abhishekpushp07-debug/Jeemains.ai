import React, { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { BookOpenCheck, Clock3, Lock, X } from 'lucide-react';
import { api } from '../../lib/api';
import { Button } from '../ui/button';
import { QuestionContent, MathText } from '../QuestionContent';
import './solution.css';

const clock = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function useSolution(attemptId, qid, initial) {
  const [sol, setSol] = useState(initial?.question_id === qid ? initial : null), [err, setErr] = useState('');
  useEffect(() => {
    if (sol?.question_id === qid) return undefined;
    let live = true;
    api(`/attempts/${attemptId}/solution/${qid}`).then((r) => { if (live) setSol(r.solution); }).catch((e) => { if (live) setErr(e.message); });
    return () => { live = false; };
  }, [attemptId, qid, sol]);
  return [sol, err];
}

function Answer({ sol }) {
  const shown = sol.type === 'mcq' ? (sol.source_option_labels?.[sol.answer] || sol.answer) : sol.answer;
  return <div className="solution-answer" data-testid="solution-sheet-answer"><span>Sahi jawab</span><strong><MathText text={String(shown ?? '')} /></strong></div>;
}

export function SolutionSheet({ attemptId, open, number, initial, serverNow, onClose }) {
  const [sol, err] = useSolution(attemptId, open.question_id, initial);
  const [, tick] = useState(0), fired = useRef(false), [busy, setBusy] = useState(false);
  useEffect(() => { const t = setInterval(() => tick((v) => v + 1), 500); return () => clearInterval(t); }, []);
  const left = open.until == null ? null : Math.max(0, Math.ceil((open.until * 1000 - serverNow()) / 1000));
  useEffect(() => {
    if (left === 0 && !fired.current) { fired.current = true; onClose(true); }
  }, [left, onClose]);
  const close = async () => { setBusy(true); try { await onClose(false); } finally { setBusy(false); } };
  const shut = useRef(null), closeRef = useRef(close);
  closeRef.current = close;
  useEffect(() => {   // keyboard: focus starts on the close button, Escape closes
    shut.current?.focus();
    const onKey = (e) => { if (e.key === 'Escape') { e.preventDefault(); closeRef.current(); } };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);
  return createPortal(<div className="solution-backdrop" data-testid="solution-sheet">
    <section className="solution-sheet" role="dialog" aria-modal="true" aria-label={`Question ${number} ka solution`}>
      <header className="solution-head">
        <div><span className="solution-kicker"><BookOpenCheck size={15} /> Solution</span><h2 data-testid="solution-sheet-title">Question {number}</h2></div>
        <Button ref={shut} variant="ghost" className="solution-x" aria-label="Solution band karo" data-testid="solution-sheet-x" disabled={busy} onClick={close}><X size={20} /></Button>
      </header>
      <div className="solution-clocks">
        <div className={'solution-left' + (left !== null && left <= 60 ? ' urgent' : '')} data-testid="solution-sheet-left">
          <Clock3 size={16} />{left === null ? 'Is paper mein ghadi nahi' : <>Is sawaal ke liye bacha <b>{clock(left)}</b></>}
        </div>
        {open.paper_left != null && <div className="solution-paused" data-testid="solution-sheet-paper-paused">Paper ki ghadi ruki hai · <b>{clock(open.paper_left)}</b></div>}
      </div>
      {open.ends_paper && <p className="solution-warn" data-testid="solution-sheet-ends-paper">Solution ka kul samay is sheet ke saath khatam hoga. Iska samay poora hote hi paper apne-aap submit ho jayega.</p>}
      <p className="solution-lock" data-testid="solution-sheet-lock"><Lock size={14} /> Is sawaal ka jawab ab pakka hai. Sirf “Mark for review” badal sakte hain.</p>
      <div className="solution-body" data-testid="solution-sheet-body">
        {err ? <p className="solution-warn">{err}</p> : !sol ? <p className="solution-loading">Solution aa raha hai…</p> : <>
          <Answer sol={sol} />
          {(sol.solution || sol.solution_asset_count) ? <QuestionContent question={sol} solution base={`/attempts/${attemptId}/questions/${sol.question_id}`} />
            : <p className="solution-loading">Is sawaal ka sirf sahi jawab hai.</p>}
        </>}
      </div>
      <footer className="solution-foot">
        <Button className="btn btn-primary full-width" data-testid="solution-sheet-close" disabled={busy} onClick={close}>Band karo · wapas paper par</Button>
      </footer>
    </section>
  </div>, document.body);   // on top of the whole page, outside the player's own layers
}
