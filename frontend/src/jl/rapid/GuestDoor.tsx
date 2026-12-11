import React from "react";
import { StyleSheet } from "react-native";
import { useRouter } from "expo-router";
import { nameOf, useAuth } from "@/src/jl/auth";
import { T } from "@/src/jl/components/ui";
import { useGuestMode } from "@/src/jl/guestMode";
import { arena } from "@/src/jl/theme";
import { GoldTitle, Panel, RaisedButton } from "./arena";

// A guest (src/guestMode.ts) plays all of Rapid Fire except what needs an account: friends, gangs and a name of its
// own. Signing in or up is offered, never forced, and is a fresh start: the guest's games stay with its Guest number.
type Router = ReturnType<typeof useRouter>;
// Wit Cards' own sign-in screen (Me → Sign in / Create account); a guest's progress is saved into the new account.
export const signInFromGuest = (router: Router, signup = false) => router.push(signup ? { pathname: "/entry", params: { mode: "signup" } } : "/entry");

/** In place of friends and gangs, for a guest: what signing in brings, and the way there. */
export function StudentsOnly({ testID = "rf-students-only", title = "Gang & Friends", onLeave }: { testID?: string; title?: string; onLeave?: () => void }) {
  const router = useRouter();
  const go = (signup: boolean) => { onLeave?.(); signInFromGuest(router, signup); };
  return <Panel testID={testID} style={styles.card}>
    <GoldTitle size={22} center>{title}</GoldTitle>
    <T testID={`${testID}-note`} w="bold" size={13} color={arena.text} style={styles.center}>Friends, gangs aur apna naam sign in karke milte hain. Rapid Fire ke saare games aap abhi bhi khel sakte ho.</T>
    <RaisedButton testID={`${testID}-signin`} label="SIGN IN" icon="friends" height={54} onPress={() => go(false)} style={styles.stretch} />
    <RaisedButton testID={`${testID}-signup`} label="Create account" tone="wine" height={46} onPress={() => go(true)} style={styles.stretch} />
  </Panel>;
}

/** On a result: a guest is told how to put their own name on the leaderboard (signing up starts fresh). */
export function GuestNudge({ testID = "rf-guest-nudge" }: { testID?: string }) {
  const guest = useGuestMode(), router = useRouter(), { user } = useAuth();
  if (!guest) return null;
  return <Panel flat testID={testID} style={styles.card}>
    <T testID={`${testID}-title`} w="heavy" size={15} color={arena.gold} style={styles.center}>Sign up to put your own name on the leaderboard</T>
    <T testID={`${testID}-note`} size={12} color={arena.muted} style={styles.center}>Abhi aap {nameOf(user)} ho. Sign up karne par aapki progress aapke account mein save ho jaati hai.</T>
    <RaisedButton testID={`${testID}-signup`} label="SIGN UP" height={48} onPress={() => signInFromGuest(router, true)} style={styles.stretch} />
  </Panel>;
}

const styles = StyleSheet.create({
  card: { alignItems: "center", gap: 10, padding: 16 },
  center: { textAlign: "center" }, stretch: { alignSelf: "stretch" },
});
