// Exam countdown maths (Revision 3, r3-f). Whole days by India time (IST, UTC+5:30); never negative.
import type { Countdown } from "@/src/home/homeConfig";

const DAY_MS = 86_400_000;
const IST_MS = 5.5 * 3_600_000;

/** Days since 1970-01-01 of today's date in India. */
export const istDay = (now: number) => Math.floor((now + IST_MS) / DAY_MS);
const ymdDay = (ymd: string) => {
  const [y, m, d] = ymd.split("-").map(Number);
  return Date.UTC(y, m - 1, d) / DAY_MS;
};

export type CountdownState = { kind: "days"; days: number } | { kind: "started" } | { kind: "tba" };

export function countdownState(c: Countdown, now: number): CountdownState {
  if (!c.date) return { kind: "tba" };
  const left = ymdDay(c.date) - istDay(now);
  return left > 0 ? { kind: "days", days: left } : { kind: "started" };
}

/** Share of the time from the official notice to the exam that has passed (0..1), for the ring. */
export function countdownProgress(c: Countdown, now: number) {
  if (!c.date || !c.announcedOn) return 0;
  const from = ymdDay(c.announcedOn);
  const to = ymdDay(c.date);
  if (to <= from) return 1;
  return Math.min(1, Math.max(0, (istDay(now) - from) / (to - from)));
}
