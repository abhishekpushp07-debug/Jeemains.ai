// What a track's 24 mocks look like for this student. Our server (backend/score200.py) reads them from jeelive.ai as the
// student and hands them over in order, Mock 1 … Mock 24, each "soon" (no paper yet), "start", "resume" or "done". Until
// the website has the door, every mock is "soon", and each opens here by itself the day it is published, without an app
// update. A paper opens as every paper does (its page, the get-ready, the timer, the result); a Weightage Precised Mock
// is the student's own request and is made by jeelive.ai (POST /score200/{series}/weightage, the website's pack
// handoff/website_to_app/05_SCORE200_CONNECTION.md).
import { ApiError, BACKEND, api, clearRapidAccess, post, rapidAccess } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { MOCKS, TrackId } from "./tracks";

export type MockState = "soon" | "start" | "resume" | "done";
/** One mock: `paper` opens its start page; `attempt` resumes it or opens its result (`score`/`max` once it is out). */
export type Mock = { n: number; state: MockState; paper?: string; attempt?: string; score?: number; max?: number; left?: number };
/** A Weightage Precised Mock the student asked for: made by the website on one of the 24 mocks' recipes; `number` = its
 *  number among this student's papers of the series (#1, #2 …). */
export type Fresh = Omit<Mock, "n"> & { paper: string; reference?: number | null; number?: number | null };
export type TrackMocks = { ready: boolean; mocks: Mock[]; fresh_open: boolean; fresh: Fresh[] };

const soon = (): Mock[] => Array.from({ length: MOCKS }, (_, i) => ({ n: i + 1, state: "soon" }));
const SOON: TrackMocks = { ready: false, mocks: soon(), fresh_open: false, fresh: [] };

// Preview only (__DEV__ is false in every store build): `?look=sample` shows each state once, so the owner can see them.
const SAMPLE: TrackMocks = {
  ready: true, fresh_open: true, fresh: [],
  mocks: soon().map(m => m.n === 1 ? { ...m, state: "done", paper: "sample", attempt: "sample", score: 168, max: 300 }
    : m.n === 2 ? { ...m, state: "done", paper: "sample", attempt: "sample", score: 212, max: 300 }
      : m.n === 3 ? { ...m, state: "resume", paper: "sample", attempt: "sample", left: 4325 }
        : m.n <= 8 ? { ...m, state: "start", paper: "sample" } : m),
};
export const isSample = (look?: string) => __DEV__ && look === "sample";

async function get(track: TrackId, uid: string, signal: AbortSignal, again = true): Promise<TrackMocks> {
  const token = await rapidAccess(uid);
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/score200/${track}`, { signal, headers: { Accept: "application/json", Authorization: `Bearer ${token}` } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted. Please try again.", 0);
  }
  if (res.status === 401 && again) {
    const body = await res.json().catch(() => null);
    // The website wants a fresh session: the usual session check renews it. Otherwise our own pass has run out.
    if (body?.code === "website_session") await api("/auth/session").catch(() => null);
    else clearRapidAccess();
    return get(track, uid, signal, false);
  }
  if (!res.ok) throw new ApiError(res.status === 401 ? "Please sign in again." : "Mocks abhi load nahi ho paaye. Dobara try karo.", res.status);
  const d = await res.json();
  return Array.isArray(d?.mocks) && d.mocks.length === MOCKS ? d : SOON;
}

/** The track's mocks for this student (kept on the phone, read again when the screen comes back). */
export function useTrackMocks(track: TrackId, uid: string, sample: boolean) {
  const res = useCached<TrackMocks>(uid && !sample ? `u.${uid}.s200.${track}` : null, signal => get(track, uid, signal));
  return sample ? { ...res, data: SAMPLE, error: "", loading: false } : res;
}

export const doneCount = (mocks: Mock[]) => mocks.filter(m => m.state === "done").length;
export const bestScore = (mocks: Mock[]) => mocks.reduce<Mock | null>((b, m) => (m.score != null && m.max && (!b || m.score > (b.score ?? -1)) ? m : b), null);
/** The mock the list points at: the first one in order the student can start or resume. */
export const nextUp = (mocks: Mock[]) => mocks.find(m => m.state === "resume") ?? mocks.find(m => m.state === "start");

export const FRESH_CLOSED = "Naya paper abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega.";
/** Asks jeelive.ai for a new weightage paper of this track on the recipe of published Mock `reference`; `key` = the
 *  same for every retry of this one request, so it is never made twice. When the website cannot make a valid paper it
 *  says why, and that reason is what the student reads. */
export async function makeFresh(track: TrackId, key: string, reference: number): Promise<string> {
  let made: { paper_id?: unknown } | null;
  try {
    made = await post<{ paper_id?: unknown }>(`/score200/${track}/weightage`, { request_key: key, mock: reference });
  } catch (e: any) {
    // Only the website's bare "no such door" (before it has one) becomes our line; its own reasons ("Yeh series abhi
    // khuli nahi hai.", "Mock nahi mila.") are shown word for word, like every other refusal.
    if (e instanceof ApiError && (e.status === 404 || e.status === 405) && /^(not found|method not allowed|this request could not finish\. please try again\.)?$/i.test(e.message.trim())) throw new ApiError(FRESH_CLOSED, e.status);
    throw e;
  }
  if (typeof made?.paper_id !== "string" || !/^[A-Za-z0-9_-]{1,64}$/.test(made.paper_id)) throw new ApiError("Paper ban nahi paaya. Dobara try karo.", 502);
  return made.paper_id;
}
