import type { Reward } from "./group";

// Phase 96a: typed shapes of the Match duel API (/api/match/v1/duels/*) for the 96b UI. Types only - nothing user-visible.
export type DuelStatus = "waiting" | "live" | "settled" | "expired" | "cancelled";
export type DuelProgress = { score: number; tiles_left: number | null; lives: number; moves: number; elapsed_ms: number };
export type SeatResult = { score: number; stars: number; cleared: boolean; elapsed_ms: number | null; from: "finish" | "checkpoint" | "forfeit" | "bot" | "none" };
export type VerifiedRound = { score: number; stars: number; cleared: boolean; over: "cleared" | "lives" | "full" | null; elapsed_ms: number; lives_left: number; moves: number; entries: number; ms_total: number };
export type DuelSeat = {
  seat: 0 | 1; you: boolean; name: string; bot: boolean; label: "practice rival" | null; finished: boolean; forfeit: boolean; progress: DuelProgress | null;
  checkpoint?: VerifiedRound | null; finish?: VerifiedRound | null; // your own seat only
};
export type DuelView = {
  duel_id: string; kind: "quick" | "invite" | "rematch" | "cup"; cup_id?: string; status: DuelStatus; chapter_ids: string[]; level: number; you_seat: 0 | 1 | null; seats: DuelSeat[];
  code: string | null; code_expires_at: string | null; start_at: string | null; ends_at: string | null; server_now: string; config_hash: string | null;
  config?: Record<string, unknown>; // the RoundConfig both seats play (players only) - pass it unchanged in every log
  result: { winner_seat: 0 | 1 | null; reason: "forfeit" | "cleared" | "score" | "stars" | "elapsed_ms" | "tie"; settled_at: string; seats: SeatResult[]; reward?: Reward | null } | null; // reward: your own (phase 97)
  rematch_id: string | null; watchers?: number;
};
export type DuelInvite = { inbox_id: string; kind?: "duel" | "room" | "gangwar"; duel_id: string | null; room_id?: string; gangs?: { A: { id: string; name: string }; B: { id: string; name: string } }; code?: string; from_name: string; chapter_ids: string[]; created_at: string; expires_at: string; status: "pending"; rematch_of?: string };
// WebSocket /api/match/v1/duels/{id}/ws: send {"token": "..."} | {"guest": "..."} (+ "watch": true to spectate) first, then "p" every <= 20 s.
export type DuelWsMessage = { t: "view"; duel: DuelView };
export const DUEL_WS = { pingEveryMs: 20000, closeAuth: 4401, closeNotFound: 4404, progressMinMs: 530, progressSlowMs: 1000, checkpointEveryMs: 5000, checkpointMinMs: 2000 } as const;
/** GET /duels/{id}/h2h: the caller's settled record vs the OTHER seat of this duel (a separate record vs the practice rival). 409 no_opponent while waiting. */
export type DuelH2H = { opponent: { name: string; bot: boolean; label: "practice rival" | null }; vs_practice_rival: boolean; wins: number; losses: number; ties: number; played: number };
/** POST /duels/quick-match body: rival=true never pairs with a human; the practice rival joins at once (201, already live). */
export type QuickIn = { chapter_ids: string[]; level: number; rival?: boolean };
/** The server stamps start_at = join + COUNTDOWN_LEAD_S; a move logged before start_at is bad_timer. */
export const COUNTDOWN_LEAD_S = 3;
