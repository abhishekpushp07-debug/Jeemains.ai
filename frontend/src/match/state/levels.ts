// Phase 94a (REQ-9411): Match's remembered level per chapter (1-100). The ONE module that reads and writes it.
// Kept on this phone under `match.levels.v1` ({ [chapter_id]: { level, at } }, `at` = when it last changed, ms).
// Server sync seam (later phases): a sync adapter registered with `setLevelSync` is pushed every change and pulled by
// `syncLevels()`, which merges both sides, the newer entry per chapter winning (guest levels merge into the account).
import { useEffect, useSyncExternalStore } from "react";

import { storage } from "@/src/utils/storage";

export const LEVELS_KEY = "match.levels.v1";
export const LEVEL_MIN = 1;
export const LEVEL_MAX = 100;
export type LevelEntry = { level: number; at: number };
export type Levels = Record<string, LevelEntry>;
export type LevelSync = { pull: () => Promise<Levels | null>; push: (changed: Levels) => Promise<void> };

export const clampLevel = (n: number) => Math.min(LEVEL_MAX, Math.max(LEVEL_MIN, Math.round(Number.isFinite(n) ? n : LEVEL_MIN)));

let cache: Levels = {};
let ready = false;
let loading: Promise<Levels> | null = null;
let snap = { levels: cache, ready };
let sync: LevelSync | null = null;
const subs = new Set<() => void>();
const emit = () => { snap = { levels: cache, ready }; subs.forEach((f) => f()); };
const save = () => storage.setItem(LEVELS_KEY, JSON.stringify(cache));

/** A stored value, read defensively: a bare number (older shape) or { level, at }; anything else is dropped. */
function parse(raw: unknown): Levels {
  try {
    const o = typeof raw === "string" && raw ? (JSON.parse(raw) as Record<string, unknown>) : {};
    const out: Levels = {};
    for (const [id, v] of Object.entries(o ?? {})) {
      const e = v as Partial<LevelEntry> | number;
      const level = typeof e === "number" ? e : e?.level;
      if (typeof level === "number" && Number.isFinite(level)) out[id] = { level: clampLevel(level), at: typeof e === "object" && typeof e.at === "number" ? e.at : 0 };
    }
    return out;
  } catch {
    return {};
  }
}

export function loadLevels(): Promise<Levels> {
  if (ready) return Promise.resolve(cache);
  loading ??= storage.getItem(LEVELS_KEY, "").then((raw) => {
    cache = { ...parse(raw), ...cache }; // a set() made before the first read wins
    ready = true;
    emit();
    return cache;
  });
  return loading;
}

/** The remembered level of a chapter, or null when it is new. */
export async function getLevel(chapterId: string): Promise<number | null> {
  return (await loadLevels())[chapterId]?.level ?? null;
}

export async function setLevel(chapterId: string, level: number): Promise<void> {
  await loadLevels();
  const entry = { level: clampLevel(level), at: Date.now() };
  cache = { ...cache, [chapterId]: entry };
  emit();
  await save();
  if (sync) void sync.push({ [chapterId]: entry }).catch(() => {});
}

/** The server sync seam: register an adapter (null removes it). */
export function setLevelSync(s: LevelSync | null) {
  sync = s;
}

/** Pull the server's levels and push ours: per chapter the newer entry wins on both sides. Offline: a no-op. */
export async function syncLevels(): Promise<void> {
  if (!sync) return;
  const remote = await sync.pull().catch(() => null);
  if (!remote) return;
  await loadLevels();
  const merged: Levels = { ...cache }, up: Levels = {};
  for (const [id, r] of Object.entries(remote)) if (!merged[id] || r.at > merged[id].at) merged[id] = { level: clampLevel(r.level), at: r.at };
  for (const [id, l] of Object.entries(cache)) if (!remote[id] || l.at > remote[id].at) up[id] = l;
  cache = merged;
  emit();
  await save();
  if (Object.keys(up).length) await sync.push(up).catch(() => {});
}

const subscribe = (f: () => void) => { subs.add(f); return () => { subs.delete(f); }; };
const read = () => snap;

/** Every remembered level (re-renders when one changes); `ready` once the phone's copy has been read. */
export function useLevels() {
  useEffect(() => { void loadLevels(); }, []);
  return useSyncExternalStore(subscribe, read, read);
}

/** Phase 94b (REQ-9432): the next level after a scored game, clamped 1..the chapter's content ceiling. Cleared with
 *  >= 4 lives left +5, cleared +3, out of lives with >= half the sets done +0, otherwise -3. */
export function nextLevel(level: number, r: { cleared: boolean; livesLeft: number; done: number; total: number }, ceiling: number): number {
  const d = r.cleared ? (r.livesLeft >= 4 ? 5 : 3) : r.total > 0 && r.done / r.total >= 0.5 ? 0 : -3;
  return Math.min(Math.max(LEVEL_MIN, ceiling || LEVEL_MAX), Math.max(LEVEL_MIN, clampLevel(level + d)));
}
