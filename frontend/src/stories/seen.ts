import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import type { Story } from "./config";
import { clockKnown, editionNow, onClockKnown } from "./edition";

// Which stories this phone has opened, for each 12-hour edition (src/stories/edition.ts): every ring, "Jaldi aa raha"
// ones too, lights up again in a new edition. The mark also holds the story's state, so a story the owner turns from
// "Jaldi aa raha" to live is new at once; a new name alone changes nothing. Nothing personal: kept on the phone only.
const KEY = "stories.seen.v2";
const listeners = new Set<() => void>();
let seen: Record<string, string> = {};

const stampOf = (story: Story, edition: number) => `${edition}:${story.state}`;
const emit = () => listeners.forEach(f => f());

storage.getItem<string>(KEY, "").then(raw => {
  try {
    const v = raw ? JSON.parse(raw) : null;
    if (v && typeof v === "object") { seen = { ...v, ...seen }; emit(); }
  } catch { /* an unreadable copy is simply forgotten */ }
});

export const isSeen = (marks: Record<string, string>, story: Story, edition: number) => marks[story.id] === stampOf(story, edition);

// A story opened before our server's time is known (a new phone whose clock is wrong, in its first seconds) was
// marked with this phone's own edition; it is marked again with the right edition as soon as the time is known.
const early = new Map<string, Story>();
onClockKnown(() => {
  const list = [...early.values()];
  early.clear();
  list.forEach(s => markSeen(s, editionNow()));
});

export function markSeen(story: Story, edition: number) {
  if (!clockKnown()) early.set(story.id, story);
  const stamp = stampOf(story, edition);
  if (seen[story.id] === stamp) return;
  seen = { ...seen, [story.id]: stamp };
  storage.setItem(KEY, JSON.stringify(seen));
  emit();
}

const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
const read = () => seen;
export const useSeen = () => useSyncExternalStore(subscribe, read, read);
