// Which website this phone's account is on: our server says it in X-JL-Site on every answer it relays (backend
// jl_sites.py). "neetlive" for an account signed in or made in the app's NEET section, "jeelive" for every other (and a
// NEET student already on a jeelive.ai account stays "jeelive"). Kept on the phone, so a cold start (offline too) shows
// that account's screens at once; forgotten at sign-out (src/api/client.ts resetSessionHandle).
import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";

export type AccountSite = "jeelive" | "neetlive";
const KEY = "jl_site";
let site: AccountSite | null = null;
let told = false; // an answer has said it this run: the kept value read late never overrides it
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(l => { try { l(); } catch { /* a listener's trouble is its own */ } });
const valid = (v: unknown): AccountSite | null => (v === "neetlive" || v === "jeelive" ? v : null);

void Promise.resolve(storage.getItem<string | null>(KEY, null)).then(kept => {
  const v = valid(kept);
  if (!told && v && v !== site) { site = v; emit(); }
}, () => {});

/** What an answer said (null: the session ended, nothing is known until the next answer). */
export function noteAccountSite(v: string | null) {
  const next = valid(v);
  told = true;
  if (next === site) return;
  site = next;
  void Promise.resolve(next ? storage.setItem(KEY, next) : storage.removeItem(KEY)).catch(() => {});
  emit();
}

export const accountSite = () => site;
/** The account is NeetLive's: NEET's tests, results and All India NEET series come from there. */
export const neetAccount = () => site === "neetlive";
const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l); }; };
export const useAccountSite = () => useSyncExternalStore(subscribe, accountSite, accountSite);
