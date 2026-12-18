// Phase 111 (NeetLive): Super Admin home "Switches": each switch On / Off, a plain reason and its link. 404 (JeeLive) = nothing shown.
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ToggleRight, ToggleLeft, ShieldCheck } from 'lucide-react';
import { api } from '../../lib/api';
import './switches.css';

export function SwitchesSummary() {
  const [d, setD] = useState(null);
  useEffect(() => { api('/admin/switches').then(setD).catch(() => setD(null)); }, []);
  if (!d) return null;
  return <section className="sw-card" data-testid="switches-summary" aria-labelledby="sw-title">
    <h2 id="sw-title">Switches</h2>
    <p className="sw-ai" data-testid="switches-ai-line"><ShieldCheck size={16} aria-hidden="true" /> {d.ai_line}</p>
    <ul className="sw-list">{d.switches.map((s) => <li key={s.id} data-testid={`switch-row-${s.id}`}>
      <span className={'sw-state' + (s.on ? ' on' : '')} data-testid={`switch-state-${s.id}`}>{s.on ? <ToggleRight size={16} aria-hidden="true" /> : <ToggleLeft size={16} aria-hidden="true" />}{s.on ? 'On' : 'Off'}</span>
      <span className="sw-text"><Link to={s.link} data-testid={`switch-link-${s.id}`}>{s.label}</Link><small>{s.reason}</small></span>
    </li>)}</ul>
  </section>;
}
