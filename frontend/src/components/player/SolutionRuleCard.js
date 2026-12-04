import React, { useState } from 'react';
import { BookOpenCheck, X } from 'lucide-react';
import './solution.css';

export function solutionRules(block) {
  if (!block?.offered) return [];
  const m = block.per_question_seconds ? Math.round(block.per_question_seconds / 60) : null;
  const total = block.total_seconds ? Math.round(block.total_seconds / 60) : null;
  return [
    'Har sawaal par “Solution” button hai. Kholte hi us sawaal ka jawab pakka ho jata hai.',
    m ? 'Solution khula ho tab paper ki ghadi rukti hai. Band karte hi bacha samay wapas.' : 'Is paper mein ghadi nahi; solution bas khulta hai.',
    m ? `Har sawaal ke solution ke liye ${m} minute; is paper mein solution ka kul samay ${total} minute.` : null,
  ].filter(Boolean);
}

export function SolutionRuleCard({ block, attemptId, compact = false }) {
  const key = 'solution-rules-seen:' + attemptId;
  const [hidden, setHidden] = useState(() => compact && sessionStorage.getItem(key) === '1');
  const rules = solutionRules(block);
  if (!rules.length || hidden) return null;
  const hide = () => { sessionStorage.setItem(key, '1'); setHidden(true); };
  return <div className={'solution-rules' + (compact ? ' is-compact' : '')} data-testid={compact ? 'player-solution-rules' : 'get-ready-solution-rules'}>
    <BookOpenCheck size={18} aria-hidden="true" />
    <ul>{rules.map((r) => <li key={r}>{r}</li>)}</ul>
    {compact && <button type="button" className="solution-rules-x" aria-label="Theek hai" data-testid="player-solution-rules-dismiss" onClick={hide}><X size={16} /></button>}
  </div>;
}
