// Saved college-branches (JEE Main) for the shortlist, kept on the phone so they open instantly and offline. Added from a
// COLLEGE WORLD card ("Add to Compare") or a CUT OFF row. Other exams come later (REQ-726).
import { useEffect, useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import { CompareItem, fmt, JeeTargetRow, Seat, Tag } from "./api";

/** `jee` = how the server finds a JEE seat added from a college's branch list (a predictor card carries the full `seat`). */
export type Saved = { id: string; exam: "jee"; title: string; sub: string; line: string; tag: Tag | null; seat?: Seat;
  jee?: { prog: number; quota: string; gender: "N" | "F"; path: string } };

const KEY = "witcards.rank.shortlist.v1";
let items: Saved[] = [];
let loaded = false;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(f => f());
const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
const read = () => items;

async function load() {
  loaded = true;
  const raw = await storage.getItem<string | null>(KEY, null);
  try {
    const got = raw ? JSON.parse(raw) : [];
    if (Array.isArray(got)) items = [...items, ...got.filter((g: Saved) => !items.some(i => i.id === g.id))];
  } catch { /* start empty */ }
  emit();
}

export function useShortlist() {
  useEffect(() => { if (!loaded) load(); }, []);
  return useSyncExternalStore(subscribe, read, read);
}

export function toggleSaved(s: Saved) {
  items = items.some(i => i.id === s.id) ? items.filter(i => i.id !== s.id) : [s, ...items].slice(0, 50);
  emit();
  storage.setItem(KEY, JSON.stringify(items));
}

export const jeeSaved = (s: Seat): Saved => ({
  id: `jee-${s.prog}`, exam: "jee", title: s.college, sub: `${s.branch}${s.degree ? ` (${s.degree})` : ""}`,
  line: `Closing ${fmt(s.close)} ${s.rank_type} · ${s.round} · ${s.path}`, tag: s.tag ?? null, seat: s,
});

/** What the server needs to find a saved seat again (compare and the saved-list PDF). */
export function toCompareItem(s: Saved): CompareItem {
  const j = s.seat ?? s.jee;
  return { exam: "jee", id: s.id, prog: j?.prog, quota: j?.quota, gender: j?.gender, path: j?.path };
}

/** Body of POST /api/rank/pdf/saved: every saved college, their chance tags, and which ones go side by side. */
export const savedPdfBody = (list: Saved[], pick: string[] = []) => ({
  items: list.map(toCompareItem), tags: list.map(s => s.tag), pick: pick.map(id => list.findIndex(s => s.id === id)).filter(i => i >= 0),
});

/** A branch from a college's list in College compare (Phase 29). */
export const jeeRowSaved = (college: string, r: JeeTargetRow): Saved => ({
  id: `jee-${r.prog}`, exam: "jee", title: college, sub: `${r.branch}${r.degree ? ` (${r.degree})` : ""}`,
  line: `Closing ${fmt(r.final.close)} ${r.rank_type} · ${r.final.label} · ${r.path}`, tag: null,
  jee: { prog: r.prog, quota: r.quota, gender: r.gender, path: r.path },
});
