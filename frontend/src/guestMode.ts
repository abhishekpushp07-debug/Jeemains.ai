import { useSyncExternalStore } from "react";

/** Rapid Fire guests (backend/rf_guest.py; the owner, 7 Dec 2026: Rapid Fire never asks anyone to sign in).
 *  A guest has no JEELIVE.AI account and is "Guest N" everywhere; its player id starts with "guest-". Whether the
 *  player in front is a guest is kept here as well as in the account (src/auth.tsx), so the navigators and the helpers
 *  that run in the background can tell without listening to the whole account. */
export const GUEST_PREFIX = "guest-";
export const isGuestId = (id?: string | null) => typeof id === "string" && id.startsWith(GUEST_PREFIX);
/** A student's player id, or undefined for a guest: what friends, gangs and the challenge inbox are read with. */
export const studentId = (id?: string | null) => (id && !isGuestId(id) ? id : undefined);

let on = false;
const listeners = new Set<() => void>();
export function setGuestMode(next: boolean) {
  if (on === next) return;
  on = next;
  listeners.forEach(listener => listener());
}
export const guestNow = () => on;
const subscribe = (listener: () => void) => { listeners.add(listener); return () => { listeners.delete(listener); }; };
export const useGuestMode = () => useSyncExternalStore(subscribe, guestNow, guestNow);

/** A guest's home: the Rapid Fire lobby. */
export const GUEST_HOME = "/(tabs)/rapid" as const;
/** Rank for a guest (the owner, 17 Dec 2026: Rank, like Quiz, with no sign-up): the Rank tab, opened from the sign-in screen's Rank portal. */
export const GUEST_RANK = "/(tabs)/rank" as const;
// A guest plays Rapid Fire and uses Rank: Rapid Fire's lobby and games, the Rank tab, the sign-in screen (to become a
// student), PIN help, the policies and the cards kept for no line. Friend challenges, gangs and match rooms need an account.
const GUEST_ROUTES = ["rapid", "entry", "forgot-pin", "privacy", "offline"];
const STUDENT_PARTS = ["challenge", "gang", "room"];
/** The tabs a guest may open: Rapid Fire and Rank (the rest need an account). */
export const guestAllowsTab = (name: string) => name === "rapid" || name === "rank";
export const guestAllows = (segments: string[]) => !segments.length
  || (segments[0] === "(tabs)" ? guestAllowsTab(segments[1] || "")
    : GUEST_ROUTES.includes(segments[0]) && !(segments[0] === "rapid" && STUDENT_PARTS.includes(segments[1] || "")));
/** The same rule by a navigator's route name ("index", "(tabs)", "rapid/duel", "rapid/gang/[gid]"). */
export const guestAllowsRoute = (name: string) => {
  const [first, second] = name.split("/");
  return name === "index" || name === "(tabs)" || (GUEST_ROUTES.includes(first) && !(first === "rapid" && STUDENT_PARTS.includes(second || "")));
};
