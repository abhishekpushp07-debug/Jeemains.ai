// Phase 23: the ported arena's account hook, read from Wit Cards' own account (src/account) and prefs. A guest is
// "guest-<id>" so the ported screens can tell (src/jl/guestMode.ts); friends and gangs are for signed-in students.
import { useEffect, useMemo } from "react";

import { useAccount } from "@/src/account/AccountProvider";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { setWho } from "./api/client";
import { setExam } from "./exam";
import { GUEST_PREFIX, setGuestMode } from "./guestMode";

export type User = { id: string; name: string; role: string; display_name?: string | null };
/** The name the arena shows: the account's name, or "Guest" for a guest. */
export const nameOf = (u?: Pick<User, "display_name"> | null) => (typeof u?.display_name === "string" && u.display_name.trim()) || "Guest";

export function useAuth() {
  const { account, token, guestId, ready } = useAccount();
  const { exam } = usePrefs();
  setWho({ token, guestId });
  setExam(exam ?? "JEE");
  const signedIn = !!(token && account);
  useEffect(() => { setGuestMode(!signedIn); }, [signedIn]);
  const user = useMemo<User | null>(() => (!ready ? null : signedIn
    ? { id: `acct-${account!.phone_masked}`, name: account!.name, display_name: account!.name, role: "student" }
    : guestId ? { id: GUEST_PREFIX + guestId, name: "Guest", display_name: null, role: "guest" } : null), [ready, signedIn, account, guestId]);
  return { user, ready };
}
