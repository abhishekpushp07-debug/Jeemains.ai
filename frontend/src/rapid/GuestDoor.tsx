import React from "react";
import { StyleSheet } from "react-native";
import { useRouter } from "expo-router";
import { nameOf, useAuth } from "@/src/auth";
import { T } from "@/src/components/ui";
import { useGuestMode } from "@/src/guestMode";
import { ARENA } from "@/src/arenaMode";
import { websiteSignIn } from "@/src/api/client";
import { ARENA_NEET } from "@/src/witcircle/arenaExam";
import { arena } from "@/src/theme";
import { GoldTitle, Panel, RaisedButton } from "./arena";

// A guest (src/guestMode.ts) plays all of Rapid Fire except what needs an account: friends, gangs and a name of its
// own. Signing in or up is offered, never forced; the guest's play then moves to the account (backend/wc_guest_move.py).
type Router = ReturnType<typeof useRouter>;
// In the browser arena signing in and up happen on jeelive.ai itself, and the student comes straight back (contract v2).
export const signInFromGuest = (router: Router, signup = false) => (ARENA ? websiteSignIn(signup ? "signup" : "login")
  : router.push(signup ? { pathname: "/entry", params: { mode: "signup" } } : "/entry"));

/** In place of friends and gangs, for a guest: what signing in brings, and the way there. */
export function StudentsOnly({ testID = "rf-students-only", title = "Gang & Friends", onLeave }: { testID?: string; title?: string; onLeave?: () => void }) {
  const router = useRouter();
  const go = (signup: boolean) => { onLeave?.(); signInFromGuest(router, signup); };
  // The NEET browser arena has no sign-in yet (src/witcircle/arenaExam.ts): friends and gangs are the app's there.
  return <Panel testID={testID} style={styles.card}>
    <GoldTitle size={22} center>{title}</GoldTitle>
    <T testID={`${testID}-note`} w="bold" size={13} color={arena.text} style={styles.center}>{ARENA_NEET
      ? "Friends, gangs aur apna naam app mein sign in karke milte hain. Rapid Fire ke saare games aap yahan bhi khel sakte ho."
      : "Friends, gangs aur apna naam sign in karke milte hain. Rapid Fire ke saare games aap abhi bhi khel sakte ho."}</T>
    {ARENA_NEET ? null : <>
      <RaisedButton testID={`${testID}-signin`} label="SIGN IN" icon="friends" height={54} onPress={() => go(false)} style={styles.stretch} />
      <RaisedButton testID={`${testID}-signup`} label="Create account" tone="wine" height={46} onPress={() => go(true)} style={styles.stretch} />
    </>}
  </Panel>;
}

/** On a result: a guest is told how to put their own name on the leaderboard (signing up starts fresh). */
export function GuestNudge({ testID = "rf-guest-nudge" }: { testID?: string }) {
  const guest = useGuestMode(), router = useRouter(), { user } = useAuth();
  if (!guest || ARENA_NEET) return null; // the NEET browser arena: the result's app card says it instead (./GetTheApp.tsx)
  return <Panel flat testID={testID} style={styles.card}>
    <T testID={`${testID}-title`} w="heavy" size={15} color={arena.gold} style={styles.center}>Sign up to put your own name on the leaderboard</T>
    <T testID={`${testID}-note`} size={12} color={arena.muted} style={styles.center}>Abhi aap {nameOf(user)} ho. Sign in ya sign up karte hi yeh khel (XP, coins, revision cards) aapke account mein aa jaata hai.</T>
    <RaisedButton testID={`${testID}-signup`} label="SIGN UP" height={48} onPress={() => signInFromGuest(router, true)} style={styles.stretch} />
  </Panel>;
}

const styles = StyleSheet.create({
  card: { alignItems: "center", gap: 10, padding: 16 },
  center: { textAlign: "center" }, stretch: { alignSelf: "stretch" },
});
