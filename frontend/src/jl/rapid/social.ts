import { useEffect, useSyncExternalStore } from "react";
import { AppState, Linking, Platform, Share } from "react-native";
import { useSegments } from "expo-router";
import { RF_BASE, rf } from "@/src/jl/api/client";
import { useAuth } from "@/src/jl/auth";
import { useCached } from "@/src/jl/useCached";
import { studentId } from "@/src/jl/guestMode";
import { getCardCount, type Pick } from "./scope";
import { EXAM } from "@/src/jl/exam";
import { setArenaTab as setOwnTab, useArenaTab as useOwnTab } from "@/src/rapid/arenaTab";

// Rapid Fire social data shared by the arena screens: the inbox (presence, challenge banner, notices), friends and gangs.
export type Crown = { won: number; real: number };
export type PlayerCard = { pid: string; name: string; avatar?: string | null; frame?: string | null; entry?: string | null; level: number; online: boolean; seen_ts?: number | null; crown?: Crown | null };
export type GangTag = { id: string; name: string; emblem: string };
export type GangRow = GangTag & { members: number; online: number; leader: boolean };
export type ChallengeNote = { id: string; subject: string; chapter?: string | null; label: string; revenge: boolean; expires_in: number; joined: number; seats: number; single: boolean; gang: GangTag | null;
  vs?: { a: GangTag; b: GangTag } | null; team?: "a" | "b" | null; from: PlayerCard };
export type CupNote = { id: string; label: string; size: number; joined: number; expires_in: number; from: PlayerCard };
export type NightNote = { day: string; start_ts: number; time_label: string; starts_in: number };
export type Notice = { id: string; kind: "friend_added" | "gang_added" | "cup_night"; ts: number; gang?: GangTag | null; via?: "link" | null; night?: NightNote; from: PlayerCard };
export type Inbox = { me: PlayerCard; room: string | null; cup: string | null; cups: CupNote[]; challenges: ChallengeNote[]; notices: Notice[]; poll_s?: number };
export type Friend = PlayerCard & { follows_you: boolean };

export const shortSubject = (s?: string) => (s === "Mathematics" ? "Maths" : s || "");
export const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.max(0, s % 60)).padStart(2, "0")}`;
export const ordinal = (n: number) => `${n}${["th", "st", "nd", "rd"][n % 10 > 3 || Math.floor(n / 10) === 1 ? 0 : n % 10]}`;
export const roomLink = (cid: string) => `${RF_BASE}/c/${cid}`; // unused in pocket A: rooms share from their own screen
/** A Match Room screen path (where a signed-out player returns after signing in from a match link). */
export const isRoomPath = (path?: string) => !!path && /^\/rapid\/room\/[0-9a-f-]{36}$/.test(path);
/** WhatsApp message for a Match Room: a match link (anyone can take a seat and becomes your friend), a Badla, or a reminder for invited friends. */
export const shareRoom = (room: { id: string; link?: boolean; revenge?: boolean; cards?: number }, label: string) => sendWhatsApp(room.link
  ? `⚔️ Rapid Fire match on Wit Cards! ${label} · ${room.cards || 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
  : `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on Wit Cards! ${label} · ${room.cards || 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`);

// Friend Code: the only way to become friends. Shown in two groups of four so it is easy to read out.
export const cleanCode = (text: string) => text.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
export const prettyCode = (code?: string | null) => (code ? `${code.slice(0, 4)} ${code.slice(4)}` : "");
// Friends, gangs, Badla and the Friend Code are a student's: for a guest (src/guestMode.ts) nothing is asked.
export const useFriendCode = (uid?: string) => useCached<{ code: string }>(studentId(uid) ? `u.${uid}.rfcode` : null, () => rf("/friends/code", uid!));
export const shareFriendCode = (code: string) =>
  sendWhatsApp(`Add me on Wit Cards Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`);

export async function sendWhatsApp(text: string) {
  // api.whatsapp.com directly: the wa.me redirect breaks emoji such as ⚔️ in the message.
  const web = "https://api.whatsapp.com/send?text=" + encodeURIComponent(text);
  if (Platform.OS === "web") { await Linking.openURL(web).catch(() => {}); return; } // a computer may have no WhatsApp app
  try { await Linking.openURL("whatsapp://send?text=" + encodeURIComponent(text)); }
  catch {
    try { await Linking.openURL(web); }
    catch { Share.share({ message: text }).catch(() => {}); }
  }
}

let inbox: Inbox | null = null, fetchedAt = 0;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((f) => f());
const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
const read = () => inbox;

export async function refreshInbox(uid: string): Promise<Inbox | null> {
  if (!studentId(uid)) return null; // a guest has no challenges, gang news or notices (the server keeps the inbox for students)
  try { inbox = await rf<Inbox>("/inbox", uid); fetchedAt = Date.now(); emit(); return inbox; } catch { return null; /* the next poll retries */ }
}
export const useInbox = () => useSyncExternalStore(subscribe, read, read);
/** Seconds since the inbox was read, to keep countdowns moving between polls. */
export const inboxAge = () => (Date.now() - fetchedAt) / 1000;

/** Keeps the player online and the challenge banner fresh while the app is open. Rests during a test, looks rarely
 *  during a live match (invitations can't be opened mid-match), and slows down when the server says it is packed. */
export function InboxPoller() {
  const { user } = useAuth();
  const seg = useSegments() as string[];
  const inTest = seg[0] === "attempt";
  const playing = seg[0] === "rapid" && ["duel", "session", "watch"].includes(seg[1] || "");
  const uid = studentId(user?.id); // friend challenges and gang news: students only (a guest has neither)
  useEffect(() => {
    if (!uid) { inbox = null; emit(); return; }
    if (inTest) return;
    let t: ReturnType<typeof setTimeout> | undefined, live = true;
    // Every open app polls this: a random spread keeps the crowd from knocking in the same second.
    const next = () => {
      const base = Math.max(inbox?.poll_s || 8, playing ? 25 : 8);
      t = setTimeout(async () => { if (AppState.currentState === "active") await refreshInbox(uid); if (live) next(); }, (base - 1 + Math.random() * 2) * 1000);
    };
    if (!playing || !inbox) refreshInbox(uid);
    next();
    return () => { live = false; clearTimeout(t); };
  }, [uid, inTest, playing]);
  return null;
}

// Which arena tab is showing. Any screen can switch it (coins "+" opens the Store, a quest nudge opens Rewards).
export type ArenaTab = "arena" | "trophy" | "gang" | "store";
// One arena tab for the whole app: the ported bar and Wit Cards' own arena screens share src/rapid/arenaTab.
let arenaPart = "";
export function setArenaTab(tab: ArenaTab, part = "") { arenaPart = part; setOwnTab(tab); }
export const useArenaTab = useOwnTab;
/** The section a tab should open on (Trophy: ranks / rewards / matches, Store: avatar / entry / ...). Read once. */
export const takeArenaPart = () => { const part = arenaPart; arenaPart = ""; return part; };

// Routes of the arena's inner screens.
// Routes of Wit Cards' own, tested arena screens (their new look comes in pockets B and C).
export const go = {
  player: (pid: string) => ({ pathname: "/rapid/player/[pid]", params: { pid } }) as any,
  /** A champion's profile with their cheer squad dancing in the trophy cabinet. */
  cheer: (pid: string) => ({ pathname: "/rapid/player/[pid]", params: { pid, cheer: "1" } }) as any,
  gang: (gid: string) => ({ pathname: "/rapid/gang/[gid]", params: { gid } }) as any,
  /** The old app passes a match as `did` (cup) or `review` (history); our duel screen reads it as `id`. */
  duel: ({ did, review, ...rest }: Record<string, string>) => ({ pathname: "/rapid/duel", params: did || review ? { ...rest, id: rest.id || did || review } : rest }) as any,
  /** Play Friends (REQ-607): pick friends, a gang, or share a duel code. */
  challenge: (params: { pid?: string; gang?: string } = {}) => ({ pathname: "/rapid/challenge", params }) as any,
  /** A Match Room (it opens the match itself once the match has started). */
  room: (room: { id: string; duel_id?: string | null }) => ({ pathname: "/rapid/room", params: { id: room.id } }) as any,
  cups: () => "/rapid/cup" as any,
  squads: () => "/rapid/squads" as any,
  night: () => "/rapid/cup/night" as any,
  /** All India Rapid: today's 30 cards (or your result and the All India board once played). */
  daily: () => "/rapid/daily" as any,
  dailyStyles: () => "/rapid/daily-styles" as any,
  cup: (cid: string) => ({ pathname: "/rapid/cup/[cid]", params: { cid } }) as any,
  watch: (did: string) => ({ pathname: "/rapid/watch", params: { id: did } }) as any,
};
/** Send a challenge to one friend, several friends, a whole gang, a rival gang (Gang War), or everyone from a finished match (rematch, Badla).
 *  `link` also opens the room to anyone with its WhatsApp link. The round size is the arena's card choice (the server deals fewer if the picks are small). */
export const sendChallenge = (uid: string, body: { pids?: string[]; gang_id?: string; rival_gang_id?: string; rematch_of?: string; picks?: Pick[]; link?: boolean; count?: number }) =>
  rf<any>("/challenges", uid, { method: "POST", body: { exam: EXAM(), count: getCardCount(), ...body } });

// Matches your friends and gang mates are playing right now, to watch live.
export type LiveMatch = { id: string; label: string; cup: boolean; started: boolean; total: number; teams: string[] | null; players: { name: string; avatar?: string | null; frame?: string | null; score: number; answered: number }[] };
export const useLiveMatches = (uid?: string) => useCached<{ items: LiveMatch[] }>(uid ? `u.${uid}.rflive` : null, () => rf("/duels/live", uid!), false);

// Badla pending: friends whose latest 1 v 1s you lost (up to 4 in a row; at 5 the Badla is dropped).
export type BadlaRow = PlayerCard & { streak: number; left: number; match_id: string; picks: Pick[]; label: string; lost_at: string };
export const useBadlaPending = (uid?: string) => useCached<{ items: BadlaRow[]; max: number }>(studentId(uid) ? `u.${uid}.rfbadla.${EXAM()}` : null, () => rf(`/badla?exam=${EXAM()}`, uid!), false);

// Cup Night: a free Open Cup every day at 8 pm IST, seats from 7 pm, cups of up to 16.
export type NightCup = { id: string; no: number; size: number; status: string; code: string; mine: boolean; real_players: number; round: string | null;
  champion: { name: string; avatar?: string | null; frame?: string | null; bot: boolean; you: boolean } | null };
export type CupNight = { day: string; now: number; start_ts: number; doors_ts: number; next_ts: number; phase: "soon" | "doors" | "live"; status: string; time_label: string; doors_label: string;
  joined: boolean; missed?: boolean; count: number; friends: PlayerCard[]; my_cup: string | null; cups: NightCup[]; cups_total?: number; label: string; cards: number; seats: number; local: number };
/** `local` is the phone's clock when the answer came, so countdowns follow the server's clock, not the phone's. */
export const useCupNight = (uid?: string) => useCached<CupNight>(uid ? `u.${uid}.rfnight.${EXAM()}` : null, () => rf<CupNight>(`/cups/night?exam=${EXAM()}`, uid!).then((d) => ({ ...d, local: Date.now() / 1000 })), false);
/** Notices that belong in the Gang tab list (the Cup Night reminder has its own banner). */
export const gangNotices = (i?: Inbox | null) => (i?.notices || []).filter((n) => n.kind !== "cup_night");
/** Dismiss a notice (seen, or acted on). */
export const dismissNotice = (uid: string, id: string) => (studentId(uid) ? rf(`/notices/${id}/dismiss`, uid, { method: "POST", body: {} }) : Promise.resolve());

// Champions Wall: the last Cup Night's champions, in the lobby until the next night's doors open.
export type Champion = PlayerCard & { cup_id: string; no: number; size: number; real_players: number; title_no: number; you: boolean };
export const useChampions = (uid?: string) => useCached<{ day: string | null; tonight?: boolean; items: Champion[]; until_ts: number; time_label: string }>(uid ? `u.${uid}.rfchamps.${EXAM()}` : null, () => rf(`/cups/champions?exam=${EXAM()}`, uid!), false);

// Cheer Squads: levels open with cup wins, or buy one early with diamonds. More wins, a more glamorous squad.
export type SquadItem = { id: string; level: number; title: string; body: string; wins: number; gems: Record<string, number> | null; unlocked: boolean; bought: boolean; need: number };
export type Squads = { items: SquadItem[]; equipped: string; cups_won: number; diamonds: Record<string, number> };
export const useSquads = (uid?: string) => useCached<Squads>(uid ? `u.${uid}.rfsquads` : null, () => rf("/squads", uid!), false);
/** "5h 12m" for long waits, "42:07" in the last hour. */
export const countdown = (s: number) => {
  const t = Math.max(0, Math.round(s)), h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60);
  return h ? `${h}h ${String(m).padStart(2, "0")}m` : `${m}:${String(t % 60).padStart(2, "0")}`;
};
/** "5 min ago", "3 h ago", "2 d ago" for a time given in seconds. */
export const ago = (ts: number) => {
  const min = Math.max(1, Math.round((Date.now() / 1000 - ts) / 60));
  return min < 60 ? `${min} min ago` : min < 1440 ? `${Math.round(min / 60)} h ago` : `${Math.round(min / 1440)} d ago`;
};
export const day = (iso?: string) => (iso ? new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short" }) : "");
export const seenText = (p: { online?: boolean; seen_ts?: number | null }) => (p.online ? "Online" : p.seen_ts ? `Active ${ago(p.seen_ts)}` : "Offline");

// Friend activity: what the players you added did in the arena over the last 7 days.
export type FeedItem = { id: string; kind: "win" | "run" | "gem" | "level" | "badge"; data: Record<string, any>; ts: number; from: PlayerCard };
export const useFeed = (uid?: string) => useCached<{ items: FeedItem[] }>(uid ? `u.${uid}.rffeed` : null, () => rf("/feed", uid!), false);

export const useFriends = (uid?: string) => useCached<{ items: Friend[] }>(studentId(uid) ? `u.${uid}.rffriends` : null, () => rf("/friends", uid!), false);
export const useGangs = (uid?: string) => useCached<{ items: GangRow[] }>(studentId(uid) ? `u.${uid}.rfgangs` : null, () => rf("/gangs", uid!), false);
