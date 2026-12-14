// Live match data (Phase 15, the old app's duel.tsx connection): the server pushes joins and scores over a WebSocket
// (token in the first frame, a "p" ping every 20 s, reconnect with backoff); while it is down, a poll every 2.5–3.5 s
// keeps the match going. Server time is learnt from each frame, so every phone runs the same clock.
import { useCallback, useEffect, useRef, useState } from "react";

import { useAccount } from "@/src/account/AccountProvider";
import { Exam, Pick, rf, RfCard, Reward, Who } from "@/src/rapid/api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL as string;

export type DuelPlayer = { you: boolean; bot: boolean; pid: string | null; name: string; level: number; avatar: number | string | null; frame?: string | null; entry?: string | null; answered: number; score: number;
  rank: number; team?: "a" | "b" | null; done: boolean; forfeit: boolean; streak: number; ms?: number; crown?: { won: number; real: number } | null; answers?: { i: number; outcome: string; choice: number | null }[] };
export type Duel = { cup_id?: string | null; id: string; exam: Exam; code: string | null; mode: "random" | "invite" | "friend"; status: "waiting" | "ready" | "finished" | "expired" | "cancelled";
  label: string; picks: Pick[]; start_at: number | null; ends_at: number | null; server_now: number; seconds_per_card: number; entry_seconds: number;
  challenge_id: string | null; reward: Reward | null; winner: string | null; you_won: boolean; tie_break: boolean; total: number; vs_bot: boolean;
  cards?: RfCard[]; players: DuelPlayer[]; team_mode?: boolean; my_team?: "a" | "b" | null; winner_team?: "a" | "b" | null;
  teams?: Record<"a" | "b", { id: string; name: string; emblem: string; score: number; counted: number; players: number }> };
export type Friend = { pid: string; name: string; level: number; wins: number; online: boolean; crown?: { won: number; real: number } | null };
export type Room = { id: string; status: "open" | "starting" | "started" | "expired" | "declined" | "cancelled"; label: string; exam: Exam; duel_id: string | null;
  single: boolean; rematch_of: string | null; revenge: boolean; expires_in: number; seats: number; joined: number; is_host: boolean; my_status: string | null;
  can_start: boolean; host: Friend; players: (Friend & { status: string; you: boolean; team?: "a" | "b" })[]; team_mode?: boolean;
  teams?: Record<"a" | "b", { id: string; name: string; emblem: string }>; my_team?: "a" | "b" | null };
export type Challenge = { id: string; label: string; revenge: boolean; expires_in: number; joined: number; seats: number; from: Friend; war?: { from_gang: string; to_gang: string; my_team: "a" | "b" | null } | null };

export const useWho = (): Who => { const { token, guestId } = useAccount(); return { token, guestId }; };
export const clock = (s: number) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
export const fmtCode = (c: string) => (c.length === 8 ? `${c.slice(0, 4)} ${c.slice(4)}` : c);
export const shareText = (code: string) => `Add me on Wit Cards Rapid Fire and let's see who is faster! My Friend Code: ${fmtCode(code)} · Open Wit Cards → Arena → Friends → Add a friend.`;
export const duelShareText = (code: string) => `Duel me on Wit Cards Rapid Fire! Open Wit Cards → Arena → Friends → Join a duel and enter ${code}.`;

/** The live match: state, server clock and the connection kind ("live" socket or "poll"). */
export function useDuel(id: string | null, who: Who) {
  const [d, setD] = useState<Duel | null>(null);
  const [link, setLink] = useState<"live" | "poll">("poll");
  const offset = useRef(0); // server − phone, seconds
  const cards = useRef<RfCard[] | undefined>(undefined);
  const apply = useCallback((v: Duel) => {
    offset.current = v.server_now - Date.now() / 1000;
    if (v.cards) cards.current = v.cards; else v = { ...v, cards: cards.current }; // pushes leave out cards this phone already holds
    setD((old) => (old && old.status === "finished" && v.status !== "finished" ? old : v));
  }, []);
  const whoRef = useRef(who);
  whoRef.current = who;
  const ready = !!(who.token || who.guestId);
  useEffect(() => {
    if (!id || !ready) return;
    let ws: WebSocket | null = null, live = false, stop = false, tries = 0;
    let retry: ReturnType<typeof setTimeout> | undefined;
    const connect = () => {
      try { ws = new WebSocket(`${BASE.replace(/^http/, "ws")}/api/rf/duels/${id}/ws`); } catch { return; }
      ws.onopen = () => { const w = whoRef.current; ws?.send(JSON.stringify(w.token ? { token: w.token } : { guest: w.guestId })); live = true; tries = 0; setLink("live"); };
      ws.onmessage = (e) => { try { apply(JSON.parse(String(e.data))); } catch { /* not a state frame */ } };
      ws.onclose = () => { live = false; setLink("poll"); if (!stop) retry = setTimeout(connect, Math.min(15000, 1500 * 2 ** tries++) * (0.6 + Math.random() * 0.8)); };
      ws.onerror = () => ws?.close();
    };
    void rf<Duel>(`/duels/${id}`, whoRef.current).then(apply).catch(() => {});
    connect();
    const ping = setInterval(() => { if (live) ws?.send("p"); }, 20000);
    const poll = setInterval(() => { if (!live) void rf<Duel>(`/duels/${id}`, whoRef.current).then(apply).catch(() => {}); }, 2500 + Math.random() * 1000);
    return () => { stop = true; clearTimeout(retry); clearInterval(ping); clearInterval(poll); ws?.close(); };
  }, [id, apply, ready]);
  const serverNow = useCallback(() => Date.now() / 1000 + offset.current, []);
  return { d, apply, link, serverNow };
}
