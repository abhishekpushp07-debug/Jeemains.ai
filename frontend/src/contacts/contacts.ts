// "Dost dhundo" (Mission tab): the student's yes, the phone's permission, and sending contacts to the app's server
// (backend/contacts.py, behind the student's Rapid Fire pass; never for a guest). Only Indian mobile numbers leave the
// phone, in parts of 500, and only those new or changed since the last send (a fingerprint of each sent number and
// name is kept on the phone). A new send happens at most once a week, while the Mission tab is open.
import { Platform } from "react-native";
import { rf } from "@/src/api/client";
import { storage } from "@/src/utils/storage";
import type { PlayerCard } from "@/src/rapid/social";
import { getAccess, readAll, requestAccess } from "./device";
import { VERSION } from "./copy";

export { SUPPORTED } from "./device";
export type Found = PlayerCard & { friend: boolean; saved_as: string | null };
export type ContactsState = { on: boolean; version: string; consent: { version: string; ts: number } | null; kept: number; last_ts: number | null; friends: Found[] };
/** granted · undetermined (never asked) · denied (refused once: one more ask) · blocked (only the phone's Settings). */
export type AccessState = "granted" | "undetermined" | "denied" | "blocked";
export type Sent = { sent: number; total: number; dayFull: boolean };

const platform = Platform.OS === "ios" ? "ios" : "android";
const sentKey = (uid: string) => "jl_contacts_sent_" + uid;
const atKey = (uid: string) => "jl_contacts_at_" + uid;
const ASKS = "jl_contacts_asks", MOST_ASKS = 2, WEEK_MS = 7 * 86400_000, PART = 500;

export const readState = (uid: string) => rf<ContactsState>(`/contacts?platform=${platform}`, uid);
export const addFriend = (uid: string, pid: string) => rf<{ friend: PlayerCard }>("/contacts/friend", uid, { method: "POST", body: { pid } });
const sayYes = (uid: string) => rf("/contacts/consent", uid, { method: "POST", body: { version: VERSION, platform } });

/** The same rule as the server's: a 10-digit Indian mobile number (+91, 91 or 0 in front taken away), or "". */
export function indianMobile(raw: string): string {
  let d = raw.replace(/[\s().-]/g, "");
  if (d.startsWith("+91")) d = d.slice(3);
  else if (d.length === 12 && d.startsWith("91")) d = d.slice(2);
  else if (d.length === 11 && d.startsWith("0")) d = d.slice(1);
  return /^[6-9]\d{9}$/.test(d) ? d : "";
}

/** A short fingerprint of a sent number and name (two 32-bit FNV-1a hashes), so changes are found without keeping numbers. */
function print(number: string, name: string): string {
  const s = number + "|" + name;
  let a = 0x811c9dc5, b = 0x01000193 ^ 0x5bd1e995;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    a = Math.imul(a ^ c, 0x01000193) >>> 0;
    b = Math.imul(b ^ c, 0x01000193 + 2) >>> 0;
  }
  return a.toString(16).padStart(8, "0") + b.toString(16).padStart(8, "0");
}

async function asks() { return (await storage.getItem<number>(ASKS, 0)) ?? 0; }

/** Reads the phone's answer; asks nothing. */
export async function accessState(): Promise<AccessState> {
  const p = await getAccess();
  if (p.granted) return "granted";
  if (p.status === "denied") return !p.canAskAgain || (await asks()) >= MOST_ASKS ? "blocked" : "denied";
  return "undetermined";
}

/** The student tapped "Haan, contacts do" (or "Ek baar aur"): the phone asks, at most twice in all. */
export async function askAccess(): Promise<AccessState> {
  const now = await accessState();
  if (now === "granted" || now === "blocked") return now;
  const n = await asks();
  await storage.setItem(ASKS, n + 1);
  const p = await requestAccess();
  if (p.granted) return "granted";
  return p.canAskAgain && n + 1 < MOST_ASKS ? "denied" : "blocked";
}

/** The student's yes is kept by the server only after the phone gave its permission (nothing is read before). */
export const recordYes = (uid: string) => sayYes(uid);

export async function weekDue(uid: string) {
  return Date.now() - ((await storage.getItem<number>(atKey(uid), 0)) || 0) >= WEEK_MS;
}

/** Sends the new and changed Indian mobile numbers; `progress` follows every part. Stops for the day at the server's daily limit. */
export async function sendContacts(uid: string, progress: (p: Sent) => void): Promise<Sent> {
  const unique = new Map<string, string>();
  for (const c of await readAll()) {
    for (const raw of c.numbers) {
      const n = indianMobile(raw);
      if (n && !unique.has(n)) unique.set(n, c.name.replace(/\s+/g, " ").trim().slice(0, 60));
    }
  }
  let before: Set<string>;
  try { before = new Set(JSON.parse((await storage.getItem<string | null>(sentKey(uid), null)) || "[]")); } catch { before = new Set(); }
  // The server keeps nothing (stopped on another phone, or wiped): what this phone remembers sending no longer counts.
  if (before.size && !(await readState(uid)).kept) before = new Set();
  const fresh = [...unique].filter(([number, name]) => !before.has(print(number, name))).map(([number, name]) => ({ number, name }));
  const out: Sent = { sent: 0, total: fresh.length, dayFull: false };
  progress(out);
  for (let i = 0; i < fresh.length; i += PART) {
    const part = fresh.slice(i, i + PART);
    const r = await rf<{ kept: number; skipped: number; left_today: number }>("/contacts/batch", uid, { method: "POST", body: { version: VERSION, platform, contacts: part } });
    part.slice(0, r.kept).forEach((c) => before.add(print(c.number, c.name))); // the server keeps a part in order
    out.sent += r.kept;
    await storage.setItem(sentKey(uid), JSON.stringify([...before]));
    progress({ ...out });
    if (r.kept < part.length) { out.dayFull = true; break; } // the day's 5,000 are used: the rest goes another day
  }
  if (!out.dayFull) await storage.setItem(atKey(uid), Date.now());
  return out;
}

/** "Contacts band karo": the server wipes what it kept; the phone forgets what it sent. */
export async function stopContacts(uid: string) {
  await rf("/contacts/stop", uid, { method: "POST", body: {} });
  await Promise.all([storage.removeItem(sentKey(uid)), storage.removeItem(atKey(uid))]);
}
