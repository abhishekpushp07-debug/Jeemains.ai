import React from 'react';
import { Info } from 'lucide-react';
import { useLiveStatus } from '../lib/liveStatus';
import '../live-day.css';

// Phase 98 H: the owner's calm status line for signed-in students (Super Admin › Live day). Nothing shows while it is empty.
export function LiveBanner() {
  const { banner } = useLiveStatus();
  if (!banner) return null;
  return <div className="ld-banner" role="status" aria-live="polite" data-testid="live-banner"><Info size={16} aria-hidden="true" /><span data-testid="live-banner-text">{banner}</span></div>;
}

export function LiveLater({ kind, text }) {
  return <div className="ld-later" role="status" data-testid={'live-later-' + kind}><Info size={18} aria-hidden="true" /><p>{text}</p></div>;
}
