import React, { useState } from 'react';
import { BookOpenCheck } from 'lucide-react';
import { Button } from '../ui/button';

// The plan's states: on, dimmed, "Internet chahiye", "Solution result mein milega". No confirm: the rules are shown once on Get Ready.
export function solutionLabel(block, qid, online = true) {
  const v = block?.questions?.[qid] || {};
  const noTotal = typeof block?.total_left === 'number' && block.total_left <= 0.5;
  if (!v.has) return ['Solution nahi', false];
  if (v.locked || v.time_over || noTotal) return ['Solution result mein milega', false];
  if (!online) return ['Internet chahiye', false];
  return ['Solution', true];
}

export function SolutionButton({ block, qid, onOpen, disabled, online = true }) {
  const [busy, setBusy] = useState(false);
  if (!block?.offered) return null;
  const [label, can] = solutionLabel(block, qid, online);
  const seen = !!block.questions?.[qid]?.locked;
  async function go() {
    setBusy(true);
    try { await onOpen(qid); } finally { setBusy(false); }
  }
  return <Button variant="ghost" className={'btn btn-quiet solution-btn' + (seen ? ' is-seen' : '')} data-testid="player-solution-button"
    disabled={!can || busy || disabled || !!block.open} onClick={go}>
    <BookOpenCheck size={17} />{busy ? 'Khul raha hai…' : label}
  </Button>;
}
