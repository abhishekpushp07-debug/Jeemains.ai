// Rank API and helpers (Phase 22): our own /api/rank and /api/profile/rank-details, Indian number grouping (15,38,468).
import { RfError } from "@/src/rapid/api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
export type Who = { token?: string | null; guestId?: string | null };
export type Range = [number, number];
export type Category = "GEN" | "EWS" | "OBC-NCL" | "SC" | "ST";
export type Level = "tough" | "normal" | "easy";
export type Block = { percentile: Range; crl: Range; from_marks: boolean; source: string; summary: string; spread?: string;
  cat_rank?: { label: string; range: Range }; pwd_rank?: { label: string; range: Range } };
export type Estimate = { exam: "jee"; result: Block; levels: { level: Level; percentile: Range; crl: Range }[]; candidates: number; notes: string[] };
export type ChartRow = { pct: number; rank: number; marks: number };

export const CATEGORY_LABEL: Record<Category, string> = { GEN: "General", EWS: "EWS", "OBC-NCL": "OBC-NCL", SC: "SC", ST: "ST" };
export const CATEGORIES: Category[] = ["GEN", "EWS", "OBC-NCL", "SC", "ST"];
export const LEVEL: Record<Level, { label: string }> = { tough: { label: "Tough" }, normal: { label: "Normal" }, easy: { label: "Easy" } };

export function fmt(n: number): string {
  const s = String(Math.trunc(n));
  if (s.length <= 3) return s;
  let head = s.slice(0, -3);
  const tail = s.slice(-3), parts: string[] = [];
  while (head.length > 2) { parts.unshift(head.slice(-2)); head = head.slice(0, -2); }
  return [...(head ? [head] : []), ...parts, tail].join(",");
}
export const fmtRange = (r: Range) => (r[0] === r[1] ? fmt(r[0]) : `${fmt(r[0])} – ${fmt(r[1])}`);
export const fmtPct = (r: Range) => (r[0] === r[1] ? r[0].toFixed(2) : `${r[0].toFixed(2)} – ${r[1].toFixed(2)}`);

export async function rk<T>(path: string, who: Who, init?: { method?: "GET" | "POST" | "PUT"; body?: object }): Promise<T> {
  const res = await fetch(`${BASE}/api${path}`, {
    method: init?.method ?? "GET",
    headers: { Accept: "application/json", ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...(who.token ? { Authorization: `Bearer ${who.token}` } : {}), ...(who.guestId ? { "X-Guest-Id": who.guestId } : {}) },
    body: init?.body ? JSON.stringify(init.body) : undefined,
  }).catch(() => null);
  if (!res) throw new RfError("Internet nahi mil raha. Thodi der mein phir try karo.", 0);
  const json = await res.json().catch(() => null);
  if (!res.ok) {
    const d = json?.detail;
    throw new RfError(typeof d === "string" ? d : Array.isArray(d) && d[0]?.msg ? String(d[0].msg).replace(/^Value error, /, "") : "Kuch gadbad hui. Phir try karo.", res.status);
  }
  return json as T;
}
