import React from "react";
import { StyleSheet, View } from "react-native";
import { useAuth } from "@/src/auth";
import { Button, ErrorBox, Icon, Press, T } from "@/src/components/ui";
import { BrandMark } from "@/src/components/BrandMark";
import { AuthShell } from "@/src/components/auth/AuthShell";
import { QuizDoor } from "@/src/components/auth/QuizDoor";
import { OfflineDoor } from "@/src/offline/door";
import { WEB_DESKTOP } from "@/src/arenaMode";
import { websiteHomeUrl, websiteSignIn } from "@/src/api/client";
import { isRoomPath } from "@/src/rapid/social";
import { colors, space } from "@/src/theme";

/** The browser arena's sign-in screen (website contract v2, point 1): no number or PIN here. Play at once as a guest
 *  (Quiz), or sign in on jeelive.ai and come straight back as yourself (point 12). */
export function ArenaDoor({ next }: { next?: string }) {
  const { sessionError, checkSession } = useAuth();
  const room = isRoomPath(next);
  const back = "/api/arena" + (room ? next : "/rapid");
  return <AuthShell testID="entry-screen">
    {WEB_DESKTOP ? <Press testID="entry-back-website" accessibilityRole="link" accessibilityLabel="Back to jeelive.ai"
      onPress={() => window.location.assign(websiteHomeUrl())} style={styles.back}>
      <Icon name="arrow-left" size={18} color={colors.brandText} />
      <T testID="entry-back-website-label" size={13} w="bold" color={colors.brandText}>Back to jeelive.ai</T>
    </Press> : null}
    <View style={styles.intro}>
      <BrandMark testID="entry-brand" />
      <T testID="entry-eyebrow" size={11} w="bold" color={colors.brandText} style={styles.eyebrow}>RAPID FIRE · ONE ACCOUNT</T>
      <T testID="entry-title" size={30} w="heavy">{room ? "Take your seat." : "Play Rapid Fire."}</T>
      <T testID="entry-description" size={14} color={colors.muted}>{room
        ? "Sign in on JEELIVE.AI to take your seat in this match, or play as a guest."
        : "Play now as a guest, or sign in on JEELIVE.AI to put your own name on the leaderboard."}</T>
    </View>
    <QuizDoor />
    {sessionError ? <ErrorBox testID="entry-session-error" error={sessionError} retry={checkSession} /> : null}
    {sessionError ? <OfflineDoor note="Internet nahi hai? Phone par rakhe cards se Rapid Fire khel sakte ho." /> : null}
    <Button testID="entry-website-signin" label="Sign in on JEELIVE.AI" icon="arrow-right" onPress={() => websiteSignIn("login", back)} />
    <Press testID="entry-website-signup" accessibilityRole="link" onPress={() => websiteSignIn("signup", back)} style={styles.link}>
      <T testID="entry-website-signup-label" size={13} w="bold" color={colors.brandText}>New here? Create your JEELIVE.AI account</T>
    </Press>
    <T testID="entry-sync-note" size={12} w="medium" color={colors.muted} style={styles.center}>Your coins, diamonds, friends and gangs are the same as in the app.</T>
  </AuthShell>;
}

const styles = StyleSheet.create({
  intro: { gap: space.sm }, eyebrow: { letterSpacing: 1.5, marginTop: space.sm }, center: { textAlign: "center" },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  back: { flexDirection: "row", alignItems: "center", gap: space.xs, alignSelf: "flex-start", minHeight: 44, paddingRight: space.sm },
});
