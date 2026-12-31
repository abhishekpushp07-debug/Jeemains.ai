// Phase 97: typed shapes of Match rewards and group play (/api/match/v1/rooms, /gangwars, /cups, /boards). Types only.
import type { DuelProgress } from "./duels";

export type ZeroReason = "too short" | "not verified" | "daily cap" | "same rival limit" | "practice limit" | "reward hold" | "repeat clear limit" | "forfeit" | "rewards off" | "too few players";
export type Diamond = "red" | "blue" | "emerald" | "gold" | "kohinoor";
/** The server's payout (solo finish `reward`, duel / room / gang war `result.reward`, cup `reward`). Never computed on the phone. */
export type Reward = {
  paid: boolean; xp: number; coins: number; diamonds?: Partial<Record<Diamond, number>> | null; zero_reason: ZeroReason | null;
  capped?: boolean; reason?: string | null; run?: number; won?: boolean; level_before?: number; level_after?: number; level_up?: boolean;
  xp_total?: number; coins_total?: number; level_floor?: number; next_level_xp?: number; held_until?: number | string | null;
};

export type GroupKind = "room" | "gangwar";
export type Side = "A" | "B";
export type RoomSeat = {
  seat: number; you: boolean; name: string; bot: boolean; label: "practice rival" | null; side: Side | null; finished: boolean; forfeit: boolean; progress: DuelProgress | null;
};
export type RoomSeatResult = { score: number; stars: number; cleared: boolean; elapsed_ms: number | null; from: "finish" | "checkpoint" | "bot" | "forfeit" | "none" };
export type SideScore = { mean: number; cleared: number; seated: number };
export type RoomView = {
  room_id: string; kind: GroupKind; status: "lobby" | "live" | "settled" | "cancelled"; code: string | null; host_seat: 0; chapter_ids: string[]; level: number; you_seat: number | null;
  seats: RoomSeat[]; gangs: { A: { id: string; name: string }; B: { id: string; name: string } } | null; start_at: string | null; ends_at: string | null; server_now: string;
  config?: Record<string, unknown>; config_hash?: string | null;
  invites?: { name: string; status: "pending" | "joined" | "declined" }[]; // 97u: display names only
  result: null | { settled_at: string; seats: RoomSeatResult[]; places?: number[]; sides?: Record<Side, SideScore>; winner_side?: Side | null; reason?: "mean score" | "members cleared" | "tie"; reward?: Reward | null };
};
export type GangRecord = { gang_id: string; w: number; l: number; t: number };
export type Gang = { id: string; name: string; emblem?: string; kind?: string; members: number };
/** 97u: GET /gangwars/open?gang_id= (members only). */
export type OpenWar = { room_id: string; status: "open" | "starting"; gangs: { A: { id: string; name: string }; B: { id: string; name: string } }; your_side: Side; chapter_ids: string[]; level: number; seated: Record<Side, number>; you_seated: boolean; start_at: string | null };
/** 97u: GET /cups/open?size= (public lobbies with a free seat). */
export type OpenCup = { cup_id: string; size: 4 | 8 | 16; exam: string; chapter_ids: string[]; level: number; players: number; host: string; lobby_ends_ts: number; you_in: boolean };

export type CupPlayer = { seat: number; name: string; bot: boolean; label: "practice rival" | null; forfeit: boolean; you: boolean };
export type CupMatch = { a: number; b: number; duel_id: string | null; winner: number | null };
export type CupView = {
  cup_id: string; kind: "open" | "private" | "night"; status: "lobby" | "live" | "finished"; size: 4 | 8 | 16; exam: string; chapter_ids: string[]; level: number; round: number;
  champion: number | null; night_id: string | null; players: CupPlayer[]; rounds: { name: string; matches: CupMatch[] }[]; code: string | null;
  lobby_ends_ts: number | null; next_round_ts: number | null; my_duel: string | null; reward: Reward | null; prizes: Record<string, number>; server_now?: number; // epoch s (97u)
};
export type NightView = {
  night_id: string; exam: string; phase: "before" | "doors" | "live"; doors_ts: number; remind_ts: number; start_ts: number; time_label: string; doors_label: string;
  content?: { subject: string; level: number; chapter_ids: string[]; chapters: string[]; label?: string /* shown exactly as sent */ } | null; seated: boolean; seats: number; cup_id: string | null; qa?: unknown; server_now?: number; // epoch s (97u)
};
export type NightNotice = { id: string; exam: string; start_ts: number; time_label: string; night_id: string };

export type LeagueRow = { name: string; xp: number; wins: number; rank: number; you: boolean; prize?: number | null };
export type LeagueWeek = { week: string; active: number; empty: boolean; rows: LeagueRow[]; me?: LeagueRow | null; frozen_ts?: number };
/** Phase 140: Boards + Cups periods follow the Match rules; 3.0.0 opened a fresh one (older periods stay frozen). */
export type Period = { rules_version: string; start_ts: number; start_label: string };
export type LeagueView = { this_week: LeagueWeek; last_week: LeagueWeek | null; prize: number | null; claimed: boolean; period?: Period };
export type AllIndia = { exam: string; top: { rank: number; name: string; xp: number; wins: number; you: boolean }[]; me: { rank: number | null; xp: number; wins: number }; cached_s: number; period?: Period };
