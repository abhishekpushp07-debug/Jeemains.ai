// Phase 98 (NeetLive live_day): the live-day state students see: the owner's banner and which calm "thodi der baad" switches are on.
// One shared poll every 15 s while the tab is visible (the answer is the same for everyone and cached 5 s). JeeLive: never polls, all Off.
import { useEffect, useState } from 'react';
import SITE from '../exam-site.json';
import { api } from './api';

export const LIVE_DAY = !!SITE.live_day;
const OFF = { banner: null, starts: false, pdf: false, share: false, analysis: false, board: false, deadline_v: 0 };
export const LIVE_WORDS = {
  pdf: 'PDF thodi der baad',
  share: 'Share thodi der baad',
  analysis: 'Analysis thodi der baad khulega. Aapka score upar hai aur bilkul safe hai.',
  board: 'Leaderboard thodi der baad dikhega. Aapka score bilkul safe hai.',
};
let cur = OFF, timer = null;
const subs = new Set();

async function poll() {
  if (document.visibilityState === 'visible') {
    try { cur = { ...OFF, ...(await api('/live/status')) }; subs.forEach(f => f(cur)); } catch { /* the last state stays */ }
  }
  timer = setTimeout(poll, 15000);
}

export function useLiveStatus() {
  const [s, set] = useState(cur);
  useEffect(() => {
    if (!LIVE_DAY) return undefined;
    subs.add(set); set(cur);
    if (!timer) poll();
    return () => { subs.delete(set); if (!subs.size) { clearTimeout(timer); timer = null; } };
  }, []);
  return LIVE_DAY ? s : OFF;
}
