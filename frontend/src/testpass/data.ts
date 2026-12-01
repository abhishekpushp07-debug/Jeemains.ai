// "Aage ke AITS" (the owner's test account only): every All India day; an upcoming day can be taken now as this
// account's private "TEST · …" copy. The website's pack handoff/website_to_app/06_TEST_PASS_AITS.md and its code
// (backend/tejas/test_pass.py): GET /test-pass/aits lists the days, POST /test-pass/aits/{date} gives the copy's set id,
// then the copy opens like every paper (its page, the get-ready, the timer, the result). Every other account gets 404,
// so the app shows nothing for it. The real paper, its day, other students and every rank never change.
import { ApiError, api, post } from "@/src/api/client";
import { useCached } from "@/src/useCached";

export type PassAttempt = { id: string; status: string; score: number | null; maximum: number | null };
export type PassDay = { day: number; date: string; state: string; ready: boolean; title: string; copy_id: string | null; attempt: PassAttempt | null };
/** open: false = this account has no pass (or the owner took it off). */
export type PassView = { open: false } | { open: true; series: string; days: PassDay[] };

export const PASS_CLOSED = "Yeh TEST pass ab band hai.";
const ID = /^[A-Za-z0-9_-]{1,64}$/;
const DATE = /^\d{4}-\d{2}-\d{2}$/;
/** A TEST copy's paper: the website names every copy "testpass-…" (test_pass.py copy_id). It never counts anywhere. */
export const isTestCopy = (setId?: unknown) => typeof setId === "string" && setId.startsWith("testpass-");

const id = (v: unknown) => (typeof v === "string" && ID.test(v) ? v : null);
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);
const text = (v: unknown, max: number) => (typeof v === "string" ? v.slice(0, max) : "");

function attemptOf(a: any): PassAttempt | null {
  const aid = id(a?.id);
  return aid ? { id: aid, status: text(a.status, 20), score: num(a.score), maximum: num(a.maximum) } : null;
}

function shape(d: any): PassView {
  const days: PassDay[] = (Array.isArray(d?.days) ? d.days : []).filter((x: any) => typeof x?.date === "string" && DATE.test(x.date)).map((x: any) => ({
    day: Number.isInteger(x.day) ? x.day : 0, date: x.date, state: text(x.state, 20), ready: x.ready === true,
    title: text(x.title, 160) || "All India test", copy_id: id(x.copy_id), attempt: attemptOf(x.attempt),
  }));
  return { open: true, series: text(d?.series, 120) || "All India JEE Mains Test Series", days };
}

async function read(signal: AbortSignal): Promise<PassView> {
  try {
    return shape(await api("/test-pass/aits", { signal }));
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) return { open: false };
    throw e;
  }
}

// Preview only (__DEV__ is false in every store build): `?look=sample` shows each row once, so the owner can see them.
const SAMPLE: PassView = {
  open: true, series: "All India JEE Mains Test Series", days: [
    { day: 1, date: "2026-12-09", state: "upcoming", ready: true, title: "AITS · Test 01", copy_id: null, attempt: { id: "sample", status: "completed", score: 186, maximum: 300 } },
    { day: 2, date: "2026-12-10", state: "upcoming", ready: true, title: "AITS · Test 02", copy_id: "sample", attempt: { id: "sample", status: "active", score: null, maximum: null } },
    { day: 3, date: "2026-12-11", state: "upcoming", ready: true, title: "AITS · Test 03", copy_id: "sample", attempt: null },
    { day: 4, date: "2026-12-12", state: "upcoming", ready: true, title: "AITS · Test 04", copy_id: null, attempt: null },
    { day: 5, date: "2026-12-13", state: "upcoming", ready: false, title: "AITS · Test 05", copy_id: null, attempt: null },
  ],
};
export const isSample = (look?: string) => __DEV__ && look === "sample";

/** This account's pass, read again each time Home or the screen asks (never painted from an old copy: a pass the
 *  owner took off must not show). */
export function useTestPass(uid: string | undefined, sample = false) {
  const res = useCached<PassView>(uid && !sample ? `u.${uid}.testpass` : null, read, false);
  return sample ? { ...res, data: SAMPLE, error: "", loading: false } : res;
}

/** The day's TEST copy (the same copy again while the paper is unchanged): its set id, to open like any paper. */
export async function makeCopy(date: string): Promise<string> {
  if (!DATE.test(date)) throw new ApiError("Yeh din All India series mein nahi hai.", 404);
  const r = await post<{ set_id?: unknown }>(`/test-pass/aits/${date}`, {});
  const sid = id(r?.set_id);
  if (!sid) throw new ApiError("TEST copy nahi khul paayi. Dobara try karo.", 502);
  return sid;
}

export type DayAction = { kind: "resume" | "result" | "start" | "make" | "opened" | "not_ready"; label: string; to?: string };
/** What a day offers, in the website's own order (TestPass.js DayAction): the copy's attempt first, then the copy, then
 *  a new copy for an upcoming day whose paper is ready. */
export function actionOf(d: PassDay): DayAction {
  const a = d.attempt;
  if (a && (a.status === "active" || a.status === "in_progress")) return { kind: "resume", label: "Resume", to: `/attempt/${a.id}` };
  if (a) return { kind: "result", label: a.score != null ? `Result · ${a.score}${a.maximum ? `/${a.maximum}` : ""}` : "Result", to: `/result/${a.id}` };
  if (d.copy_id) return { kind: "start", label: "Start", to: `/set/${d.copy_id}` };
  if (d.state !== "upcoming") return { kind: "opened", label: "Series page se dijiye" };
  if (!d.ready) return { kind: "not_ready", label: "Paper abhi nahi laga" };
  return { kind: "make", label: "TEST copy kholo" };
}

/** The website's words for a day (TestPass.js STATE). */
export const STATE: Record<string, string> = { upcoming: "Aane wala din", live: "Aaj live", start_closed: "Start band", ended: "Khatam", archive: "Practice", closed: "Band" };
export const dayDate = (date: string) => new Date(`${date}T12:00:00+05:30`).toLocaleDateString("en-IN", { timeZone: "Asia/Kolkata", weekday: "short", day: "numeric", month: "short" });
