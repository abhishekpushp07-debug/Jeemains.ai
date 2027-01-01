// Phase 144 (REQ-14404..14409): player Report + Block. One small store of my blocked players (pid set), the API calls,
// and `shownName` so a blocked player reads "Blocked player" everywhere the blocker sees them.
import { useEffect, useSyncExternalStore } from "react";

import { useWho } from "@/src/duel/api";
import type { Who } from "@/src/rapid/api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
export const REASONS = ["Abusive name", "Cheating", "Spam", "Other"] as const;
export type Reason = (typeof REASONS)[number];
export type BlockedRow = { pid: string; name: string; avatar?: string | null };
export const BLOCKED_NAME = "Blocked player";

export class ModError extends Error { constructor(message: string, public status: number) { super(message); } }

export async function mod<T>(path: string, who: Who, init?: { method?: "GET" | "POST" | "DELETE"; body?: object }): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 15000);
  try {
    const res = await fetch(`${BASE}/api/moderation${path}`, {
      method: init?.method ?? "GET", signal: ctrl.signal,
      headers: { Accept: "application/json", ...(init?.body ? { "Content-Type": "application/json" } : {}),
        ...(who.token ? { Authorization: `Bearer ${who.token}` } : {}), ...(who.guestId ? { "X-Guest-Id": who.guestId } : {}) },
      body: init?.body ? JSON.stringify(init.body) : undefined,
    });
    const json = await res.json().catch(() => null);
    if (!res.ok) throw new ModError(typeof json?.detail === "string" ? json.detail : "Something went wrong. Please try again.", res.status);
    return json as T;
  } catch (e) {
    if (e instanceof ModError) throw e;
    throw new ModError("No internet. Please try again.", 0);
  } finally { clearTimeout(timer); }
}

// --- my blocked players: one shared list, loaded once per sign-in ---
let rows: BlockedRow[] = [];
let pids = new Set<string>();
let loadedFor: string | null = null;
const subs = new Set<() => void>();
const emit = () => { pids = new Set(rows.map((r) => r.pid)); subs.forEach((f) => f()); };
const subscribe = (f: () => void) => { subs.add(f); return () => { subs.delete(f); }; };

export async function loadBlocked(who: Who, force = false): Promise<BlockedRow[]> {
  if (!who.token) { rows = []; loadedFor = null; emit(); return rows; }
  if (!force && loadedFor === who.token) return rows;
  const r = await mod<{ blocked: BlockedRow[] }>("/blocks", who);
  rows = r.blocked; loadedFor = who.token; emit();
  return rows;
}

export function useBlocked(): { pids: Set<string>; rows: BlockedRow[] } {
  const who = useWho();
  const set = useSyncExternalStore(subscribe, () => pids, () => pids);
  useEffect(() => { void loadBlocked(who).catch(() => undefined); }, [who.token]); // eslint-disable-line react-hooks/exhaustive-deps
  return { pids: set, rows };
}

/** the name the viewer sees: "Blocked player" for someone they blocked */
export const shownName = (blocked: Set<string>, pid: string | null | undefined, name: string) => (pid && blocked.has(pid) ? BLOCKED_NAME : name);

export async function blockPlayer(who: Who, p: BlockedRow) {
  await mod("/block", who, { method: "POST", body: { pid: p.pid } });
  rows = [{ pid: p.pid, name: p.name, avatar: p.avatar }, ...rows.filter((r) => r.pid !== p.pid)]; emit();
}

export async function unblockPlayer(who: Who, pid: string) {
  await mod(`/block/${pid}`, who, { method: "DELETE" });
  rows = rows.filter((r) => r.pid !== pid); emit();
}

export const reportPlayer = (who: Who, pid: string, reason: Reason, note: string) =>
  mod<{ ok: boolean; message: string }>("/report", who, { method: "POST", body: { pid, reason, ...(note.trim() ? { note: note.trim().slice(0, 200) } : {}) } });
