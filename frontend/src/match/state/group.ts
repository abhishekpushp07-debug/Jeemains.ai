// Phase 97: the Match group-play client (rooms, Gang War, cups, Cup Night, boards) + the live room view hook.
// Rooms and gang wars: a WebSocket (/rooms|/gangwars/{id}/ws, first frame {"token"} | {"guest"}, "p" every 20 s,
// {"t":"view","room"} pushes) with a GET poll every 1.5 s while the socket is down (and while practice rivals play: their
// progress is computed on read). Cups poll GET /cups/{id} every 2 s. Errors reuse the duel client's polite copy.
import { useCallback, useEffect, useRef, useState } from "react";

import { DUEL_WS } from "@/src/match/api/duels";
import type { AllIndia, CupView, Period, Gang, GangRecord, GroupKind, LeagueView, NightNotice, NightView, OpenCup, OpenWar, RoomView } from "@/src/match/api/group";
import type { RoundLog } from "@/src/match/engine";
import { DuelError, req } from "./duels";
import type { Who } from "./api";

const ROOT = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api`;
const M = `${ROOT}/match/v1`;
const base = (k: GroupKind) => `${M}/${k === "room" ? "rooms" : "gangwars"}`;
type P = { score: number; tiles_left: number; lives: number; moves: number; elapsed_ms: number };

export const rooms = {
  create: (w: Who, chapter_ids: string[], level: number) => req<RoomView>("", w, { chapter_ids, level }, base("room")),
  invite: (w: Who, id: string, friend_pid: string) => req<{ ok: boolean; code: string }>(`/${id}/invite`, w, { friend_pid }, base("room")),
  join: (w: Who, code: string) => req<RoomView>("/join", w, { code }, base("room")), // 97u: anyone holding the code (free seat, lobby, no block)
  decline: (w: Who, id: string) => req<{ ok: boolean }>(`/${id}/decline`, w, {}, base("room")),
  rivals: (w: Who, id: string, seats: number) => req<RoomView>(`/${id}/rivals`, w, { seats }, base("room")),
};
export const wars = {
  create: (w: Who, chapter_ids: string[], level: number, gang_id: string, my_gang_id: string) => req<RoomView>("", w, { chapter_ids, level, gang_id, my_gang_id }, base("gangwar")),
  myGangs: (w: Who) => req<{ gangs: Gang[] }>("/my-gangs", w, undefined, base("gangwar")),
  open: (w: Who, gang: string) => req<{ wars: OpenWar[]; server_now: string | number }>(`/open?gang_id=${encodeURIComponent(gang)}`, w, undefined, base("gangwar")),
  join: (w: Who, id: string) => req<RoomView>(`/${id}/join`, w, {}, base("gangwar")),
  record: (w: Who, gang: string) => req<GangRecord>(`/record/${gang}`, w, undefined, base("gangwar")),
  search: (w: Who, q: string) => req<{ items: Gang[] }>(`/search?q=${encodeURIComponent(q)}`, w, undefined, `${ROOT}/rf/gangs`),
};
/** The shared live calls of a room or a gang war. */
export const group = (k: GroupKind) => ({
  get: (w: Who, id: string) => req<RoomView>(`/${id}`, w, undefined, base(k)),
  start: (w: Who, id: string) => req<RoomView>(`/${id}/start`, w, {}, base(k)),
  progress: (w: Who, id: string, p: P) => req<unknown>(`/${id}/progress`, w, p, base(k)),
  checkpoint: (w: Who, id: string, log: RoundLog) => req<unknown>(`/${id}/checkpoint`, w, { log }, base(k)),
  finish: (w: Who, id: string, log: RoundLog) => req<RoomView>(`/${id}/finish`, w, { log }, base(k)),
  forfeit: (w: Who, id: string) => req<RoomView>(`/${id}/forfeit`, w, {}, base(k)),
});
export const cups = {
  create: (w: Who, chapter_ids: string[], level: number, kind: "open" | "private", size: 4 | 8 | 16) => req<CupView>("", w, { chapter_ids, level, kind, size }, `${M}/cups`),
  get: (w: Who, id: string) => req<CupView>(`/${id}`, w, undefined, `${M}/cups`),
  join: (w: Who, id: string) => req<CupView>(`/${id}/join`, w, {}, `${M}/cups`),
  open: (w: Who, size: 4 | 8 | 16) => req<{ cups: OpenCup[]; server_now: number; period?: Period }>(`/open?size=${size}`, w, undefined, `${M}/cups`),
  joinCode: (w: Who, code: string) => req<CupView>("/join-code", w, { code }, `${M}/cups`),
  leave: (w: Who, id: string) => req<CupView | { ok: boolean; status: "left" }>(`/${id}/leave`, w, {}, `${M}/cups`),
  night: (w: Who, exam: string) => req<NightView>(`/night?exam=${exam}`, w, undefined, `${M}/cups`),
  nightJoin: (w: Who, exam: string) => req<{ ok: boolean; night_id: string }>("/night/join", w, { exam }, `${M}/cups`),
  reminder: (w: Who) => req<{ notice: NightNotice | null }>("/night/reminder", w, undefined, `${M}/cups`),
};
export const boards = {
  league: (w: Who) => req<LeagueView>("/league", w, undefined, `${M}/boards`),
  claim: (w: Who) => req<{ coins: number; coins_total: number; week: string }>("/league/claim", w, {}, `${M}/boards`),
  allIndia: (w: Who, exam: string) => req<AllIndia>(`/all-india?exam=${exam}`, w, undefined, `${M}/boards`),
};

/** Polite copy for the group-play error codes (falls back to the caller's duel copy). */
export function groupMessage(e: unknown, fallback: (e: unknown) => string): string {
  const code = e instanceof DuelError ? e.code : "";
  return ({
    cannot_invite: "Can't invite this player", room_full: "This room is full.", not_ready: "You need 3 to 5 seats filled to start.", not_lobby: "This room has already started.",
    not_host: "Only the host can do this.", not_your_room: "You're not in this room.", cannot_challenge: "You need a gang, and a different gang to challenge.", not_in_gang: "You're not in that gang.",
    side_full: "Your side is full, or you're already seated.", cannot_join: "This cup isn't open to you (check the code).", cup_full: "This cup is full, or you're already in it.",
    not_in_cup: "You're not playing this cup.", doors_closed: "Doors aren't open yet.", already_seated: "You already have a seat tonight.", no_prize: "No prize for you last week.",
    already_claimed: "Already claimed", not_found: "That's gone or the code is wrong.",
  } as Record<string, string>)[code] ?? fallback(e);
}

/** A room or gang war, live: WS pushes + polling fallback; serverNow() is the server's clock in ms. */
export function useRoomView(kind: GroupKind, id: string | null, who: Who) {
  const [v, setV] = useState<RoomView | null>(null), [err, setErr] = useState<unknown>(null);
  const offset = useRef(0), whoRef = useRef(who), botRef = useRef(false);
  whoRef.current = who;
  const apply = useCallback((x: RoomView) => {
    const t = Date.parse(x.server_now); if (Number.isFinite(t)) offset.current = t - Date.now();
    botRef.current = x.seats.some((s) => s.bot) && x.status === "live";
    setV((old) => (old && old.status === "settled" && x.status !== "settled" ? old : { ...x, config: x.config ?? old?.config }));
  }, []);
  const ready = !!(who.token || who.guestId);
  useEffect(() => {
    if (!id || !ready) return;
    const api = group(kind);
    let ws: WebSocket | null = null, live = false, stop = false, tries = 0;
    let retry: ReturnType<typeof setTimeout> | undefined;
    const fetch1 = () => api.get(whoRef.current, id).then((x) => { setErr(null); apply(x); }).catch((e) => setErr(e));
    const connect = () => {
      try { ws = new WebSocket(`${base(kind).replace(/^http/, "ws")}/${id}/ws`); } catch { return; }
      ws.onopen = () => { const w = whoRef.current; ws?.send(JSON.stringify(w.token ? { token: w.token } : { guest: w.guestId })); live = true; tries = 0; };
      ws.onmessage = (e) => { try { const m = JSON.parse(String(e.data)); if (m?.t === "view" && m.room) apply(m.room as RoomView); } catch { /* "p" */ } };
      ws.onclose = () => { live = false; if (!stop) retry = setTimeout(connect, Math.min(15000, 1500 * 2 ** tries++) * (0.6 + Math.random() * 0.8)); };
      ws.onerror = () => ws?.close();
    };
    void fetch1(); connect();
    const ping = setInterval(() => { if (live) ws?.send("p"); }, DUEL_WS.pingEveryMs);
    const poll = setInterval(() => { if (!live || botRef.current) void fetch1(); }, 1500);
    return () => { stop = true; clearTimeout(retry); clearInterval(ping); clearInterval(poll); ws?.close(); };
  }, [kind, id, apply, ready]);
  const serverNow = useCallback(() => Date.now() + offset.current, []);
  return { v, err, apply, serverNow };
}

/** 97u: the server's clock from an epoch-seconds server_now (cups, Cup Night): offset in ms to add to Date.now(). */
export const skewOf = (serverNowS: number | undefined) => (typeof serverNowS === "number" && Number.isFinite(serverNowS) ? serverNowS * 1000 - Date.now() : 0);
