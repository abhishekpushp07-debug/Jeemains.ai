// The website's Solution block on a paper (pack v7 §2.2: GET /attempts/{id} and GET /attempts/{id}/solution).
// Read strictly: anything missing, unknown or of the wrong kind is "no Solution", and the paper runs exactly as it
// always did. The website decides where Solution appears; the phone only reads `offered`.

export type SolutionOpen = {
  question_id: string;
  until: number; // the sheet closes then (website clock, seconds since 1970)
  paper_left: number; // the paper's own time left, stopped while the sheet is open
  question_left: number | null;
  ends_paper: boolean; // only a little Solution time is left: the paper ends when this sheet's time ends
};
export type SolutionQuestion = { has: boolean; locked: boolean; time_over: boolean; seconds_used: number };
export type SolutionState = {
  version: number;
  server_now: number | null;
  per_question_seconds: number | null; // null: an untimed paper (no sheet countdown, no stopped clock)
  total_seconds: number | null;
  total_left: number | null;
  open: SolutionOpen | null;
  questions: Record<string, SolutionQuestion>;
};

// The two save refusals that are not "another device changed this paper" (pack v7 §2.6).
export const SOLUTION_SAVE_REFUSALS = new Set(["answer_locked", "solution_open"]);

const isNum = (x: any): x is number => typeof x === "number" && Number.isFinite(x);
const seconds = (x: any): x is number => isNum(x) && x >= 0;
const isRecord = (x: any) => !!x && typeof x === "object" && !Array.isArray(x);

/** An open sheet: null when none, undefined when it cannot be read safely. */
export function readOpen(o: any): SolutionOpen | null | undefined {
  if (o == null) return null;
  if (!isRecord(o) || typeof o.question_id !== "string" || !o.question_id || !isNum(o.until) || !seconds(o.paper_left)) return undefined;
  return { question_id: o.question_id, until: o.until, paper_left: o.paper_left, question_left: seconds(o.question_left) ? o.question_left : null, ends_paper: o.ends_paper === true };
}

/** Of two blocks of the same paper, the newer one (the website counts `version` up with every open and close): a read
 *  that left before an open must not close that sheet on the phone when it arrives after it. A block that no longer
 *  offers Solution (the switch turned off: its version starts again at 0) always wins. */
export function newerSolution(old: any, next: any) {
  if (isRecord(next) && next.offered !== true) return next;
  return isNum(old?.version) && isNum(next?.version) && next.version < old.version ? old : next;
}

/** The website's own rule lines for the Get Ready card (pack v7 §2.2), minutes from its numbers. */
export function solutionRules(s: SolutionState): string[] {
  const first = "Har sawaal par “Solution” button hai. Kholte hi us sawaal ka jawab pakka ho jata hai.";
  if (s.per_question_seconds == null) return [first, "Is paper mein ghadi nahi; solution bas khulta hai."];
  const total = s.total_seconds ?? s.total_left ?? 0;
  return [first, "Solution khula ho tab paper ki ghadi rukti hai. Band karte hi bacha samay wapas.",
    `Har sawaal ke solution ke liye ${Math.floor(s.per_question_seconds / 60)} minute; is paper mein solution ka kul samay ${Math.floor(total / 60)} minute.`];
}

export type ButtonLook = { kind: "on" | "dim" | "offline" | "later" | "none" | "band"; label: string };
/** The button on one question, in the website's words. null = this question has no button at all. `blocked` = another
 *  sheet or box of the player is open, or time is up. `chosenOff` = the student turned Solution off on Get Ready. */
export function buttonLook(s: SolutionState, qid: string, online: boolean, blocked: boolean, chosenOff = false): ButtonLook | null {
  const q = s.questions[qid];
  if (!q) return null;
  if (chosenOff) return { kind: "band", label: "Solution band" };
  if (!q.has) return { kind: "none", label: "Solution nahi" };
  if (q.locked || q.time_over || (s.per_question_seconds != null && (s.total_left ?? 0) <= 0)) return { kind: "later", label: "Solution result mein milega" };
  if (!online) return { kind: "offline", label: "Internet chahiye" };
  return { kind: blocked || s.open ? "dim" : "on", label: "Solution" };
}

/** The block when the website offers Solution on this paper and every part of it reads cleanly; otherwise null. */
export function readSolution(raw: any): SolutionState | null {
  if (!isRecord(raw) || raw.offered !== true || !isRecord(raw.questions)) return null;
  const questions: Record<string, SolutionQuestion> = {};
  for (const [qid, q] of Object.entries<any>(raw.questions)) {
    if (!isRecord(q) || typeof q.has !== "boolean" || typeof q.locked !== "boolean") return null;
    questions[qid] = { has: q.has, locked: q.locked, time_over: q.time_over === true, seconds_used: seconds(q.seconds_used) ? q.seconds_used : 0 };
  }
  const open = readOpen(raw.open);
  if (open === undefined || (open && !questions[open.question_id])) return null;
  const per = seconds(raw.per_question_seconds) && raw.per_question_seconds > 0 ? raw.per_question_seconds : null;
  // A timed paper always says how much Solution time is left; without it nothing safe can be shown.
  if (per != null && !seconds(raw.total_left)) return null;
  return {
    version: isNum(raw.version) ? raw.version : 0,
    server_now: isNum(raw.server_now) ? raw.server_now : null,
    per_question_seconds: per,
    total_seconds: seconds(raw.total_seconds) ? raw.total_seconds : null,
    total_left: seconds(raw.total_left) ? raw.total_left : null,
    open,
    questions,
  };
}
