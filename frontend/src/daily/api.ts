// All India Rapid (Phase 19; the old app's daily.ts): the same 45 cards for every student of an exam each IST day, one try.
import { useEffect, useMemo, useState, useSyncExternalStore } from "react";

import { Crown } from "@/src/cup/api";
import { Reward } from "@/src/rapid/api";
import { storage } from "@/src/utils/storage";

export const DAILY_CARDS = 45;
export type DailyRow = { rank: number; name: string; pid?: string | null; avatar?: number | string | null; frame?: string | null; level: number; crown?: Crown; correct: number; ms: number; you: boolean };
export type DailyYou = { status: "new" | "playing" | "done"; i?: number; correct?: number; ms?: number; rank?: number | null };
export type DailyStatus = { exam: string; day: string; total: number; seconds: number; ends_in: number; ready: boolean; players: number; top: DailyRow[]; yesterday: DailyRow[]; you: DailyYou };
export type DailyBoard = { exam: string; day: string; total: number; players: number; items: DailyRow[]; you: DailyYou };
export type DailyResult = { misses?: number; correct: number; total: number; ms: number; rank: number | null; players: number; reward?: Reward | null; day: string; exam: string };
export type DailyCard = { i: number; subject: string; chapter: string; topic: string; prompt: string; options: string[]; formula: string };
export type DailyTurn = { status: "playing" | "done"; i?: number; total?: number; seconds?: number; correct?: number; card?: DailyCard; show_in_ms?: number; left_ms?: number;
  outcome?: "correct" | "incorrect" | "timed_out" | "skipped"; answer?: number; explain?: string; formula?: string; result?: DailyResult };
export type DailyMiss = DailyCard & { outcome: "incorrect" | "timed_out" | "skipped"; choice: number | null; answer: number; explain: string };
export type DailyMisses = { day: string; total: number; correct: number; items: DailyMiss[]; sealed: number };

export const trio = (exam: string) => (exam === "NEET" ? "PCB" : "PCM");
export const secs = (ms: number) => `${(ms / 1000).toFixed(1)} s`;
export const hms = (s: number) => [Math.floor(s / 3600), Math.floor((s % 3600) / 60), Math.floor(s % 60)].map((n) => String(n).padStart(2, "0")).join(":");
export const grouped = (n: number) => n.toLocaleString("en-IN");

/** Seconds left in today's round (midnight IST), ticking every second from the server's answer. */
export function useEndsIn(endsIn?: number) {
  const base = useMemo(() => ({ at: Date.now(), left: endsIn ?? 0 }), [endsIn]);
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const iv = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(iv); }, []);
  return Math.max(0, Math.round(base.left - (now - base.at) / 1000));
}

// The look of the All India card: five scenes. World Cup for everyone; the pick is kept on this phone only (REQ-430).
export const DAILY_STYLES = [
  { id: 1, name: "Space Race", line: "A rocket blasts out of the fire and into the stars" },
  { id: 2, name: "World Cup", line: "The golden cup blazing over your battleground" },
  { id: 3, name: "Lion Clash", line: "Two lions leap and crash in a white-hot burst" },
  { id: 4, name: "Cavalry Race", line: "Three riders race along the burning ridge" },
  { id: 5, name: "Bullseye", line: "One arrow across the fire, dead centre: +10" },
] as const;
export type DailyLook = 1 | 2 | 3 | 4 | 5;
const KEY = "witcards.dailyStyle";
let look: DailyLook = 2;
const subs = new Set<() => void>();
void storage.getItem<number | null>(KEY, null).then((v) => { const n = Number(v); if (n >= 1 && n <= 5) { look = n as DailyLook; subs.forEach((f) => f()); } }).catch(() => {});
export function setDailyLook(n: DailyLook) { look = n; subs.forEach((f) => f()); void storage.setItem(KEY, n); }
export const useDailyLook = () => useSyncExternalStore((f) => { subs.add(f); return () => { subs.delete(f); }; }, () => look, () => look);

/** The share text (REQ-440): always Wit Cards. */
export function shareText(r: DailyResult, code?: string | null) {
  const t = trio(r.exam);
  return `🔥 ${r.rank ? `I'm #${grouped(r.rank)} in India` : "I finished"} in today's Wit Cards All India Rapid Fire!\n`
    + `${r.correct}/${r.total} cards right in ${secs(r.ms)} · ${grouped(r.players)} player${r.players === 1 ? "" : "s"} today.\n`
    + `Same ${r.total} ${t} cards for every ${r.exam} student. Can you beat me?${code ? `\nMy Wit Cards Friend Code: ${code}` : ""}`;
}
