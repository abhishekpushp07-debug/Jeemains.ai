// Phase 50 (REQ-1170..1175): NEET on the Rank tab. Every number is a row of the MCC 2025 dataset on our server
// (/api/rank/neet/...); the medical college pages read the same rows, so a closing rank is the same number in both.
// The student's NEET AIR + category (+ PwD) is saved once here and read by Rank's NEET tools and every college's
// "Your chance" card.
import { useEffect, useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import { call } from "./api";

export type NeetRound = { key: string; label: string; source: string };
export type NeetInst = { id: string; name: string; state: string | null; courses: string[] };
export type NeetMeta = { year: number; version: string; rounds: NeetRound[]; categories: string[]; quotas: string[]; institutes: NeetInst[]; notes: string[] };
export type NeetCell = { close: number; seats: number; page: number };
export type NeetRow = { category: string; cells: Record<string, NeetCell> };
export type NeetQuota = { quota: string; rows: NeetRow[] };
export type NeetCutoff = { institute: { id: string; name: string; full?: string; state: string | null }; course: string; year: number; rounds: NeetRound[]; quotas: NeetQuota[];
  state_quota?: { text: string; state: string | null; url: string | null } | null; notes?: string[] };
export type NeetWorldItem = { id: string; name: string; state: string | null; category: string; cells: Record<string, number>; first_in: string; close: number };
export type NeetWorld = { rank: number; category: string; pwd: boolean; course: string; year: number; rounds: NeetRound[]; groups: { quota: string; total: number; items: NeetWorldItem[] }[];
  state_quota: string; notes: string[] };

let meta: Promise<NeetMeta> | null = null;
export const neetMeta = () => (meta ??= call<NeetMeta>("/neet/meta").catch((e) => { meta = null; throw e; }));
export const neetCutoff = (b: { id: string; course: string }) => call<NeetCutoff>(`/neet/cutoff?id=${encodeURIComponent(b.id)}&course=${b.course}`);
export const neetWorld = (b: { rank: number; category: string; pwd: boolean; course: string }) => call<NeetWorld>("/neet/world", b);

/** The same words on the college tab and in Rank (the server's template file has the college side). */
export const CAT_LABEL: Record<string, string> = { Open: "General", EWS: "EWS", OBC: "OBC", SC: "SC", ST: "ST" };
export const catLabel = (c: string) => (c.endsWith("-PwD") ? `${CAT_LABEL[c.slice(0, -4)] ?? c.slice(0, -4)} PwD` : CAT_LABEL[c] ?? c);
export const fmtRank = (n: number) => n.toLocaleString("en-IN");

// ---- the saved NEET rank ----
export type NeetProfile = { rank: string; category: string; pwd: boolean; course: string; state?: string }; // Phase 112: state = the State quota picker
const BLANK: NeetProfile = { rank: "", category: "Open", pwd: false, course: "MBBS", state: "" };
const KEY = "rank.neet.v1";
let store: NeetProfile = BLANK;
let loading: Promise<void> | null = null;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((l) => l());
const load = () => (loading ??= storage.getItem<string | null>(KEY, null).then((raw) => {
  if (raw) try { store = { ...BLANK, ...JSON.parse(raw) }; emit(); } catch { /* keep blank */ }
}));
export function setNeetProfile(p: Partial<NeetProfile>) {
  store = { ...store, ...p };
  void storage.setItem(KEY, JSON.stringify(store));
  emit();
}
export function useNeetProfile(): [NeetProfile, (p: Partial<NeetProfile>) => void] {
  useEffect(() => { void load(); }, []);
  const p = useSyncExternalStore((l) => { listeners.add(l); return () => { listeners.delete(l); }; }, () => store);
  return [p, setNeetProfile];
}
/** The saved rank as a number, or null (nothing saved / not a whole number). */
export const savedRank = (p: NeetProfile) => (/^\d{1,7}$/.test(p.rank.trim()) && Number(p.rank) >= 1 ? Number(p.rank) : null);

// ---- the deep link: a medical college's closing-rank row -> Rank -> NEET Cut off, preselected ----
export type NeetFocus = { id: string; quota: string; category: string; at: number };
export const neetLink = (x: { id: string; quota: string; category: string }) =>
  `/rank?tool=cutoff&exam=neet&college=${encodeURIComponent(x.id)}&quota=${encodeURIComponent(x.quota)}&category=${encodeURIComponent(x.category)}&at=${Date.now()}` as const;

// ---- Your chance: the student's AIR against a closing rank (the server's template file sets the bands) ----
export type Chance = "safe" | "close" | "reach" | "tough";
export function chanceOf(rank: number, close: number, bands: { safe: number; close: number; reach: number }): Chance {
  if (rank <= close * bands.safe) return "safe";
  if (rank <= close * bands.close) return "close";
  if (rank <= close * bands.reach) return "reach";
  return "tough";
}
