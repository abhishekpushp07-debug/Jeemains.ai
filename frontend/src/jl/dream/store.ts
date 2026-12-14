// Dream colleges (Phase 29 port of the reference dream store): up to 5 college + branch, each with the marks it needs, so
// every screen can say "X marks door". Kept with the student's Wit Cards account on our server (any phone shows the same
// list), with a copy per account on the phone for offline use. A phone sends only its own changes (merged into the
// account's list), so it never wipes dreams saved on another device. A guest's list lives under the guest id; on sign-up
// the server moves it into the account once (accounts/merge.py), and this phone then reads the account's list.
// JEE Main only for now (other exams later, REQ-737). Wit Cards has no full mock tests, so once a dream is set the
// student's saved marks (Meri details / Rank World) are the score: each save is a chart point (`mocks`, an estimate), and
// "Dream Unlocked" plays once per dream the first time a saved score reaches it (the server claims it, recordScore).
import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import { rk } from "@/src/rank/api";
import { RfError } from "@/src/rapid/api";
import type { Who } from "@/src/rapid/api";

export type DreamExam = "jee" | "bitsat" | "comedk";
export const EXAMS: DreamExam[] = ["jee", "bitsat", "comedk"];
export const FULL: Record<DreamExam, number> = { jee: 300, bitsat: 390, comedk: 180 };
export const EXAM_NAME: Record<DreamExam, string> = { jee: "JEE Main", bitsat: "BITSAT", comedk: "COMEDK" };
export const MAX_DREAMS = 5;

/** need = marks (out of FULL) for this seat on a normal paper; range = [easy-paper .. tough-paper] where known. */
export type Dream = { id: string; exam: DreamExam; college: string; branch: string; need: number; range?: [number, number]; note: string; at: number };
/** A chart point: a saved score (Wit Cards has no full mocks), out of the exam's full marks; title says it's an estimate. */
export type Mock = { id: string; exam: DreamExam; score: number; max: number; raw: number; rawMax: number; title: string; at: number };
/** cheered = dreams whose "Dream Unlocked" celebration has played (once per dream college, on any device). */
type State = { dreams: Dream[]; mocks: Mock[]; cheered: string[] };
/** The phone's copy. `dirty` = the dream list was changed here and the account does not have that change yet;
 *  `base` = ids of the account's list those changes were made on. */
type Saved = State & { dirty?: boolean; base?: string[] };

const key = (uid: string) => `witcards.dream.v1.${uid}`;
const EMPTY: State = { dreams: [], mocks: [], cheered: [] };
const REFRESH_MS = 60000; // coming back to the app reads the account's list again at most once a minute
let state: State = EMPTY;
let owner: string | null = null;
let who: Who = { token: null, guestId: null };
let dirty = false, base: string[] = [];
let fetchedAt = 0; // when the account's list was last read (0 = not yet since sign-in)
let notice = ""; // set when the account refused a change
let ready: Promise<void> = Promise.resolve();
let queue: Promise<void> = Promise.resolve();
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(f => f());
const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
const read = () => state;
const readNotice = () => notice;
const ids = (list: Dream[]) => list.map(d => d.id);
const sameIds = (a: Dream[], b: Dream[]) => a.length === b.length && a.every(d => b.some(x => x.id === d.id));
/** 400/409/413/422: the server will never accept this as it is, so it is not retried. */
const refused = (e: any) => e instanceof RfError && [400, 409, 413, 422].includes(e.status);

function parse(raw: string | null): Saved | null {
  try {
    const got = raw ? JSON.parse(raw) : null;
    return got && Array.isArray(got.dreams) ? { mocks: [], cheered: [], ...got } : null;
  } catch { return null; }
}
/** `list` plus the dreams of `extra` it does not have yet, within the 5-per-exam limit. */
function addDreams(list: Dream[], extra: Dream[]) {
  const out = [...list];
  for (const d of extra) if (!out.some(x => x.id === d.id) && out.filter(x => x.exam === d.exam).length < MAX_DREAMS) out.push(d);
  return out;
}
/** This phone's changes (made on the account's list `seen`) applied to the account's current list: dreams removed
 *  here go, dreams added here join in free slots, dreams added on other devices stay. Same rule as the server's. */
function mergeDreams(server: Dream[], seen: string[], mine: Dream[]) {
  const had = new Set(seen), here = new Map(mine.map(d => [d.id, d]));
  return addDreams(server.filter(d => !had.has(d.id) || here.has(d.id)).map(d => here.get(d.id) || d), mine.filter(d => !had.has(d.id)));
}
/** Says which dreams added here found no room (that exam already had 5 on the account, from another device). */
function noRoom(seen: string[], mine: Dream[], merged: Dream[]) {
  const had = new Set(seen), lost = mine.filter(d => !had.has(d.id) && !merged.some(x => x.id === d.id));
  return lost.length ? `${lost.map(d => d.college).join(", ")} nahi juda: account mein ${EXAM_NAME[lost[0].exam]} ke ${MAX_DREAMS} dream college pehle se hain. Ek hatao, phir jodo.` : "";
}

function persist() {
  if (!owner) return Promise.resolve();
  const saved: Saved = { ...state, dirty, base };
  return Promise.resolve(storage.setItem(key(owner), JSON.stringify(saved))).catch(() => {});
}

/** One sync at a time, in order: reads the account's list (first time, or `fresh`), then uploads what changed here.
 *  Never fails: offline or busy, the changes stay on the phone and go up on the next change or when the app opens. */
function sync(uid: string, fresh = false) {
  const run = queue.then(async () => {
    if (owner !== uid) return;
    try {
      if (!fetchedAt || fresh) await pull(uid);
      if (owner === uid && fetchedAt) await send(uid);
    } catch { /* kept for the next try */ }
    if (owner === uid) await persist();
  });
  queue = run;
  return run;
}

/** The account's list, with this phone's pending changes merged on top. */
async function pull(uid: string) {
  const server = await rk<State>("/rank/dream", who);
  if (owner !== uid) return;
  fetchedAt = Date.now();
  const dreams = dirty ? mergeDreams(server.dreams, base, state.dreams) : server.dreams;
  if (dirty) notice = noRoom(base, state.dreams, dreams) || notice;
  base = ids(server.dreams);
  dirty = !sameIds(dreams, server.dreams);
  state = { dreams, mocks: server.mocks || [], cheered: [...new Set([...(server.cheered || []), ...state.cheered])] };
  emit();
}

async function send(uid: string) {
  if (!dirty) return;
  const sent = state.dreams, seen = base;
  try {
    const res = await rk<{ dreams: Dream[] }>("/rank/dream/dreams", who, { method: "PUT", body: { dreams: sent, base: seen } });
    if (owner !== uid) return;
    // Changes made while this was on its way stay pending on top of the account's new list.
    const dreams = mergeDreams(res.dreams, ids(sent), state.dreams);
    base = ids(res.dreams);
    dirty = !sameIds(dreams, res.dreams);
    notice = noRoom(seen, sent, res.dreams);
    state = { ...state, dreams };
    emit();
  } catch (e) {
    if (!refused(e) || owner !== uid) throw e;
    // Refused (it would be every time): show the account's list again and say so, instead of retrying forever.
    dirty = false; fetchedAt = 0;
    notice = "Ye badlav account mein save nahi hua, isliye account wali list wapas dikh rahi hai. Dobara try karo.";
    emit();
    await pull(uid);
  }
}

/** Called whenever the signed-in player is known (account or guest): shows that player's dreams (phone copy at once,
 *  then the account's). A new owner after sign-up reads the account's list, which already holds the guest's dreams. */
export function setDreamAccount(next: Who) {
  who = next;
  const uid = next.token ? `a:${next.token.slice(-16)}` : next.guestId ? `g:${next.guestId}` : null;
  if (uid === owner) {
    // Back in the app: pick up changes made on other devices and send what failed before.
    if (uid && Date.now() - fetchedAt > REFRESH_MS) void ready.then(() => sync(uid, true));
    return;
  }
  owner = uid; state = EMPTY; dirty = false; base = []; fetchedAt = 0; notice = ""; win = null; emit();
  if (!uid) { ready = Promise.resolve(); return; }
  ready = (async () => {
    const local = parse(await storage.getItem<string | null>(key(uid), null));
    if (owner !== uid) return;
    state = { dreams: local?.dreams || [], mocks: local?.mocks || [], cheered: local?.cheered || [] };
    base = local?.base || [];
    dirty = !!local?.dirty;
    emit();
  })();
  void ready.then(() => sync(uid));
}

export function useDreams() {
  return useSyncExternalStore(subscribe, read, read);
}

/** A short note when the account refused the last change ("" otherwise). */
export function useDreamNotice() {
  return useSyncExternalStore(subscribe, readNotice, readNotice);
}

function save(next: State, dreamsChanged: boolean) {
  state = next;
  if (dreamsChanged) { dirty = true; notice = ""; }
  emit(); void persist();
  if (owner) void sync(owner);
}

export const dreamsOf = (s: State, exam: DreamExam) => s.dreams.filter(d => d.exam === exam);
/** Newest first. */
export const mocksOf = (s: State, exam: DreamExam) => s.mocks.filter(m => m.exam === exam);

/** Adds the dream (or removes it if already pinned). "full" when that exam already has 5. */
export async function toggleDream(d: Dream): Promise<"added" | "removed" | "full"> {
  await ready;
  if (state.dreams.some(x => x.id === d.id)) { save({ ...state, dreams: state.dreams.filter(x => x.id !== d.id) }, true); return "removed"; }
  if (dreamsOf(state, d.exam).length >= MAX_DREAMS) return "full";
  save({ ...state, dreams: [...state.dreams, d] }, true);
  return "added";
}

export const removeDream = async (id: string) => { await ready; save({ ...state, dreams: state.dreams.filter(x => x.id !== id) }, true); };

export type CheerWin = { mock: Mock; dreams: Dream[] };
let win: CheerWin | null = null; // dreams the server just let this phone celebrate (claimed there: once, on any device)
let lastScore = ""; // the same save reported twice (two screens) is sent once

/** A saved score: JEE Main (Meri details or Rank World marks), COMEDK (Rank World COMEDK marks) or BITSAT (COLLEGE WORLD
 *  score), Phase 30. Counts once a dream of that exam is set: the server adds the chart point and returns the dreams it
 *  reaches for the first time. Offline or failing: nothing happens (the next save counts). */
export async function recordScore(marks: number, at: number, exam: DreamExam = "jee") {
  await ready;
  const uid = owner, k = `${uid}|${exam}|${at}|${marks}`;
  if (!uid || k === lastScore || !dreamsOf(state, exam).length) return;
  lastScore = k;
  try {
    const res = await rk<{ mocks: Mock[]; cheer: Dream[] }>("/rank/dream/score", who, { method: "POST", body: exam === "jee" ? { marks, at } : { marks, at, exam } });
    if (owner !== uid) return;
    const ids = res.cheer.map(d => d.id);
    state = { ...state, mocks: res.mocks, cheered: [...new Set([...state.cheered, ...ids])] };
    const mine = res.mocks.find(m => m.exam === exam && m.at === at) ?? res.mocks.find(m => m.exam === exam);
    if (res.cheer.length && mine) win = { mock: mine, dreams: res.cheer };
    emit(); void persist();
  } catch { lastScore = ""; }
}

/** The celebration to play now (once): taken by the Dream Unlocked host. */
export function claimCheer(exam: DreamExam, _mockId?: string): CheerWin | null {
  if (!win || win.mock.exam !== exam) return null;
  const got = win; win = null;
  return got;
}
