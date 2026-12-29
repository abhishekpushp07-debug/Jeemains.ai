// The phone's own Rapid Fire cards (REQ-225, REQ-226): one part per subject, listed by the server with hashes. Only
// changed parts are fetched, and the list is asked for at most every 6 hours. Dealing follows the server's own way.
import { storage } from "@/src/utils/storage";

import { Exam, Pick, rf, RfCard, Who } from "@/src/rapid/api";
import { shelf } from "@/src/rapid/shelf";

type Part = { subject: string; hash: string; cards: number; bytes: number };
type Kept = { parts: Part[]; checked: number };
const RECHECK_MS = 6 * 3600 * 1000;
const SEEN_MAX = 1500; // the cards dealt lately on this phone: dealt again only after the others
const key = (exam: Exam) => `witcards.rf.bank.${exam}.v1`;
const SEEN_KEY = "witcards.rf.bank.seen.v1";
const fileOf = (exam: Exam, subject: string) => `bank.${exam.toLowerCase()}.${subject.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.json`;

const running = new Map<Exam, Promise<void>>();
const parsed = new Map<string, Map<string, RfCard[]>>(); // `${exam}:${subject}` -> chapter id -> cards

async function readKept(exam: Exam): Promise<Kept> {
  try { const v = JSON.parse((await storage.getItem<string | null>(key(exam), null)) || "null"); if (v && Array.isArray(v.parts)) return v; } catch { /* nothing kept */ }
  return { parts: [], checked: 0 };
}

/** Brings the phone's cards up to date. Safe to call often: one run at a time; trouble is left for the next call. */
export function syncBank(exam: Exam, who: Who, force = false): Promise<void> {
  const going = running.get(exam);
  if (going) return going;
  const work = (async () => {
    const kept = await readKept(exam);
    if (!force && kept.parts.length && Date.now() - kept.checked < RECHECK_MS) return;
    const list = await rf<{ parts: Part[] }>(`/bank?exam=${exam}`, who);
    let parts = kept.parts.filter((p) => list.parts.some((w) => w.subject === p.subject));
    for (const part of list.parts) {
      if (parts.find((p) => p.subject === part.subject)?.hash === part.hash) continue;
      const text = await fetchText(`/bank/part?exam=${exam}&subject=${encodeURIComponent(part.subject)}`, who);
      const body = JSON.parse(text);
      if (!Array.isArray(body?.cards) || body.cards.length !== part.cards) throw new Error("The part is not whole.");
      if (!(await shelf.write(fileOf(exam, part.subject), text))) throw new Error("The phone did not keep the part.");
      parsed.delete(`${exam}:${part.subject}`);
      parts = [...parts.filter((p) => p.subject !== part.subject), part];
      await storage.setItem(key(exam), JSON.stringify({ parts, checked: kept.checked }));
    }
    await storage.setItem(key(exam), JSON.stringify({ parts, checked: Date.now() }));
  })().catch(() => {}).finally(() => { running.delete(exam); });
  running.set(exam, work);
  return work;
}

async function fetchText(path: string, who: Who): Promise<string> {
  const res = await fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL ?? ""}/api/rf${path}`, {
    headers: { ...(who.token ? { Authorization: `Bearer ${who.token}` } : {}), ...(who.guestId ? { "X-Guest-Id": who.guestId } : {}) },
  });
  if (!res.ok) throw new Error("The cards could not be fetched.");
  return res.text();
}

async function pool(exam: Exam, subject: string): Promise<Map<string, RfCard[]> | null> {
  const hit = parsed.get(`${exam}:${subject}`);
  if (hit) return hit;
  let cards: RfCard[] | null = null;
  try { const body = JSON.parse((await shelf.read(fileOf(exam, subject))) || "null"); cards = Array.isArray(body?.cards) ? body.cards : null; } catch { cards = null; }
  if (!cards) return null;
  const groups = new Map<string, RfCard[]>();
  for (const c of cards) { const rows = groups.get(c.chapter_id); if (rows) rows.push(c); else groups.set(c.chapter_id, [c]); }
  parsed.set(`${exam}:${subject}`, groups);
  return groups;
}

const RF_MIN = 20; // backend features/rapid/router.py RF_MIN
const mark = (prompt: string) => prompt.trim().toLowerCase().replace(/\s+/g, " ");

/** The server's deal (backend choose()): even share per pick and per chapter, no prompt twice, `avoid` last. */
export function choose(pools: Record<string, Map<string, RfCard[]>>, picks: Pick[], count: number, avoid: Set<string>): RfCard[] {
  const shuffle = <T,>(l: T[]) => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
  type Lane = { groups: Map<string, RfCard[]>; keys: string[]; turn: number; left: Map<string, RfCard[][]> };
  const lanes: Lane[] = picks.map((p) => {
    const groups = pools[p.subject] || new Map();
    return { groups, keys: shuffle((p.chapter ? [p.chapter] : [...groups.keys()]).filter((k) => groups.get(k)?.length)), turn: 0, left: new Map() };
  });
  if (lanes.length > 5) shuffle(lanes);
  const seen = new Set<string>(), ids = new Set<string>(), out: RfCard[] = [];
  const draw = (lane: Lane, k: string) => {
    let left = lane.left.get(k);
    if (!left) {
      const rows = lane.groups.get(k)!;
      left = [rows.filter((c) => !avoid.has(c.id)), rows.filter((c) => avoid.has(c.id))] as RfCard[][];
      // Phase 114 (REQ-11405), the server's rule: a chapter with >= RF_MIN verified cards deals fresh verified, fresh pending, seen verified, seen pending
      if (rows.filter((c) => c.v === 1).length >= RF_MIN) left = left.flatMap((t) => [t.filter((c) => c.v === 1), t.filter((c) => c.v !== 1)]);
      // P124, the server's rule: in the NEET bank, NEET-own verified cards (o) come first inside each tier, then the shared pool
      if (rows.some((c) => c.o === 1)) left = left.flatMap((t) => [t.filter((c) => c.o === 1), t.filter((c) => c.o !== 1)]);
      lane.left.set(k, left);
    }
    for (const rows of left) if (rows.length) { const i = Math.floor(Math.random() * rows.length); [rows[i], rows[rows.length - 1]] = [rows[rows.length - 1], rows[i]]; return rows.pop()!; }
    return null;
  };
  const take = (lane: Lane) => {
    while (lane.keys.length) {
      const k = lane.keys[lane.turn % lane.keys.length], c = draw(lane, k);
      if (!c) { lane.keys.splice(lane.keys.indexOf(k), 1); continue; }
      lane.turn++;
      if (!seen.has(mark(c.prompt)) && !ids.has(c.id)) { seen.add(mark(c.prompt)); ids.add(c.id); return c; }
    }
    return null;
  };
  while (out.length < count && lanes.some((l) => l.keys.length)) for (const lane of lanes) { if (out.length >= count) break; const c = take(lane); if (c) out.push(c); }
  return out;
}

/** A sprint dealt from the phone, or null when the phone does not hold enough cards for these picks. */
export async function dealFromPhone(exam: Exam, picks: Pick[], count: number): Promise<RfCard[] | null> {
  const subjects = [...new Set(picks.map((p) => p.subject))];
  const pools: Record<string, Map<string, RfCard[]>> = {};
  for (const s of subjects) { const p = await pool(exam, s); if (!p) return null; pools[s] = p; }
  let avoid: string[] = [];
  try { avoid = JSON.parse((await storage.getItem<string | null>(SEEN_KEY, null)) || "[]"); } catch { avoid = []; }
  const cards = choose(pools, picks, count, new Set(avoid));
  if (cards.length < count) return null;
  await storage.setItem(SEEN_KEY, JSON.stringify([...avoid, ...cards.map((c) => c.id)].slice(-SEEN_MAX)));
  return cards;
}
