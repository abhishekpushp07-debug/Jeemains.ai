import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import type { Story } from "./config";

// Which stories this phone has opened: a live story lights up again each new day (India time), a "Jaldi aa raha" one
// stays grey once opened until it goes live. Nothing personal: kept on the phone only.
const KEY = "stories.seen.v1";
const listeners = new Set<() => void>();
let seen: Record<string, string> = {};

const today = () => new Date(Date.now() + 5.5 * 3600_000).toISOString().slice(0, 10);
const stampOf = (story: Story) => (story.state === "soon" ? "soon" : today());
const emit = () => listeners.forEach(f => f());

storage.getItem<string>(KEY, "").then(raw => {
  try {
    const v = raw ? JSON.parse(raw) : null;
    if (v && typeof v === "object") { seen = { ...v, ...seen }; emit(); }
  } catch { /* an unreadable copy is simply forgotten */ }
});

export const isSeen = (marks: Record<string, string>, story: Story) => marks[story.id] === stampOf(story);

export function markSeen(story: Story) {
  const stamp = stampOf(story);
  if (seen[story.id] === stamp) return;
  seen = { ...seen, [story.id]: stamp };
  storage.setItem(KEY, JSON.stringify(seen));
  emit();
}

const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
const read = () => seen;
export const useSeen = () => useSyncExternalStore(subscribe, read, read);
