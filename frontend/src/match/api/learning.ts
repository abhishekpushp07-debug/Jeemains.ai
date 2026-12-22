// Phase 98a: typed shapes of Match learning (/api/match/v1/learning/*, session start `revise`). Types only - nothing user-visible.

/** GET /learning/due?chapter_ids=a,b - the caller's revision queue for those chapters (IST days, server day clock). */
export type DueSet = { set_id: string; anchor: string; box: 1 | 2 | 3 | 4 | 5; due_day: string };
export type DueResponse = { due_count: number; due_sets: DueSet[]; next_due_day: string | null; today: string };
/** Leitner boxes: box n is due this many IST days after it was set (box 1 = the next day). A clean clear out of box 5 graduates. */
export const LEITNER_DAYS = [1, 3, 7, 16, 35] as const;
export const REVISE_COPY = { due: (n: number) => `Revise · ${n} ${n === 1 ? "set" : "sets"} due`, none: "Nothing to revise — nice!" } as const;

/** POST /sessions body addition (rules_version "2.0.0" only): due sets first, oldest due first, topped up from the normal window.
 *  The response adds `revise` and `revise_set_ids`; config.revise === true is pinned - send the config back unchanged. 409 nothing_due. */
export type ReviseStart = { chapter_id?: string; chapter_ids?: string[]; level: number; rules_version: "2.0.0"; revise: true };
export type ReviseStartExtra = { revise: boolean; revise_set_ids: string[] };

/** POST /learning/report -> 201. One per player per tile (409 already_reported), 20 per IST day (429 report_limit). */
export type ReportReason = "wrong_fact" | "wrong_match" | "typo_symbol" | "unclear" | "other";
export const REPORT_REASONS: { id: ReportReason; label: string }[] = [
  { id: "wrong_fact", label: "Wrong fact" }, { id: "wrong_match", label: "Matched to the wrong formula" }, { id: "typo_symbol", label: "Typo or symbol problem" },
  { id: "unclear", label: "Unclear" }, { id: "other", label: "Other" },
];
/** Name the tile by fact_id (a fact tile) or anchor: true (the set's anchor); tile_id is an alias that takes a fact id or "anchor". */
export type ReportIn = { set_id: string; fact_id?: string; anchor?: true; tile_id?: string; reason: ReportReason; note?: string /* <= 200 chars */ };
export type ReportOk = { report_id: string; status: "received"; message: "Thanks — we'll check this tile." };
export type LearningError =
  | { code: "already_reported"; message: "You already reported this tile" }
  | { code: "report_limit"; message: "Report limit reached for today" }
  | { code: "unknown_tile" | "tile_required" | "chapter_required" | "not_available" | "unauthorized" | "nothing_due"; message: string };
export const REPORT_NOTE_MAX = 200;
