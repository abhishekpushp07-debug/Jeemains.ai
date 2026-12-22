// Phase 98b: the Match learning client (/api/match/v1/learning/*): the revision queue and tile reports. The server's
// messages are shown exactly as sent (201 "Thanks — we'll check this tile.", 409 already_reported, 429 report_limit).
import type { DueResponse, ReportIn, ReportOk } from "@/src/match/api/learning";
import { ApiError, call, post, V1, type Who, who2h } from "./api";

/** GET /learning/due for 1-5 chapters; null when it can't be read (off, offline): the entry then stays hidden. */
export async function loadDue(w: Who, chapterIds: string[]): Promise<DueResponse | null> {
  if (!chapterIds.length || (!w.token && !w.guestId)) return null;
  try {
    const r = await call(`${V1}/learning/due?chapter_ids=${chapterIds.slice(0, 5).map(encodeURIComponent).join(",")}`, { headers: { Accept: "application/json", ...who2h(w) } }, 6000);
    return r.ok ? ((await r.json()) as DueResponse) : null;
  } catch { return null; }
}

/** POST /learning/report: { ok, message } with the server's own words; a network failure gets a plain retry line. */
export async function sendReport(w: Who, body: ReportIn): Promise<{ ok: boolean; code: string; message: string }> {
  try {
    const r = await post<ReportOk>("/learning/report", w, body);
    return { ok: true, code: "received", message: r.message };
  } catch (e) {
    if (e instanceof ApiError) {
      const b = e.body as { error?: { message?: string }; message?: string } | null;
      return { ok: false, code: e.code, message: b?.error?.message ?? b?.message ?? "Couldn't send the report. Try again." };
    }
    return { ok: false, code: "offline", message: "Couldn't send the report. Check your connection and try again." };
  }
}
