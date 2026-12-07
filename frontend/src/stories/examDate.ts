// Stories 2.0, pocket 5 (plan/plan.md): an exam's date on its coming-soon story, by India's calendar and our server's
// clock (src/stories/edition.ts), so a phone with a wrong clock still counts right. Four states: not announced yet
// (no date: the owner has not written one), so many days to go, the exam is today, the exam is over.
const DAY = 86_400_000, IST_MS = 5.5 * 3600_000;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export type DateState =
  | { kind: "none" }
  | { kind: "days"; days: number; date: string }
  | { kind: "today"; date: string }
  | { kind: "over"; date: string };

/** "2027-05-23" → the day number and "23 May 2027"; anything else (or a date that does not exist) → null. */
function parse(iso: unknown): { day: number; date: string } | null {
  const m = typeof iso === "string" ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  if (!m) return null;
  const y = +m[1], mo = +m[2], d = +m[3], t = new Date(Date.UTC(y, mo - 1, d));
  if (t.getUTCFullYear() !== y || t.getUTCMonth() !== mo - 1 || t.getUTCDate() !== d) return null;
  return { day: t.getTime() / DAY, date: `${d} ${MONTHS[mo - 1]} ${y}` };
}

export function dateState(iso: unknown, nowMs: number): DateState {
  const p = parse(iso);
  if (!p) return { kind: "none" };
  const days = p.day - Math.floor((nowMs + IST_MS) / DAY);
  return days > 0 ? { kind: "days", days, date: p.date } : days === 0 ? { kind: "today", date: p.date } : { kind: "over", date: p.date };
}
