// Phase 96b: the Match duel client (/api/match/v1/duels/*, tag match-v1-duels) + the live view hook.
// Live view: a WebSocket (first frame {"token"} | {"guest"} (+ watch), "p" every 20 s, {"t":"view"} pushes), with a
// GET poll every 1.5 s whenever the socket is down. A practice rival's progress is computed by the server on read, so
// a bot duel also polls. The server's clock comes with every view (server_now), so countdowns never use the phone's.
import { useCallback, useEffect, useRef, useState } from "react";

import { DUEL_WS, type DuelH2H, type DuelInvite, type DuelView, type QuickIn } from "@/src/match/api/duels";
import type { RoundLog } from "@/src/match/engine";
import { storage } from "@/src/utils/storage";
import { call, who2h, type Who } from "./api";

const ROOT_URL = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api`;
const D = `${ROOT_URL}/match/v1/duels`;
export class DuelError extends Error { constructor(public status: number, public code: string, msg: string) { super(msg); } }

export async function req<T>(path: string, w: Who, body?: object, base = D): Promise<T> {
  const r = await call(`${base}${path}`, { method: body ? "POST" : "GET", headers: { Accept: "application/json", ...(body ? { "Content-Type": "application/json" } : {}), ...who2h(w) }, ...(body ? { body: JSON.stringify(body) } : {}) }, 10000);
  const j = await r.json().catch(() => null);
  if (!r.ok) throw new DuelError(r.status, j?.error?.code ?? "error", j?.error?.message ?? "");
  return j as T;
}

export type Friend = { pid: string; name: string; level: number; online: boolean };
export type LiveDuel = { duel_id: string; chapter_ids: string[]; level: number; players: string[]; watchers: number };

export const duels = {
  quick: (w: Who, chapter_ids: string[], level: number, rival = false) => req<DuelView>("/quick-match", w, { chapter_ids, level, ...(rival ? { rival: true } : {}) } satisfies QuickIn), // rival: the practice rival at once
  invite: (w: Who, chapter_ids: string[], level: number, friend_pid?: string) => req<DuelView>("/invite", w, { chapter_ids, level, ...(friend_pid ? { friend_pid } : {}) }),
  inbox: (w: Who) => req<{ invites: DuelInvite[] }>("/inbox", w),
  join: (w: Who, code: string) => req<DuelView>("/join", w, { code }),
  live: (w: Who) => req<{ duels: LiveDuel[] }>("/live", w),
  h2h: (w: Who, id: string) => req<DuelH2H>(`/${id}/h2h`, w), // vs the other seat of this duel, resolved by the server
  get: (w: Who, id: string) => req<DuelView>(`/${id}`, w),
  watch: (w: Who, id: string) => req<DuelView>(`/${id}/watch`, w),
  progress: (w: Who, id: string, p: { score: number; tiles_left: number; lives: number; moves: number; elapsed_ms: number }) => req<unknown>(`/${id}/progress`, w, p),
  checkpoint: (w: Who, id: string, log: RoundLog) => req<unknown>(`/${id}/checkpoint`, w, { log }),
  finish: (w: Who, id: string, log: RoundLog) => req<DuelView>(`/${id}/finish`, w, { log }),
  forfeit: (w: Who, id: string) => req<DuelView>(`/${id}/forfeit`, w, {}),
  rematch: (w: Who, id: string) => req<DuelView>(`/${id}/rematch`, w, {}),
  friends: (w: Who) => req<{ items: Friend[] }>("/friends", w, undefined, `${ROOT_URL}/rf`), // the one shared friends list (Rapid Fire's)
};

/** Polite copy for the server's error codes. */
export function duelMessage(e: unknown): string {
  const code = e instanceof DuelError ? e.code : "offline";
  return ({
    cannot_invite: "You can't invite this player right now.", bad_code: "That code has expired or doesn't exist.", too_late: "Too late: this duel has already started or ended.",
    taken: "Someone else already joined this duel.", own_duel: "That's your own code. Send it to a friend.", not_available: "Match duels aren't open yet.",
    watch_full: "This duel already has the most watchers. Try again in a bit.", not_found: "That duel is gone.", not_live: "This duel isn't live any more.",
    unauthorized: "Sign in again to play duels.", offline: "You're offline. Check your connection and try again.",
  } as Record<string, string>)[code] ?? "Something went wrong. Please try again.";
}
let unavailable = false; // set once the server says duels are closed (flag off): the entries hide
export const duelsUnavailable = () => unavailable;
export const noteUnavailable = (e: unknown) => { if (e instanceof DuelError && e.code === "not_available") unavailable = true; return unavailable; };

/** The duel, live: WS pushes + polling fallback; serverNow() is the server's clock in ms. */
export function useDuelView(id: string | null, who: Who, watch = false) {
  const [d, setD] = useState<DuelView | null>(null);
  const [link, setLink] = useState<"live" | "poll">("poll");
  const [err, setErr] = useState<unknown>(null);
  const offset = useRef(0);
  const whoRef = useRef(who); whoRef.current = who;
  const botRef = useRef(false);
  const apply = useCallback((v: DuelView) => {
    const t = Date.parse(v.server_now); if (Number.isFinite(t)) offset.current = t - Date.now();
    botRef.current = v.seats.some((s) => s.bot) && v.status === "live";
    setD((old) => (old && old.status === "settled" && v.status !== "settled" ? old : { ...v, config: v.config ?? old?.config }));
  }, []);
  const ready = !!(who.token || who.guestId);
  useEffect(() => {
    if (!id || !ready) return;
    let ws: WebSocket | null = null, live = false, stop = false, tries = 0;
    let retry: ReturnType<typeof setTimeout> | undefined;
    const fetch1 = () => (watch ? duels.watch(whoRef.current, id) : duels.get(whoRef.current, id)).then((v) => { setErr(null); apply(v); }).catch((e) => setErr(e));
    const connect = () => {
      try { ws = new WebSocket(`${D.replace(/^http/, "ws")}/${id}/ws`); } catch { return; }
      ws.onopen = () => { const w = whoRef.current; ws?.send(JSON.stringify({ ...(w.token ? { token: w.token } : { guest: w.guestId }), ...(watch ? { watch: true } : {}) })); live = true; tries = 0; setLink("live"); };
      ws.onmessage = (e) => { try { const m = JSON.parse(String(e.data)); if (m?.t === "view" && m.duel) apply(m.duel as DuelView); } catch { /* "p" echo or not a view */ } };
      ws.onclose = () => { live = false; setLink("poll"); if (!stop) retry = setTimeout(connect, Math.min(15000, 1500 * 2 ** tries++) * (0.6 + Math.random() * 0.8)); };
      ws.onerror = () => ws?.close();
    };
    void fetch1();
    connect();
    const ping = setInterval(() => { if (live) ws?.send("p"); }, DUEL_WS.pingEveryMs);
    const poll = setInterval(() => { if (!live || botRef.current) void fetch1(); }, 1500);
    return () => { stop = true; clearTimeout(retry); clearInterval(ping); clearInterval(poll); ws?.close(); };
  }, [id, apply, ready, watch]);
  const serverNow = useCallback(() => Date.now() + offset.current, []);
  return { d, link, err, apply, serverNow };
}

/** REQ-9606: the local duel log (one record, the duel's round), so a reload resumes the board before ends_at. */
const KEY = "match.duel.v1";
export type DuelSave = { duel_id: string; ends_at: string | null; log: RoundLog };
export const saveDuel = (s: DuelSave) => storage.setItem(KEY, JSON.stringify(s));
export async function loadDuel(id: string): Promise<DuelSave | null> {
  const raw = await storage.getItem<string>(KEY, "");
  try { const s = raw ? (JSON.parse(raw) as DuelSave) : null; return s && s.duel_id === id ? s : null; } catch { return null; }
}
export const clearDuel = () => storage.removeItem(KEY);
