// JEE Main · 2027 Jan Attempt (later the Apr Attempt): every shift of the session as its own mock. Everything here is
// read from our own server (backend/shift_papers.py), which can still change after the store build: the tile's name,
// chip, line and ribbon, the dates, the words of every state, the switches. The phone only draws what it is told.
import { ApiError, BACKEND, api, clearRapidAccess, rapidAccess } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { Level, readLevel } from "@/src/analysis/levels";

// ---- The session screen (GET /api/shift/session, signed-in students) ------------------------------------------------
export type ShiftPaper = { set_id: string; source: "memory" | "official"; count: number; of: number | null; minutes: number | null; maximum: number | null };
/** The student's first finished attempt: the ranked one. `rank`/`n` null until the leaderboard is ready. */
export type ShiftFirst = { score: number; maximum: number | null; rank: number | null; n: number | null };
export type ShiftMine = { action: "start" | "resume" | "result"; attempt_id: string; result_id: string; attempts: number; first: ShiftFirst | null };
/** One level of the card's strip: how many of the paper's questions the website counted as that level. */
export type ShiftLevel = { key: Level; name: string; n: number };
export type Shift = {
  id: string; n: number; time: string; starts_at: number; state: "before" | "waiting" | "paper"; label: string; note: string;
  paper: ShiftPaper | null; mine: ShiftMine | null; matched: number; levels: ShiftLevel[];
};
export type ShiftDay = { day: string; label: string; weekday: string; today: boolean; shifts: Shift[] };
export type ShiftSession = {
  id: string; name: string; chip: string; title: string; line: string; notice: string; starts_at: number; ready: number;
  days: ShiftDay[]; pills: { id: string; name: string }[]; mine_ok: boolean; rank_chip: boolean;
};

const str = (v: unknown, max = 300) => (typeof v === "string" ? v.trim().slice(0, max) : "");
const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : null);
const whole = (v: unknown) => (Number.isInteger(v) && (v as number) > 0 ? (v as number) : null);

function cleanPaper(p: any): ShiftPaper | null {
  const set_id = str(p?.set_id, 80), count = whole(p?.count);
  if (!/^[A-Za-z0-9_-]{6,80}$/.test(set_id) || !count || (p.source !== "memory" && p.source !== "official")) return null;
  const of = whole(p.of);
  return { set_id, source: p.source, count, of: of && of >= count ? of : null, minutes: whole(p.minutes), maximum: whole(p.maximum) };
}

function cleanMine(m: any): ShiftMine | null {
  if (!m || !["start", "resume", "result"].includes(m.action)) return null;
  const attempt_id = str(m.attempt_id, 80), result_id = str(m.result_id, 80);
  if ((m.action === "resume" && !attempt_id) || (m.action === "result" && !result_id)) return null;
  const f = m.first, score = num(f?.score), rank = whole(f?.rank), n = whole(f?.n);
  const first = score === null ? null : { score, maximum: whole(f.maximum), rank: rank && n && rank <= n ? rank : null, n: rank && n && rank <= n ? n : null };
  return { action: m.action, attempt_id, result_id, attempts: whole(m.attempts) || 0, first };
}

/** The strip of a paper's levels: each level once, with its word and a whole number; nothing unless one is above 0. */
function cleanLevels(v: unknown): ShiftLevel[] {
  const out: ShiftLevel[] = [];
  for (const l of Array.isArray(v) ? v.slice(0, 8) : []) {
    const key = readLevel(l?.key), name = str(l?.name, 16);
    if (key && name && Number.isInteger(l.n) && l.n >= 0 && l.n <= 300 && !out.some(x => x.key === key)) out.push({ key, name, n: l.n });
  }
  return out.some(l => l.n > 0) ? out : [];
}

/** Whatever cannot be drawn rightly is left out: a shift without its id or words, a paper without its id. */
function cleanShift(s: any): Shift | null {
  const id = str(s?.id, 20), label = str(s?.label, 80);
  if (!/^\d{4}-\d{2}-\d{2}-s[1-9]$/.test(id) || !label || !["before", "waiting", "paper"].includes(s.state)) return null;
  const paper = s.state === "paper" ? cleanPaper(s.paper) : null;
  if (s.state === "paper" && !paper) return null;
  return { id, n: whole(s.n) || Number(id.slice(-1)), time: str(s.time, 30), starts_at: num(s.starts_at) || 0, state: s.state, label,
    note: str(s.note, 80), paper, mine: paper ? cleanMine(s.mine) : null, matched: whole(s.matched) || 0, levels: paper ? cleanLevels(s.levels) : [] };
}

function clean(d: any): ShiftSession {
  if (!d || !Array.isArray(d.days) || !str(d.title)) throw new ApiError("Shifts abhi load nahi ho paaye. Dobara try karo.", 0);
  const days = d.days.slice(0, 40).map((day: any) => ({
    day: str(day?.day, 10), label: str(day?.label, 12), weekday: str(day?.weekday, 4), today: day?.today === true,
    shifts: (Array.isArray(day?.shifts) ? day.shifts : []).slice(0, 4).map(cleanShift).filter(Boolean) as Shift[],
  })).filter((day: ShiftDay) => /^\d{4}-\d{2}-\d{2}$/.test(day.day) && day.label && day.shifts.length);
  const pills = (Array.isArray(d.pills) ? d.pills : []).map((p: any) => ({ id: str(p?.id, 20), name: str(p?.name, 16) })).filter((p: any) => p.id && p.name);
  return { id: str(d.id, 20), name: str(d.name, 24), chip: str(d.chip, 14), title: str(d.title, 60), line: str(d.line, 30), notice: str(d.notice),
    starts_at: num(d.starts_at) || 0, ready: whole(d.ready) || 0, days, pills: pills.length > 1 ? pills : [], mine_ok: d.mine_ok === true, rank_chip: d.rank_chip === true };
}

async function ours(path: string, uid: string, signal: AbortSignal, again = true): Promise<any> {
  const token = await rapidAccess(uid);
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/shift${path}`, { signal, headers: { Accept: "application/json", Authorization: `Bearer ${token}` } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted. Please try again.", 0);
  }
  if (res.status === 401 && again) {
    const body = await res.json().catch(() => null);
    // The website wants a fresh session: the usual session check renews it. Otherwise our own pass has run out.
    if (body?.code === "website_session") await api("/auth/session").catch(() => null);
    else clearRapidAccess();
    return ours(path, uid, signal, false);
  }
  if (!res.ok) throw new ApiError(res.status === 401 ? "Please sign in again." : "Shifts abhi load nahi ho paaye. Dobara try karo.", res.status);
  return res.json().catch(() => null);
}

/** The session shown now (or the one of a pill): its days, shifts, papers and the student's own state of each. */
export const getSession = (uid: string, id: string) => async (signal: AbortSignal) =>
  clean(await ours(`/session${id ? `?id=${encodeURIComponent(id)}` : ""}`, uid, signal));

const indian = new Intl.NumberFormat("en-IN");
/** "4,560" (and "1,23,456"). */
export const count = (n: number) => indian.format(n);
/** A score as marks: 180, or 179.5 when a dropped question gave a part. */
export const marks = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(2).replace(/0+$/, "").replace(/\.$/, ""));

/** Home's tile, in COMEDK's place. `on` false: Home shows COMEDK's tile exactly as before. */
export type ShiftTile = { on: boolean; id?: string; name?: string; chip?: string; line?: string; ribbon?: string; ready?: number };

async function getTile(signal: AbortSignal): Promise<ShiftTile> {
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/shift/home`, { signal, headers: { Accept: "application/json" } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted. Please try again.", 0);
  }
  if (!res.ok) throw new ApiError("Not loaded.", res.status);
  return res.json();
}

// A word too long for the tile is cut at the last whole word that fits, never in the middle of one.
const text = (v: unknown, max: number) => {
  const s = typeof v === "string" ? v.trim().replace(/\s+/g, " ") : "";
  if (s.length <= max) return s;
  const cut = s.slice(0, max + 1).lastIndexOf(" ");
  return (cut > 0 ? s.slice(0, cut) : s.slice(0, max)).trim();
};

/** The tile when our server says it is on and names it; null otherwise (then nothing changes on Home). The lengths are
 *  what half a phone screen shows on one line (a browser cannot shrink a word to fit). */
export function useShiftTile(): { name: string; chip: string; line: string; ribbon: string } | null {
  const tile = useCached<ShiftTile>("shift.home", getTile).data;
  const name = text(tile?.name, 18);
  if (tile?.on !== true || !name) return null;
  return { name, chip: text(tile.chip, 14), line: text(tile.line, 18), ribbon: text(tile.ribbon, 12) };
}
