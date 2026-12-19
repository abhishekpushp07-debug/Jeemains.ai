// High chance questions: JEE Main questions on highly repetitive concepts, about 300 a subject, chosen by the owner and
// put up by jeelive.ai. Our server (backend/high_chance.py) says which subjects are open and lists a subject's questions
// WITHOUT options; a mock is made by jeelive.ai (POST /high-chance/papers, the student's own request) and is then an
// ordinary paper: started, solved, marked and analysed like every other one. Until the website says yes for a subject,
// that subject is "Jald aa raha hai"; the day it does, it opens by itself, without an app update.
import { ApiError, BACKEND, api, clearRapidAccess, post, rapidAccess } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { Counts, NONE, Question, SUBJECTS, Subject, minutesFor, splitOf } from "@/src/choice/api";
import { MAKERS } from "@/src/witcircle/shown";

export type HcSubject = { name: Subject; open: boolean; count: number };
/** `look` = the owner's preview (never on the students' server): its PREVIEW switch shows; `sample` = made-up questions. */
export type HcBank = {
  subjects: HcSubject[]; max_questions: number; max_minutes: number; minutes: Record<Subject, number>;
  marks: { correct: number; wrong: number }; look?: boolean; sample?: boolean;
};
/** A question as it is listed (never its options, answer or solution) with the name of its chapter. */
export type HcQuestion = Question & { chapter: string };
export type HcQuestions = { subject: Subject; total: number; items: HcQuestion[] };

export const SLUG: Record<Subject, string> = { Physics: "physics", Chemistry: "chemistry", Mathematics: "mathematics" };
/** The subject's box on the JEE Main page (the real count is inside, from the website). */
export const BOX: Record<Subject, string> = { Physics: "PHY 300", Chemistry: "CHEM 300", Mathematics: "MATHS 300" };
export const subjectOfSlug = (slug?: string) => SUBJECTS.find(s => SLUG[s] === slug);
/** A mock's least and most questions (the owner's rule: 75 at most; a three-subject mock has at least one of each). */
export const MOST = 75, LEAST_MIX = 3;
/** "PHY 300: jald aa raha hai. …" (a box, or the big button, tapped before the website has put its questions up). */
export const soonOf = (name: string) => `${name}: jald aa raha hai. Sawaal ${MAKERS} laga rahe hain; jaise hi lagenge, yeh yahin khul jayega.`;
export const CLOSED = "High chance mock abhi taiyaar ho raha hai. Thodi der mein yeh khul jayega; aapki ginti yahin rahegi.";

async function get<T>(path: string, uid: string, signal: AbortSignal, again = true): Promise<T> {
  const token = await rapidAccess(uid);
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/high-chance${path}`, { signal, headers: { Accept: "application/json", Authorization: `Bearer ${token}` } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted. Please try again.", 0);
  }
  if (res.status === 401 && again) {
    const body = await res.json().catch(() => null);
    // The website wants a fresh session: the usual session check renews it. Otherwise our own pass has run out.
    if (body?.code === "website_session") await api("/auth/session").catch(() => null);
    else clearRapidAccess();
    return get<T>(path, uid, signal, false);
  }
  if (!res.ok) throw new ApiError(res.status === 404 ? "Is subject ke sawaal abhi yahan nahi khul paaye. Thodi der mein dobara dekho." : res.status === 401 ? "Please sign in again." : "Sawaal abhi load nahi ho paaye. Dobara try karo.", res.status);
  return res.json();
}

/** The bank, kept on the phone for a few minutes (it is the same for every student). */
export const useHcBank = (uid?: string) => useCached<HcBank>(uid ? "hc.bank" : null, signal => get<HcBank>("/bank", uid || "", signal));
export const getHcQuestions = (uid: string, subject: Subject) => (signal: AbortSignal) => get<HcQuestions>("/questions/" + SLUG[subject], uid, signal);
export const isOpen = (bank: HcBank | null | undefined, s: Subject) => !!bank?.subjects?.find(x => x.name === s)?.open;
export const poolOf = (bank: HcBank | null | undefined, s: Subject) => bank?.subjects?.find(x => x.name === s)?.count || 0;
const topOf = (bank: HcBank) => Math.min(MOST, bank.max_questions || MOST);

/** A mock's time: each question brings its subject's minutes (Maths 3.2, Physics 2.4, Chemistry 1.6), the sum rounded
 *  up, three hours at most; the count is never lowered for it (75 Maths questions get 3 hours, not 4). */
export const mockMinutes = (c: Counts, bank: HcBank) => Math.min(bank.max_minutes || 180, minutesFor(c, bank.minutes));
export const timeCapped = (c: Counts, bank: HcBank) => minutesFor(c, bank.minutes) > (bank.max_minutes || 180);
/** One subject's mock of `n` questions, as door C takes it. */
export const onlyOf = (s: Subject, n: number): Counts => ({ ...NONE, [s]: n });
/** The most a subject's mock can have: its questions, 75 at most. */
export const subjectMost = (bank: HcBank, s: Subject) => Math.min(topOf(bank), poolOf(bank, s));
/** The most a three-subject mock can have: shared equally (10 = 4 + 3 + 3), no subject asked for more than it has. */
export function mixMost(bank: HcBank) {
  for (let n = topOf(bank); n >= LEAST_MIX; n -= 1) {
    const c = splitOf(n, SUBJECTS);
    if (SUBJECTS.every(s => c[s] <= poolOf(bank, s))) return n;
  }
  return 0;
}

export type HcAsk = { mode: "random"; counts: Counts } | { mode: "pick"; subject: Subject; question_ids: string[] };
/** Asks jeelive.ai to make the mock; `key` = the same for every retry of this one request, so it is never made twice.
 *  `sample` = the owner's preview with made-up questions (the website has no doors yet): whatever its missing door
 *  says, the plain truth is told. */
export async function makeHcMock(ask: HcAsk, key: string, sample: boolean): Promise<string> {
  let made: { set_id?: unknown } | null;
  try {
    made = await post<{ set_id?: unknown }>("/high-chance/papers", { exam: "jee-main", request_key: key, ...ask });
  } catch (e: any) {
    if (e instanceof ApiError && (e.status === 404 || e.status === 405 || (sample && e.status >= 400 && e.status < 500 && e.status !== 401))) throw new ApiError(CLOSED, e.status);
    throw e;
  }
  if (typeof made?.set_id !== "string" || !/^[A-Za-z0-9_-]{6,80}$/.test(made.set_id)) throw new ApiError("Mock ban nahi paaya. Dobara try karo.", 502);
  return made.set_id;
}
