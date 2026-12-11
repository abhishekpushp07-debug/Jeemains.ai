// Phase 18 types and helpers: Knockout Cups, Cup Night, crowns and Cheer Squads (the old app's cups/squads rules).
import { Exam } from "@/src/rapid/api";

export type Crown = { won: number; real: number } | null;
export type CupPlayer = { pid: string | null; name: string; avatar: number | string | null; frame?: string | null; entry?: string | null; level: number; crown: Crown; bot: boolean; you: boolean; out: boolean };
export type CupMatch = { a: number | null; b: number | null; winner: number | null; score: number[] | null; duel_id: string | null; live: boolean; starts_in: number; mine: boolean };
export type Cup = {
  id: string; kind: "open" | "private"; status: "open" | "live" | "finished" | "expired" | "cancelled"; label: string; exam: Exam; size: number; cards: number; code: string;
  spectators: number; max_spectators: number; spectating: boolean; round: number; is_host: boolean; joined: boolean; invited: boolean; expires_in: number; can_start: boolean;
  players: CupPlayer[]; rounds: { name: string; matches: CupMatch[] }[]; my_duel: string | null; champion: number | null; prize: number; gems_won: Record<string, number>;
  invited_players: { pid: string; name: string; level: number; crown: Crown; joined: boolean }[]; first_title: boolean; title_no: number; my_crown: Crown;
  real_players: number; night: string | null; night_no: number | null;
};
export type CupItem = { id: string; label: string; size: number; status: string; kind: string; players: number; won: boolean; champion: string | null; prize: number; night: boolean };
export type CupInvite = { id: string; label: string; size: number; players: number; host: string | null; expires_in: number };
export type Night = {
  day: string; exam: Exam; now: number; start_ts: number; doors_ts: number; next_ts: number; phase: "soon" | "doors" | "live"; status: "open" | "seating" | "seated";
  time_label: string; doors_label: string; joined: boolean; missed: boolean; count: number; friends: { pid: string; name: string; level: number; crown: Crown }[];
  my_cup: string | null; cups: { id: string; no: number; size: number; status: string; code: string; mine: boolean; real_players: number; round: string | null;
    champion: { name: string; bot: boolean; you: boolean; crown: Crown } | null }[]; cups_total: number; label: string; cards: number; seats: number;
};
export type SquadInfo = { id: string; level: number; title: string };
export type Squad = SquadInfo & { body: string; wins: number; gems: Record<string, number> | null; unlocked: boolean; bought: boolean; need: number };
export type Squads = { items: Squad[]; equipped: string; squad: SquadInfo; cups_won: number; cups_real: number; diamonds: Record<string, number> };
export type Cabinet = { crown: Crown; cups_won: number; cups_real: number; cups_played: number; win_rate: number; squad: SquadInfo;
  titles: { id: string; label: string; size: number; night: boolean; title_no: number; real_players: number; finished_ts: number }[] };

export const CUP_SIZES = [4, 8, 16] as const;
export const SIZE_PATH: Record<number, string> = { 4: "Semis → Final", 8: "Quarters → Semis → Final", 16: "Round of 16 → Final" };
export const gemLine = (g: Record<string, number>) => Object.entries(g).filter(([, n]) => n > 0).map(([c, n]) => `${n} ${c[0].toUpperCase()}${c.slice(1)}`).join(" · ");
/** "1:05:12" / "4:09" for countdowns. */
export function countdown(s: number): string {
  const t = Math.max(0, Math.floor(s)), h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), x = t % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}` : `${m}:${String(x).padStart(2, "0")}`;
}
export const cupWatchText = (c: Cup) => `Watch my Rapid Fire Knockout Cup live on Wit Cards!\n${c.size} players · ${c.label}\nWatch code: ${c.code}\nWit Cards → Arena → Knockout Cup → Watch with a code.`;
export const cupJoinText = (c: Cup) => `Join my Rapid Fire Knockout Cup on Wit Cards!\n${c.size} players · ${c.label} · ${c.cards} cards a match\nOpen Wit Cards → Arena → Knockout Cup and press Join before the timer runs out.`;
