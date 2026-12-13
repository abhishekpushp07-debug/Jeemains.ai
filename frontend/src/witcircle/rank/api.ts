// NEET Rank World's numbers: worked out on our server from NTA's own documents (backend/wc_rank_estimate.py).
import { call, fmt } from "@/src/rank/api";

export type NeetCategory = "UR/EWS" | "OBC" | "SC" | "ST";
export type NeetMode = "marks" | "rank" | "percentile";
/** mid, and the range (low = the better rank or the fewer marks) where the numbers give one. */
export type Span = { mid: number; low?: number; high?: number };
export type NeetYear = {
  year: number; ok: boolean; why?: string; rank?: Span; marks?: Span; percentile?: number; candidates?: number; top?: number;
  qualifies?: { ok: boolean; cutoff: number };
};
export type NeetSource = { name: string; url: string };
export type NeetQuery = { mode: NeetMode; value: number; category: NeetCategory; pwbd: boolean };
export type NeetEstimate = NeetQuery & { years: NeetYear[]; sources: NeetSource[]; note: string };

export const neetEstimate = (q: NeetQuery) => call<NeetEstimate>("/neet/estimate", q);

export const spanText = (s: Span) => s.low !== undefined && s.high !== undefined && s.low !== s.high ? `${fmt(s.low)} – ${fmt(s.high)}` : fmt(s.mid);
/** A percentile as NTA's are read: two places, four near the very top (so 99.9990 never shows as 100.00). */
export const pctText = (p: number) => (p >= 99.99 ? p.toFixed(4) : p.toFixed(2));
