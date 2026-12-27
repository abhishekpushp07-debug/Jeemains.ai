// Phase 113: the first-time guide (REQ-11308: 3 cards, once, skippable) and the Match feel settings (REQ-11306/11307:
// haptics on by default, sounds OFF by default). Both live on the Match setup screen.
import { useEffect, useState } from "react";
import { Platform, Pressable, StyleSheet, View } from "react-native";

import { GlassCard, GlassSurface } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { setFeel, useFeel } from "@/src/match/state/feel";
import { COACH_KEY } from "@/src/match/ui/game/Overlays";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

export const GUIDE_KEY = "match.guide.v1";
const CARDS = [
  { t: "How to match", b: "Swipe the board: every tile slides until it meets a wall. Slide each fact into its own anchor (the solid pool). Ice blocks the way and melts as you play." },
  { t: "Levels", b: "Each level is a timed round with five lives. Clear it to move up; every chapter remembers its level. One undo and one hint per round." },
  { t: "Duels", b: "Below Play: Quick Match, or challenge a friend on your chapters and level. The server checks every round, so a duel is fair." },
];

/** shown once, the first time Match opens; Skip or the last card ends it for good (the in-round tips are skipped too) */
export function FirstGuide() {
  const [i, setI] = useState<number | null>(null);
  useEffect(() => { void storage.getItem<boolean>(GUIDE_KEY, false).then((seen) => { if (!seen) setI(0); }); }, []);
  if (i === null) return null;
  const done = () => { setI(null); void storage.setItem(GUIDE_KEY, true); void storage.setItem(COACH_KEY, true); };
  const last = i >= CARDS.length - 1;
  const c = CARDS[i];
  return (
    <View style={styles.wrap} testID="match-guide">
      <Pressable testID="match-guide-scrim" accessibilityLabel="Skip the guide" style={[StyleSheet.absoluteFill, styles.scrim]} onPress={done} />
      <GlassSurface kind="sheet" radius={26} style={styles.sheet}>
        <T variant="eyebrow" tone="tertiary">{`MATCH · ${i + 1} OF ${CARDS.length}`}</T>
        <T testID="match-guide-title" variant="title">{c.t}</T>
        <T variant="callout" tone="secondary">{c.b}</T>
        <GlossyCTA testID="match-guide-next" label={last ? "Let's play" : "Next"} onPress={() => (last ? done() : setI(i + 1))} />
        {last ? null : <Pressable testID="match-guide-skip" accessibilityRole="button" accessibilityLabel="Skip the guide" onPress={done} hitSlop={8} style={styles.skip}>
          <T variant="label" tone="secondary">Skip</T>
        </Pressable>}
      </GlassSurface>
    </View>
  );
}

function Toggle({ testID, label, on, onPress }: { testID: string; label: string; on: boolean; onPress: () => void }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={testID} accessibilityRole="switch" accessibilityLabel={label} accessibilityState={{ checked: on }} onPress={onPress} hitSlop={6}
      style={({ pressed }) => [styles.pill, { borderColor: on ? colors.text : colors.hairline, backgroundColor: colors.glassTop, opacity: pressed ? 0.75 : 1 }]}>
      <T variant="caption" style={{ color: colors.text }}>{`${label} · ${on ? "On" : "Off"}`}</T>
    </Pressable>
  );
}

/** the Match settings row: on the web there is no haptic or sound, so the row says so */
export function FeelSettings() {
  const f = useFeel();
  const { colors } = useTheme();
  return (
    <GlassCard radius={18} style={styles.feel}>
      <T variant="label" style={{ color: colors.text, flex: 1 }}>{Platform.OS === "web" ? "Feel (on phones)" : "Feel"}</T>
      <Toggle testID="match-feel-haptics" label="Haptics" on={f.haptics} onPress={() => setFeel("haptics", !f.haptics)} />
      <Toggle testID="match-feel-sounds" label="Sounds" on={f.sounds} onPress={() => setFeel("sounds", !f.sounds)} />
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  wrap: { position: "absolute", left: 0, right: 0, top: 0, bottom: 0, alignItems: "center", justifyContent: "center", padding: 16, zIndex: 20, elevation: 20 }, // above the Play dock
  scrim: { backgroundColor: "rgba(4,6,26,0.45)" },
  sheet: { padding: 20, gap: 10, width: "100%", maxWidth: 460 },
  skip: { alignSelf: "center", minHeight: 44, minWidth: 88, alignItems: "center", justifyContent: "center" },
  feel: { flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 14, paddingVertical: 8, minHeight: 52 },
  pill: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 12, minHeight: 36, justifyContent: "center", flexShrink: 0 },
});
