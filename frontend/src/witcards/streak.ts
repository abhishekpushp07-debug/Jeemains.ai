// Phase 34h Story streak, the phone's side (the same rules as backend/features/witcards/streak.py): a day counts once
// 5 NEW Wit Cards are seen in Chapter Stories, days on IST. Signed in, the account's numbers come from the server (in
// the reply to the seen sync, no extra request per card); a guest keeps the day counts on the phone, merged once on
// sign-up (the longer current run wins).
import { storage } from "@/src/utils/storage";

export const GOAL = 5;
export const MILESTONES = [3, 7, 15, 30, 50, 100];
export const DAYS_KEY = "witcards.story_days";
export type Days = Record<string, number>;
export type Streak = { current: number; best: number; today_count: number; today_done: boolean; goal: number; last7: { day: string; count: number; done: boolean }[] };

const DAY_MS = 86400000, IST_MS = 19800000;
export const istDay = (t = Date.now()) => new Date(t + IST_MS).toISOString().slice(0, 10);
const shift = (day: string, n: number) => new Date(Date.parse(`${day}T00:00:00Z`) + n * DAY_MS).toISOString().slice(0, 10);

export function summarize(days: Days, today = istDay()): Streak {
  const done = (d: string) => (days[d] ?? 0) >= GOAL;
  let d = done(today) ? today : shift(today, -1), current = 0;
  while (done(d)) { current += 1; d = shift(d, -1); }
  let best = 0, run = 0, prev = "";
  for (const k of Object.keys(days).filter(done).sort()) { run = prev && shift(prev, 1) === k ? run + 1 : 1; best = Math.max(best, run); prev = k; }
  const n = days[today] ?? 0;
  const last7 = Array.from({ length: 7 }, (_, i) => { const day = shift(today, i - 6); return { day, count: days[day] ?? 0, done: done(day) }; });
  return { current, best: Math.max(best, current), today_count: n, today_done: n >= GOAL, goal: GOAL, last7 };
}

export async function readDays(): Promise<Days> {
  const raw = await storage.getItem(DAYS_KEY, "");
  try { return typeof raw === "string" && raw ? JSON.parse(raw) : {}; } catch { return {}; }
}
export const writeDays = (d: Days) => storage.setItem(DAYS_KEY, JSON.stringify(d));
