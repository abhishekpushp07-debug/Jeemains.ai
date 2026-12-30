// Phase 120b (REQ-12015): Settings in one place - Look, exam, Match haptics / sounds, Rapid Fire sounds, the night
// reminder, account (Change PIN, Delete account), Privacy, Terms, Help & support and the version. Every item reuses the
// existing logic (Me's sections and links, Match's setFeel, Rapid Fire's setSoundPrefs); nothing is duplicated.
import { useRouter } from "expo-router";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { LegalLinks, LOOKS, NightReminder, Row, Section } from "@/app/me";
import { useAccount } from "@/src/account/AccountProvider";
import { EXAM_OPTIONS } from "@/src/exam/examCopy";
import { GlassCard, Segmented } from "@/src/glass/Glass";
import { setSoundPrefs, useSoundPrefs } from "@/src/jl/sfx";
import { Screen } from "@/src/layout/Screen";
import { AfterPaint } from "@/src/kit/AfterPaint";
import { setFeel, useFeel } from "@/src/match/state/feel";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { SheetButton, SheetText, useWaterHue, WaterSheet, WaterWash } from "@/src/tint/water";
import { T } from "@/src/type/Text";

const onOff = (id: string) => [{ value: "off" as const, label: "Off", testID: `${id}-off` }, { value: "on" as const, label: "On", testID: `${id}-on` }];
const v = (b: boolean) => (b ? "on" : "off") as "on" | "off";

export default function Settings() {
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const router = useRouter();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/home"));
  const { exam, setExam, look, setLook } = usePrefs();
  const { account } = useAccount();
  const wHue = useWaterHue();
  const feel = useFeel(), rfs = useSoundPrefs();
  const compact = width < 370 || height < 760;
  return (
    <Screen testID="settings-screen" opaque>
      <WaterWash inside />
      <ScrollView showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 18 : 20, width: "100%", maxWidth: 640, alignSelf: "center" }}>
        <WaterSheet testID="settings-sheet" style={styles.sheet}>
          <View style={styles.backRow}><SheetButton testID="settings-back" label="Back" icon="chevronLeft" onPress={back} /></View>
          <SheetText testID="settings-title" variant="display" accessibilityRole="header">Settings</SheetText>
        </WaterSheet>

        <Section title="Look" hint="System follows your phone.">
          <Segmented testID="settings-look-switch" accessibilityLabel="Look" options={LOOKS.map((o) => ({ ...o, testID: `settings-${o.testID}` }))} value={look} onChange={setLook} accent={wHue.stroke} />
        </Section>
        <Section title="Exam" hint="Home, Rank and Quiz follow it.">
          <Segmented testID="settings-exam-switch" accessibilityLabel="Exam" options={EXAM_OPTIONS.map((o) => ({ ...o, testID: `settings-exam-${String(o.value).toLowerCase()}` }))} value={exam} onChange={setExam} accent={wHue.stroke} />
        </Section>
        {/* Phase 133c (REQ-13343): title, Look and Exam paint first; the rest follows next frame on a fixed-height placeholder */}
        <AfterPaint fallback={<View style={{ minHeight: 720 }} />}>
        <Section title="Match" hint="Haptics on every move; sounds are off unless you turn them on.">
          <T variant="caption" tone="secondary">Haptics</T>
          <Segmented testID="settings-match-haptics" accessibilityLabel="Match haptics" options={onOff("settings-match-haptics")} value={v(feel.haptics)} onChange={(x) => setFeel("haptics", x === "on")} accent={wHue.stroke} />
          <T variant="caption" tone="secondary">Sounds</T>
          <Segmented testID="settings-match-sounds" accessibilityLabel="Match sounds" options={onOff("settings-match-sounds")} value={v(feel.sounds)} onChange={(x) => setFeel("sounds", x === "on")} accent={wHue.stroke} />
        </Section>
        <Section title="Rapid Fire sounds" hint="Card sounds (the All India card) and game sounds (answers, clock, wins). The silent switch always wins.">
          <T variant="caption" tone="secondary">Card sounds</T>
          <Segmented testID="settings-rf-card-sound" accessibilityLabel="Card sounds" options={onOff("settings-rf-card-sound")} value={v(rfs.card)} onChange={(x) => setSoundPrefs({ card: x === "on" })} accent={wHue.stroke} />
          <T variant="caption" tone="secondary">Game sounds</T>
          <Segmented testID="settings-rf-game-sound" accessibilityLabel="Game sounds" options={onOff("settings-rf-game-sound")} value={v(rfs.game)} onChange={(x) => setSoundPrefs({ game: x === "on" })} accent={wHue.stroke} />
        </Section>
        {account ? <NightReminder accent={wHue.stroke} /> : null}
        {account ? (
          <GlassCard testID="settings-account-card" style={styles.rows} tint={wHue}>
            <Row testID="settings-change-pin" icon="lock" label="Change PIN" onPress={() => router.push("/change-pin")} />
            <Row testID="settings-delete-account" icon="trash" label="Delete account" onPress={() => router.push("/delete-account")} last />
          </GlassCard>
        ) : null}
        <LegalLinks id="settings" />
        </AfterPaint>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  backRow: { alignSelf: "flex-start" },
  sheet: { marginHorizontal: -8, marginBottom: 4, gap: 10, paddingVertical: 16 },
  rows: { marginTop: 28, paddingHorizontal: 16, paddingVertical: 2 },
});
