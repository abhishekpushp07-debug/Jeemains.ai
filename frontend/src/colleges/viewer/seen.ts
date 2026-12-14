// Phase 40 (REQ-975): seen state per tab and per section, on the phone. A tab is seen after 2 s in front (or when tapped
// past). A section whose tabs are all seen marks its story seen, which turns its cover ring grey (39b's markStorySeen).
// Writes are batched: nothing is stored while a tab is in front; the batch is written on a section turn, on close and
// when the app goes to the background, so the cover behind the viewer does not re-render mid-story.
import { storage } from "@/src/utils/storage";
import { markStorySeen } from "../api";

const KEY = "witcards.colleges.tabs.seen";
let seen: Set<string> | null = null;
let dirty = false;
const load = (): Promise<Set<string>> => (seen ? Promise.resolve(seen) : storage.getItem(KEY, "").then((raw) => {
  if (!seen) { try { seen = new Set(raw ? (JSON.parse(String(raw)) as string[]) : []); } catch { seen = new Set(); } }
  return seen;
}));
export const loadTabSeen = load;
export const tabSeen = (cid: string, tabId: string) => !!seen?.has(`${cid}/${tabId}`);
/** Phase 42a: told of every tab that comes to the front (the story route fetches that section and the next one). */
export const tabSeenListeners = new Set<(cid: string, tabId: string) => void>();
export const tabFront = (cid: string, tabId: string) => tabSeenListeners.forEach((f) => f(cid, tabId));
export function markTabSeen(cid: string, tabId: string) {
  if (!seen) return;
  const k = `${cid}/${tabId}`;
  if (seen.has(k)) return;
  seen.add(k); dirty = true;
}
/** Stores the batch and greys the rings of sections now fully seen. */
export function flushSeen(cid: string, sections: { key: string; tabs: { id: string; kind: string }[] }[]) {
  if (!seen) return;
  sections.forEach((s) => { if (!s.tabs.some(loading) && s.tabs.every((t) => t.kind === "end" || seen!.has(`${cid}/${t.id}`))) markStorySeen(cid, s.key); });
  if (!dirty) return;
  dirty = false;
  void storage.setItem(KEY, JSON.stringify([...seen].slice(-6000)));
}
/** Phase 42a: the stand-in tab of a section not fetched yet (tabs.ts): never counts as seen or unseen. */
const loading = (t: { id: string }) => t.id.endsWith("-loading");
/** Where a reopened college resumes: its first section with an unseen tab (0 when all are seen). */
export function resumeAt(cid: string, sections: { tabs: { id: string; kind: string }[] }[]) {
  const k = sections.findIndex((s) => s.tabs.some((t) => t.kind !== "end" && !loading(t) && !tabSeen(cid, t.id)));
  return k < 0 ? 0 : k;
}
