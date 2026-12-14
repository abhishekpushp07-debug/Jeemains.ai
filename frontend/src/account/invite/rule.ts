// Phase 37b: the gentle sign-in invitation's cap rules, pure (no React, no storage, no clock of its own), so they can be
// tested over many simulated days. Days are IST calendar days. See phase37b/requirement.md REQ-884..890.
export const HOUR = 3600_000;
export const GAP_MS = 4 * HOUR; // two invitations are always ≥ 4 h apart (REQ-886)
export const FIRST_SESSION_MS = 2 * 60_000; // never in the first 2 minutes of the very first session (REQ-887)
export const MAX_PER_DAY = 2; // never more than 2 in one day (REQ-885)
export const SLOW_AFTER = 3; // 3 "Abhi nahi" in a row → 1 every 3 days (REQ-890)
export const SLOW_DAYS = 3;
const IST_MS = 5.5 * HOUR;

export type Close = "abhi" | "soft"; // "Abhi nahi" vs swiped / tapped outside / sign-in cancelled or failed
export type InviteState = {
  first: number | null; // the very first time the app was opened
  last: number | null; // the last time an invitation was shown
  day: string | null; // the IST day of `count`
  count: number; // invitations shown on `day`
  lastClose: Close | null; // how the last one shown was closed
  noDay: string | null; // the IST day "Abhi nahi" was tapped (nothing more that day)
  streak: number; // "Abhi nahi" taps in a row
};
export const START: InviteState = { first: null, last: null, day: null, count: 0, lastClose: null, noDay: null, streak: 0 };

export const istDay = (t: number) => new Date(t + IST_MS).toISOString().slice(0, 10);
const dayNo = (t: number) => Math.floor((t + IST_MS) / (24 * HOUR));

export type Ctx = { signedIn: boolean; busy: boolean };

/** Why not (or null: it may show now). Pure: same state, time and context → same answer. */
export function blocked(s: InviteState, now: number, ctx: Ctx): string | null {
  if (ctx.signedIn) return "signed-in";
  if (ctx.busy) return "busy";
  if (s.first == null || now - s.first < FIRST_SESSION_MS) return "first-session";
  const today = istDay(now);
  if (s.noDay === today) return "abhi-nahi-today";
  if (s.last != null && now - s.last < GAP_MS) return "gap";
  if (s.streak >= SLOW_AFTER && s.last != null && dayNo(now) - dayNo(s.last) < SLOW_DAYS) return "slow";
  const count = s.day === today ? s.count : 0;
  if (count >= MAX_PER_DAY) return "max-2";
  if (count === 1 && s.lastClose !== "soft") return "max-1"; // a 2nd only after a soft close of the 1st
  if (count === 1 && s.streak >= SLOW_AFTER) return "slow";
  return null;
}

/** The app was opened (records the very first session). */
export const opened = (s: InviteState, now: number): InviteState => (s.first == null ? { ...s, first: now } : s);

/** An invitation was shown. */
export function shown(s: InviteState, now: number): InviteState {
  const today = istDay(now);
  return { ...s, last: now, day: today, count: (s.day === today ? s.count : 0) + 1, lastClose: null };
}

/** It was closed: "Abhi nahi" (nothing more today; the 3rd in a row slows it to 1 every 3 days) or softly. */
export function closed(s: InviteState, how: Close, now: number): InviteState {
  if (how === "abhi") return { ...s, lastClose: "abhi", noDay: istDay(now), streak: s.streak + 1 };
  return { ...s, lastClose: "soft", streak: 0 };
}

/** Of two copies (device and server mirror), the one that has seen more: the later `last`, else more taps. */
export function newer(a: InviteState, b: InviteState): InviteState {
  if ((a.last ?? 0) !== (b.last ?? 0)) return (a.last ?? 0) > (b.last ?? 0) ? a : b;
  return a.streak >= b.streak ? a : b;
}
