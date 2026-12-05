// Matched: the JEE Main questions that matched ours, shift by shift. Read from our own server (backend/matched.py), which
// is open to everyone: no sign-in, no account in the request.
import { ApiError, BACKEND } from "@/src/api/client";
import { storage } from "@/src/utils/storage";

export type Picture = { url: string; w: number | null; h: number | null };
/** One question as it was supplied: words (maths in $…$), options, pictures; and its solution when given: the place of the
 *  right option (from 0), the answer in words, the worked solution and its pictures. On one of ours, `qid` = its id in the
 *  shift's real paper; `score` = how close the match is (0-100, whole numbers), null when the website sent none;
 *  `locations` = every place this question of ours appears in the app, oldest first (only read: nothing opens from it). */
export type Side = { text: string; options: string[]; images: Picture[]; correct: number | null; answer: string; solution: string; solution_images: Picture[]; source?: string; tag?: string; qid?: string; score?: number | null; locations?: Place[] };
/** A place one of our questions appears in: its section (AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks)
 *  and its label ("AITS Mock 12 · Q 5"). */
export type Place = { section: string; label: string };
export type MatchedItem = { n: number | null; subject: string; chapter: string; jee: Side; ours: Side[]; day?: string; shift?: number };
/** `paper_id` = the shift's real paper on jeelive.ai ("Attempt all matched"), "" until one is attached; `paper_questions` = how many of ours are in it.
 *  `headline` = the website's own line for a shift matched from its whole database; "" (or missing) for one published the old way. */
export type ShiftSummary = { id: string; day: string; shift: number; asked: number | null; matched: number; headline?: string; paper_id?: string; paper_questions?: number; subjects: { name: string; n: number }[]; updated_at?: number };
/** A Matched mock: several shifts' matched questions in one paper of the website (75 at most, 25 a subject). `paper_id` "" = not attached yet. */
export type MockSummary = { id: string; number: number | null; title: string; paper_id: string; shifts: string[]; subjects: { name: string; n: number }[]; questions: number; minutes: number; marks: number; updated_at: number };
export type MatchedIndex = { total: number; updated_at: number; shifts: ShiftSummary[]; mocks?: MockSummary[] };
/** A shift; or a mock's paper in the same shape, where each item carries its own `day` and `shift`. */
export type MatchedShift = ShiftSummary & { items: MatchedItem[] };

async function get<T>(path: string, signal: AbortSignal): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/matched${path}`, { signal, headers: { Accept: "application/json" } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted. Please try again.", 0);
  }
  if (!res.ok) throw new ApiError(res.status === 404 ? "Yeh shift ab yahan nahi hai." : "Matched abhi load nahi ho paaya. Dobara try karo.", res.status);
  return res.json();
}
/** Every paper the list names: the shifts' and the mocks'. */
const papersOf = (d: MatchedIndex) => [...d.shifts.map(s => s.paper_id), ...(d.mocks || []).map(m => m.paper_id)];
export const getIndex = async (signal: AbortSignal) => { const d = await get<MatchedIndex>("", signal); void remember(papersOf(d)); return d; };
export const getShift = (id: string) => async (signal: AbortSignal) => { const d = await get<MatchedShift>("/" + id, signal); void remember([d.paper_id]); return d; };
/** The shift whose real paper this is: the test player and the solutions show the JEE question under each of ours. */
export const getPaper = (paper: string) => (signal: AbortSignal) => get<MatchedShift>("/paper/" + paper, signal);

// The papers this phone has seen named by a Matched shift. The test player and the solutions ask the server about a
// paper only when its id is here, so an ordinary paper costs nothing.
const PAPERS = "matched.papers";
let papers: Set<string> | null = null;
async function known() {
  if (!papers) papers = new Set(String(await storage.getItem<string>(PAPERS, "")).split(",").filter(Boolean));
  return papers;
}
async function remember(ids: (string | undefined)[]) {
  const set = await known(), before = set.size;
  for (const id of ids) if (id) set.add(id);
  if (set.size !== before) void storage.setItem(PAPERS, [...set].slice(-300).join(","));
}
export const isMatchedPaper = async (paper: string) => (await known()).has(paper);

// A phone that never opened Matched still learns its papers: the public list is read once per run of the app (and its
// papers are remembered above), the first time a paper this phone does not know is opened.
// A failed read (no line) is tried again only after a minute, not on every question drawn.
let listed: Promise<Set<string>> | null = null;
export async function inMatchedList(paper: string) {
  listed ||= getIndex(new AbortController().signal)
    .then(d => new Set(papersOf(d).filter((id): id is string => !!id)))
    .catch(() => { setTimeout(() => { listed = null; }, 60_000); return new Set<string>(); });
  return (await listed).has(paper);
}

/** A Matched page the sign-in screen may lead back to (a shift, or the list). */
export const isMatchedPath = (path?: string) => !!path && /^\/matched(\/\d{4}-\d{2}-\d{2}-s[1-9])?$/.test(path);

const at = (day: string) => new Date(day + "T12:00:00+05:30");
/** "Jan 2027" */
export const monthLabel = (day: string) => at(day).toLocaleDateString("en-IN", { month: "short", year: "numeric", timeZone: "Asia/Kolkata" });
/** "Mon, 25 Jan" */
export const dayLabel = (day: string) => at(day).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short", timeZone: "Asia/Kolkata" });
/** "25 Jan" */
export const shortDay = (day: string) => at(day).toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" });
/** "18 of 75 matched", or "18 matched" when the paper's size was not given. */
export const countLine = (s: { matched: number; asked: number | null }) => (s.asked ? `${s.matched} of ${s.asked} matched` : `${s.matched} matched`);
export const SHORT: Record<string, string> = { Mathematics: "Maths" };
/** The year of the JEE Main the shift belongs to: "2027". */
export const yearOf = (day: string) => day.slice(0, 4);

export type MonthGroup = { key: string; label: string; matched: number; days: { day: string; shifts: ShiftSummary[] }[] };
/** Month, then day, then shift: the newest month and day first, a day's shifts in their own order (1, then 2). */
export function byMonth(shifts: ShiftSummary[]): MonthGroup[] {
  const months: MonthGroup[] = [];
  for (const s of [...shifts].sort((a, b) => (a.day === b.day ? a.shift - b.shift : a.day < b.day ? 1 : -1))) {
    const key = s.day.slice(0, 7);
    let month = months.find(m => m.key === key);
    if (!month) months.push(month = { key, label: monthLabel(s.day), matched: 0, days: [] });
    let day = month.days.find(d => d.day === s.day);
    if (!day) month.days.push(day = { day: s.day, shifts: [] });
    day.shifts.push(s);
    month.matched += s.matched;
  }
  return months;
}
