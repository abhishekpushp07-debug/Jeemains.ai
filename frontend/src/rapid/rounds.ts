// Finished sprints the server does not have yet (REQ-227, REQ-228): kept on the phone (up to 200), sent oldest first,
// each exactly once — the same request id is the same sprint on the server, so sending twice never counts twice.
import { storage } from "@/src/utils/storage";

import { Exam, noLine, Pick, Res, rf, Sprint, Who } from "@/src/rapid/api";

export type KeptRound = { request_id: string; exam: Exam; session?: string; picks?: Pick[] | null; card_ids: string[]; results: Res[]; played_at: string; repeat?: boolean };
const MAX_KEPT = 200;
const LIST = "witcards.rf.kept";
const roundKey = (id: string) => `witcards.rf.round.${id}`;
let sending: Promise<number> | null = null;
// Phase 37c: no line → tried again in 30 s while the app is open, so a reconnect sends the kept rounds without waiting
// for the next Quiz / Battles visit. The server keys each round by its request id, so a repeat never counts twice.
let retry: ReturnType<typeof setTimeout> | null = null;
const retrySoon = (who: Who) => { if (!retry) retry = setTimeout(() => { retry = null; void sendRounds(who).catch(() => 0); }, 30_000); };
// The result of a kept round waits for this: when its round is accepted, the confirmed reward shows (REQ-256).
type Sent = (requestId: string, sprint: Sprint) => void;
const listeners = new Set<Sent>();
export const onRoundSent = (fn: Sent) => { listeners.add(fn); return () => { listeners.delete(fn); }; };

async function ids(): Promise<string[]> {
  try { const v = JSON.parse((await storage.getItem<string | null>(LIST, null)) || "[]"); return Array.isArray(v) ? v : []; } catch { return []; }
}

export async function keepRound(round: KeptRound): Promise<void> {
  await storage.setItem(roundKey(round.request_id), JSON.stringify(round));
  const list = [...(await ids()).filter((x) => x !== round.request_id), round.request_id];
  for (const old of list.slice(0, Math.max(0, list.length - MAX_KEPT))) await storage.removeItem(roundKey(old));
  await storage.setItem(LIST, JSON.stringify(list.slice(-MAX_KEPT)));
}

/** Sends the kept rounds, oldest first; stops at the first one the server could not be reached for. */
export function sendRounds(who: Who): Promise<number> {
  if (sending) return sending;
  sending = (async () => {
    let sent = 0;
    for (const id of await ids()) {
      let round: KeptRound | null = null;
      try { round = JSON.parse((await storage.getItem<string | null>(roundKey(id), null)) || "null"); } catch { round = null; }
      if (round) {
        const whole = { request_id: id, exam: round.exam, card_ids: round.card_ids, results: round.results, played_at: round.played_at, repeat: !!round.repeat, ...(round.picks?.length ? { picks: round.picks } : {}) };
        try {
          let s: Sprint;
          if (round.session) {
            try { s = await rf<Sprint>(`/sessions/${round.session}/complete`, who, { method: "POST", body: { results: round.results } }); }
            catch (e) { if (noLine(e)) throw e; s = await rf<Sprint>("/sessions/offline", who, { method: "POST", body: whole }); }
          } else s = await rf<Sprint>("/sessions/offline", who, { method: "POST", body: whole });
          sent++;
          listeners.forEach((fn) => fn(id, s));
        } catch (e) { if (noLine(e)) { retrySoon(who); break; } } // a round refused for good is let go
      }
      await storage.removeItem(roundKey(id));
      await storage.setItem(LIST, JSON.stringify((await ids()).filter((x) => x !== id)));
    }
    return sent;
  })().finally(() => { sending = null; });
  return sending;
}


// Phase 24 (Q-162): the arena asks for a Solo Sprint's cards the moment Start is tapped, while the card screen opens;
// the card screen takes that same request (same request_id, so the server deals it once) instead of asking again.
const early = new Map<string, Promise<unknown>>();
export function dealEarly<T>(requestId: string, ask: () => Promise<T>) {
  const pr = ask();
  pr.catch(() => {});
  early.set(requestId, pr);
  setTimeout(() => early.delete(requestId), 30000);
  return pr;
}
export function takeEarly<T>(requestId: string): Promise<T> | null {
  const pr = early.get(requestId) as Promise<T> | undefined;
  early.delete(requestId);
  return pr ?? null;
}
