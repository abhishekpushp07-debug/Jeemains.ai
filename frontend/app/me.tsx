// Me (pockets n + v, Revision 2: a screen opened from Home's profile button, not a tab): Guest, Look, Exam, back.
// Phase 3 (pockets r, s): a guest sees "Sign in / Create account"; signed in, the name, the masked number and the account rows.
import Constants from "expo-constants";
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { Linking, Platform, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { PrimaryButton } from "@/src/account/ui";
import { LogoMark } from "@/src/brand/Logo";
import { EXAM_OPTIONS } from "@/src/exam/examCopy";
import { GlassCard, PressScale, Segmented } from "@/src/glass/Glass";
import { soft, useExamHue } from "@/src/tint/tint";
import { SheetButton, SheetText, useWaterHue, WaterSheet, WaterWash } from "@/src/tint/water";
import { Icon, IconName } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { Look, usePrefs } from "@/src/prefs/PrefsProvider";
import * as N from "@/src/reminder/night";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

// Phase 109 (REQ-10908): the real app version (and native build number) plus the support contact
export const SUPPORT = "support@witcards.app";
export const VERSION = `${Constants.expoConfig?.version ?? "1.0.0"}${Constants.nativeBuildVersion ? ` (${Constants.nativeBuildVersion})` : ""}`;

export const LOOKS: { value: Look; label: string; icon: "system" | "moon" | "sun"; testID: string }[] = [
  { value: "system", label: "System", icon: "system", testID: "look-system" },
  { value: "light", label: "Light", icon: "sun", testID: "look-light" },
  { value: "dark", label: "Dark", icon: "moon", testID: "look-dark" },
];

export default function Me() {
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const router = useRouter();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/home"));
  const { colors } = useTheme();
  const { exam, setExam, look, setLook } = usePrefs();
  const compact = width < 370 || height < 760;
  const { account, signOut } = useAccount();
  const ex = useExamHue();
  const wHue = useWaterHue();

  return (
    <Screen testID="me-screen" opaque>
      <WaterWash inside />
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 18 : 20 }}>
        {/* Phase 34h: back and the title on a water-glass sheet (JEE water-teal, NEET pink-teal) */}
        <WaterSheet testID="me-sheet" style={styles.sheet}>
          <View style={styles.backRow}>
            <SheetButton testID="me-back" label="Back" icon="chevronLeft" onPress={back} />
          </View>
          <SheetText testID="me-title" variant="display" accessibilityRole="header">Me</SheetText>
        </WaterSheet>

        <GlassCard testID="me-profile-card" style={[styles.profile, compact && styles.profileCompact]} tint={wHue}>
          <View style={[styles.avatar, { borderColor: colors.hairline, backgroundColor: colors.surfaceTertiary }]}>
            <Icon name="me" size={26} color={colors.onSurface} />
          </View>
          <View style={styles.profileWords}>
            <T testID="me-name" variant="section" numberOfLines={1}>{account?.name ?? "Guest"}</T>
            {account ? <T testID="me-phone" variant="callout" tone="secondary">{account.phone_masked}</T> : null}
            <T testID="me-exam-line" variant="callout" tone="secondary">{exam ?? "JEE"} aspirant</T>
          </View>
        </GlassCard>

        {account ? (
          <GlassCard testID="me-account-card" style={styles.rows} tint={wHue}>
            <Row testID="me-change-name" icon="me" label="Change name" onPress={() => router.push("/rapid/player/me")} />
            <Row testID="me-change-pin" icon="lock" label="Change PIN" onPress={() => router.push("/change-pin")} />
            <Row testID="me-blocked-players" icon="shield" label="Blocked players" onPress={() => router.push("/blocked-players")} />
            <Row testID="me-sign-out" icon="logout" label="Sign out" onPress={() => void signOut()} />
            <Row testID="me-delete-account" icon="trash" label="Delete account" onPress={() => router.push("/delete-account")} last />
          </GlassCard>
        ) : (
          <View style={styles.guestCta}>
            <PrimaryButton testID="me-sign-in-button" label="Sign in / Create account" onPress={() => router.push("/entry")} accent={soft(ex)} />
            <T testID="me-guest-note" variant="caption" tone="tertiary" style={styles.center}>Everything works as a guest. An account keeps your progress on any phone.</T>
          </View>
        )}

        <Section title="Look" hint="System follows your phone.">
          <Segmented testID="me-look-switch" accessibilityLabel="Look" options={LOOKS} value={look} onChange={setLook} accent={wHue.stroke} />
        </Section>

        <Section title="Exam" hint="Home, Rank and Quiz follow it.">
          <Segmented testID="me-exam-switch" accessibilityLabel="Exam" options={EXAM_OPTIONS} value={exam} onChange={setExam} accent={wHue.stroke} />
        </Section>

        {account ? <NightReminder accent={wHue.stroke} /> : null}

        <LegalLinks id="me" />
      </ScrollView>
    </Screen>
  );
}

/** Privacy, Terms, deletion steps, Help & support and the version: on Me and on Settings (phase 120b, one copy). */
export function LegalLinks({ id }: { id: string }) {
  const router = useRouter();
  return <>
    <PressScale testID={`${id}-privacy-link`} accessibilityRole="link" accessibilityLabel="Privacy policy & account deletion" onPress={() => router.push("/privacy")} style={styles.privacy}>
      <T variant="callout" tone="secondary">Privacy policy & account deletion</T>
    </PressScale>
    <PressScale testID={`${id}-terms-link`} accessibilityRole="link" accessibilityLabel="Terms of use" onPress={() => router.push("/terms")} style={styles.terms}>
      <T variant="callout" tone="secondary">Terms of use</T>
    </PressScale>
    <PressScale testID={`${id}-delete-steps-link`} accessibilityRole="link" accessibilityLabel="Account deletion steps (web page)" onPress={() => void Linking.openURL(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/legal/delete-account.html`)} style={styles.terms}>
      <T variant="callout" tone="secondary">Account deletion steps</T>
    </PressScale>
    <PressScale testID={`${id}-support-link`} accessibilityRole="link" accessibilityLabel={`Support: ${SUPPORT}`} onPress={() => void Linking.openURL(`mailto:${SUPPORT}?subject=${encodeURIComponent(`Wit Cards ${VERSION}`)}`)} style={styles.terms}>
      <T variant="callout" tone="secondary">Help & support · {SUPPORT}</T>
    </PressScale>
    <View style={styles.footer}>
      <LogoMark size={20} />
      <T testID={`${id}-version`} variant="caption" tone="tertiary">Wit Cards · {VERSION}</T>
    </View>
  </>;
}

export function Row({ testID, icon, label, onPress, last }: { testID: string; icon: IconName; label: string; onPress: () => void; last?: boolean }) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress}
      style={[styles.row, !last && { borderBottomWidth: StyleSheet.hairlineWidth, borderBottomColor: colors.hairline }]}>
      <Icon name={icon} size={19} color={colors.iconMuted} />
      <T variant="label" style={{ flex: 1 }}>{label}</T>
      <Icon name="chevronRight" size={16} color={colors.iconMuted} />
    </PressScale>
  );
}

// Phase 71 (REQ-7107): opt-in night reminder - a local notification (default 9:30 pm) on this phone (nothing is sent to the server)
export function NightReminder({ accent }: { accent: string }) {
  const [on, setOn] = useState<"off" | "on">("off");
  const [perm, setPerm] = useState<N.Perm | null>(null);
  const [at, setAt] = useState<N.Time>("21:30");
  useEffect(() => { void N.isOn().then((v) => setOn(v ? "on" : "off")); void N.permission().then(setPerm); void N.time().then(setAt); }, []);
  const [webNote, setWebNote] = useState(false);
  const change = async (v: "off" | "on") => {
    if (v === "off") { await N.turnOff(); setOn("off"); return; }
    if (Platform.OS === "web") { setWebNote(true); return; } // local notifications exist only in the phone app
    let p = await N.permission();
    if (p === "undetermined" || p === "denied") p = await N.ask();
    setPerm(p);
    if (p === "granted") { await N.turnOn(at); setOn("on"); } else setOn("off");
  };
  const pick = async (t: N.Time) => { setAt(t); if (on === "on") await N.turnOn(t); };
  const blocked = perm === "blocked" && Platform.OS !== "web";
  return (
    <Section title="Night reminder" hint={webNote ? "Reminders work in the Wit Cards phone app (default 9:30 pm), not on the web." : blocked ? "Notifications are off for Wit Cards in your phone settings." : "A gentle nudge to revise today's cards. Only on this phone."}>
      <Segmented testID="me-night-reminder" accessibilityLabel="Night reminder" options={REMINDER_OPTIONS} value={on} onChange={(v) => void change(v)} accent={accent} />
      {on === "on" ? (
        <Segmented testID="me-night-reminder-time" accessibilityLabel="Reminder time" options={TIME_OPTIONS} value={at} onChange={(t) => void pick(t)} accent={accent} size="sm" />
      ) : null}
      {blocked ? (
        <PressScale testID="me-night-reminder-settings" accessibilityRole="button" accessibilityLabel="Open settings" onPress={() => void Linking.openSettings()} style={styles.privacy}>
          <T variant="callout" style={{ color: accent }}>Open settings</T>
        </PressScale>
      ) : null}
    </Section>
  );
}

const TIME_OPTIONS = N.TIMES.map((t) => ({ value: t, label: `${Number(t.slice(0, 2)) - 12}:${t.slice(3)} pm`, testID: `me-night-reminder-${t.replace(":", "")}` }));
const REMINDER_OPTIONS = [{ value: "off" as const, label: "Off", testID: "me-night-reminder-off" }, { value: "on" as const, label: "On", testID: "me-night-reminder-on" }];

export function Section({ title, hint, children }: { title: string; hint: string; children: React.ReactNode }) {
  return (
    <View style={styles.section}>
      <View style={styles.sectionHead}>
        <T variant="eyebrow" tone="tertiary">{title.toUpperCase()}</T>
        <T variant="caption" tone="tertiary" style={styles.hint}>{hint}</T>
      </View>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  backRow: { alignSelf: "flex-start" },
  sheet: { marginHorizontal: -8, marginBottom: 4, gap: 10, paddingVertical: 16 },
  profile: { marginTop: 20, flexDirection: "row", alignItems: "center", gap: 14, padding: 18 },
  profileCompact: { padding: 16 },
  rows: { marginTop: 14, paddingHorizontal: 16, paddingVertical: 2 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 52 },
  guestCta: { marginTop: 14, gap: 8 },
  center: { textAlign: "center" },
  privacy: { marginTop: 18, minHeight: 44, alignItems: "center", justifyContent: "center" },
  terms: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  avatar: { width: 52, height: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  profileWords: { flex: 1, gap: 2 },
  section: { marginTop: 28, gap: 12 },
  sectionHead: { gap: 4 },
  hint: { fontFamily: "Geist-400" },
  footer: { marginTop: 36, flexDirection: "row", alignItems: "center", gap: 8, opacity: 0.9 },
});
