// High chance chapter-wise (website pack v7 §3): the chapters, the review that makes no paper, the mock, "Mere High
// chance mocks" and the coverage line. Every door is the website's own, reached through our /api/jl proxy with the
// student's own session, and every one sits behind the website's chapter-wise switch: anything but `open: true`
// (false, a failure, an odd answer) keeps today's High chance pages exactly as they are. The app never asks for 76+.
import { ApiError, api, post } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { SUBJECTS, Subject } from "@/src/choice/api";

const EXAM = "jee-main";
export const TOP = 75;

export type Pick = { subject: Subject; key: string };
export type CwChapter = Pick & { name: string; mcq: number; numerical: number; total: number; ids: string[] };
export type CwList = { revision: number; max: number; minutes: Record<Subject, number>; subjects: { name: Subject; chapters: CwChapter[] }[] };
export type CwAsk =
  | { mode: "weightage"; chapters: Pick[]; total?: number; counts?: Record<Subject, number>; more: Pick[] }
  | { mode: "chapter_pick"; chapters: Pick[]; question_ids: string[] };
export type ReviewRow = Pick & { name: string; have: number; n: number; more: boolean; new: number; again: number };
export type Review = { rows: ReviewRow[]; count: number; counts: Record<Subject, number>; maximum: number; minutes: number };
export type MockState = "start" | "resume" | "result";
export type MyMock = {
  number: number; paper_id: string; title: string; kind: string; questions: number; maximum: number | null; minutes: number | null; chapters: number;
  created_at: number; state: MockState; attempt: { id: string; status: string } | null; score: number | null; best: number | null; tries: number;
};
export type MyMocks = { items: MyMock[]; page: number; pages: number; total: number; made: number; taken: number; best: { number: number; score: number; maximum: number; percent: number } | null };
export type Part = { total: number; seen: number; percent: number };
export type Coverage = { all: Part; subjects: { name: Subject; part: Part }[] };

const isSubject = (s: unknown): s is Subject => SUBJECTS.includes(s as Subject);
const num = (v: unknown, least = 0) => (typeof v === "number" && Number.isFinite(v) && v >= least ? v : null);
const whole = (v: unknown) => { const n = num(v); return n !== null && Number.isInteger(n) ? n : null; };
const text = (v: unknown) => (typeof v === "string" && v.trim() ? v.trim() : null);
export const pickId = (p: Pick) => `${p.subject}|${p.key}`;

/** The chapter list, or null when any part of it is not as the website promised. */
export function readList(d: any): CwList | null {
  if (!d || !Array.isArray(d.subjects) || whole(d.revision) === null) return null;
  const subjects: CwList["subjects"] = [];
  for (const s of d.subjects) {
    if (!isSubject(s?.name) || !Array.isArray(s.chapters)) return null;
    const chapters: CwChapter[] = [];
    for (const c of s.chapters) {
      const key = text(c?.key), name = text(c?.name), total = whole(c?.total);
      if (!key || !name || total === null || !Array.isArray(c.ids)) return null;
      chapters.push({ subject: s.name, key, name, mcq: whole(c.mcq) ?? 0, numerical: whole(c.numerical) ?? 0, total, ids: c.ids.filter((x: unknown) => typeof x === "string") });
    }
    subjects.push({ name: s.name, chapters: chapters.filter(c => c.total > 0) });
  }
  const per = d.minutes_per_question || {};
  const minutes = Object.fromEntries(SUBJECTS.map(s => [s, num(per[s], 0.1) ?? 2])) as Record<Subject, number>;
  return { revision: d.revision, max: Math.min(TOP, whole(d.max_questions) || TOP), minutes, subjects: subjects.filter(s => s.chapters.length) };
}

export function readReview(d: any): Review | null {
  if (!d || !Array.isArray(d.rows) || whole(d.count) === null) return null;
  const rows: ReviewRow[] = [];
  for (const r of d.rows) {
    const key = text(r?.key), n = whole(r?.n);
    if (!isSubject(r?.subject) || !key || n === null) return null;
    rows.push({ subject: r.subject, key, name: text(r.name) || key, have: whole(r.have) ?? 0, n, more: r.more === true, new: whole(r.new) ?? 0, again: whole(r.again) ?? 0 });
  }
  const counts = Object.fromEntries(SUBJECTS.map(s => [s, whole(d.counts?.[s]) ?? 0])) as Record<Subject, number>;
  return { rows, count: d.count, counts, maximum: num(d.maximum) ?? d.count * 4, minutes: num(d.minutes) ?? 0 };
}

const STATES: MockState[] = ["start", "resume", "result"];
export function readMine(d: any): MyMocks | null {
  if (!d || !Array.isArray(d.items)) return null;
  const items: MyMock[] = [];
  for (const it of d.items) {
    const paper_id = text(it?.paper_id), number = whole(it?.number);
    if (!paper_id || number === null || !STATES.includes(it.state)) continue; // a row the app cannot act on is left out
    const a = it.attempt && text(it.attempt.id) ? { id: it.attempt.id as string, status: String(it.attempt.status || "") } : null;
    if (it.state !== "start" && !a) continue;
    items.push({ number, paper_id, title: text(it.title) || "High chance mock", kind: text(it.kind) || "Random", questions: whole(it.questions) ?? 0,
      maximum: num(it.maximum), minutes: num(it.minutes), chapters: whole(it.chapters) ?? 0, created_at: num(it.created_at) ?? 0, state: it.state,
      attempt: a, score: typeof it.score === "number" ? it.score : null, best: typeof it.best === "number" ? it.best : null, tries: whole(it.tries) ?? 0 });
  }
  const b = d.counts?.best;
  const best = b && whole(b.number) !== null && typeof b.score === "number" && num(b.maximum, 1) !== null ? { number: b.number, score: b.score, maximum: b.maximum, percent: typeof b.percent === "number" ? b.percent : Math.round((100 * b.score) / b.maximum) } : null;
  return { items, page: whole(d.page) || 1, pages: whole(d.pages) || 1, total: whole(d.total) ?? items.length, made: whole(d.counts?.made) ?? 0, taken: whole(d.counts?.taken) ?? 0, best };
}

const readPart = (p: any): Part | null => {
  const total = whole(p?.total), seen = whole(p?.seen), percent = num(p?.percent);
  return total !== null && seen !== null && percent !== null && seen <= total ? { total, seen, percent: Math.min(100, Math.floor(percent)) } : null;
};
export function readCoverage(d: any): Coverage | null {
  const all = readPart(d?.all);
  if (!all || !all.total) return null;
  const subjects = SUBJECTS.flatMap(s => { const part = readPart(d?.subjects?.[s]); return part && part.total ? [{ name: s, part }] : []; });
  return { all, subjects };
}

/** Is chapter-wise open for this student? Asked fresh (never kept on the phone): only `open: true` opens it. */
export function useCwOpen(uid?: string) {
  const r = useCached<{ open?: unknown }>(uid ? `hc.cw.open.${uid}` : null, signal => api(`/high-chance/chapterwise/open?exam=${EXAM}`, { signal }), false);
  return { open: r.data?.open === true, known: r.data != null || !!r.error, again: r.revalidate };
}
export const useCwList = (uid: string, on: boolean) =>
  useCached<CwList>(on && uid ? `hc.cw.chapters.${uid}` : null, async signal => sure(readList(await api(`/high-chance/chapters?exam=${EXAM}`, { signal })), "Chapters"), false);
export const useCoverage = (uid: string, on: boolean) =>
  useCached<Coverage | null>(on && uid ? `hc.cw.coverage.${uid}` : null, async signal => readCoverage(await api(`/high-chance/coverage?exam=${EXAM}`, { signal })), false);
export const useMyMocks = (uid: string, on: boolean, page: number) =>
  useCached<MyMocks>(on && uid ? `hc.cw.mine.${uid}.${page}` : null, signal => myMocksPage(page, signal), false);
/** One page of "Mere High chance mocks" (12 a page, newest first). */
export const myMocksPage = async (page: number, signal?: AbortSignal) => sure(readMine(await api(`/high-chance/my-mocks?exam=${EXAM}&page=${page}&per_page=12`, { signal })), "Mocks");

/** The website's own sentence; its English contract error (never asked for by the app) and a lost line in plain words. */
const plain = (e: unknown) => (e instanceof ApiError && e.code === "validation_error" ? new ApiError("Yeh mock website ne nahi maana. Ginti dekh kar dobara try karo.", e.status, 0, e.code)
  : e instanceof ApiError && e.status === 0 ? new ApiError("Internet nahi mila. Dobara try karo.", 0) : e);
/** An answer the app cannot read is told as a failure (with its retry), never as "still loading". */
const sure = <T,>(v: T | null, what: string): T => { if (v === null) throw new ApiError(`${what} abhi theek se nahi aaye. Dobara try karo.`, 502); return v; };

/** What the mock would hold, chapter by chapter. Makes no paper. */
export async function reviewCw(ask: CwAsk): Promise<Review> {
  let d: any;
  try { d = await post("/high-chance/chapterwise/review", { exam: EXAM, ...ask }); } catch (e) { throw plain(e); }
  const r = readReview(d);
  if (!r) throw new ApiError("Ginti abhi nahi aa paayi. Dobara try karo.", 502);
  return r;
}

/** "Haan, mock banao": the same key for every retry of one review (never two mocks); `expected` = the rows he saw. */
export async function makeCw(ask: CwAsk, key: string, seen: Review): Promise<string> {
  let made: any;
  const expected = seen.rows.filter(r => r.n > 0).map(r => ({ subject: r.subject, key: r.key, n: r.n }));
  try { made = await post("/high-chance/chapterwise/papers", { exam: EXAM, ...ask, request_key: key, expected }); } catch (e) { throw plain(e); }
  if (typeof made?.set_id !== "string" || !/^[A-Za-z0-9_-]{6,80}$/.test(made.set_id)) throw new ApiError("Mock ban nahi paaya. Dobara try karo.", 502);
  return made.set_id;
}
/** The website's "counts changed since your review" (409): show a fresh review. */
export const changed = (e: unknown) => e instanceof ApiError && e.status === 409;
