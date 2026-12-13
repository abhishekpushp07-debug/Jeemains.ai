// Super Admin › Live day (Phase 98, NeetLive only): live numbers, switches, banner, checklists, extend, integrity, alerts, incident log.
import React, { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Loader2, Radio, BookOpen } from 'lucide-react';
import { api } from '../../../lib/api';
import { usePageTitle } from '../../../lib/pageMeta';
import { ErrorBox } from '../../../components/Shared';
import { LiveNumbers } from './LiveNumbers';
import { LiveControls } from './LiveControls';
import { LiveTools } from './LiveTools';
import { LiveAlerts, LiveLog } from './LiveLog';
import '../../../live-day.css';

function useDashboard() {
  const [d, setD] = useState(null), [error, setError] = useState('');
  const load = useCallback(() => api('/admin/live-day').then(x => { setD(x); setError(''); }).catch(e => setError(e.message)), []);
  useEffect(() => {
    load();
    const t = setInterval(() => { if (document.visibilityState === 'visible') load(); }, 10000);   // never faster than 10 s
    return () => clearInterval(t);
  }, [load]);
  return { d, error, load };
}

export default function LiveDay() {
  usePageTitle('Live day');
  const { d, error, load } = useDashboard();
  if (error && !d) return <ErrorBox message={error} />;
  if (!d) return <Loader2 className="spin" data-testid="live-day-loading" />;
  return <div className="ld" data-testid="live-day-page">
    <header className="ld-head"><div><span className="solution-kicker"><Radio size={15} aria-hidden="true" /> NEET UG · LIVE DAY</span><h1>Live day control room</h1>
      <p>Numbers har 10 second mein taaze hote hain. Har switch Off se shuru hota hai; Off par students ke liye kuch nahi badalta.</p></div>
      <Link className="btn btn-secondary" to="/super-admin/live-day/runbook" data-testid="live-runbook-link"><BookOpen size={16} aria-hidden="true" /> Runbook</Link></header>
    {error && <p className="ld-muted" data-testid="live-day-stale">Taaza numbers nahi aaye ({error}). Pichhle dikh rahe hain.</p>}
    <LiveAlerts d={d} />
    <LiveNumbers d={d} />
    <LiveControls d={d} reload={load} />
    <LiveTools d={d} reload={load} />
    <LiveLog rows={d.incidents} reload={load} />
  </div>;
}
