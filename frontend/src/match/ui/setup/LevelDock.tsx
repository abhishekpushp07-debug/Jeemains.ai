// Phase 94a (REQ-9406..9410): the level dock floating over the chapter list: the level and its tier, -/+ steps, the
// droplet slider, the one line explaining the default, and Play (disabled until a chapter is chosen). It is the
// screen's one live-blur glass surface (a large floating bar, as the tab bar); nothing in the list blurs.
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassSurface, PressScale } from "@/src/glass/Glass";
import { GlossOverlay } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA } from "@/src/kit/feedback";
import { clampLevel } from "@/src/match/state/levels";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { LevelSlider } from "./LevelSlider";
import { tierOf } from "./subjects";

export function LevelDock({ level, onLevel, note, count, onPlay, onPick, onHeight, extra, max }: {
  level: number; onLevel: (v: number) => void; note: string; count: number; onPlay: () => void; onHeight: (h: number) => void; extra?: React.ReactNode; // phase 96b: the duel entries, below Play
  /** Phase 138 (REQ-13819): with no chapter chosen, "Pick a chapter to play" opens the chapter chooser */
  onPick?: () => void;
  /** phase 104: a round plays at most this many chapters (the server's limit); above it Play says so instead of failing */
  max?: number;
}) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const tier = tierOf(level);
  return (
    <View pointerEvents="box-none" style={[styles.wrap, { paddingBottom: insets.bottom + 10 }]} onLayout={(e) => onHeight(e.nativeEvent.layout.height)}>
      <GlassSurface testID="match-dock" kind="sheet" busy radius={28} style={[styles.dock, { backgroundColor: colors.surface }]}>{/* Phase 138 (REQ-13818): an opaque base, so nothing scrolled under the dock shows through */}
        <View style={styles.top}>
          <View style={{ flex: 1 }}>
            <View style={styles.valueRow}>
              <T variant="eyebrow" style={{ color: colors.textTertiary }}>LEVEL</T>
              <T testID="match-level-value" accessibilityLabel={`Level ${level}`} style={[styles.value, { color: colors.text }]}>{String(level)}</T>
              <View testID="match-level-tier" style={[styles.tier, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
                <T variant="caption" style={{ color: colors.text }}>{tier.name}</T>
              </View>
            </View>
          </View>
          <Step testID="match-level-minus" label="Level down" sign="minus" onPress={() => onLevel(clampLevel(level - 1))} off={level <= 1} />
          <Step testID="match-level-plus" label="Level up" sign="plus" onPress={() => onLevel(clampLevel(level + 1))} off={level >= 100} />
        </View>
        <LevelSlider value={level} onChange={onLevel} />
        <T testID="match-level-note" variant="caption" numberOfLines={2} style={{ color: colors.textSecondary, minHeight: 16 }}>{note}</T>
        <GlossyCTA testID="match-play" icon="bolt" disabled={(!count && !onPick) || (max !== undefined && count > max)} onPress={count ? onPlay : () => onPick?.()}
          label={max !== undefined && count > max ? `Pick up to ${max} chapters` : count ? `Play ${count} chapter${count === 1 ? "" : "s"}` : "Pick a chapter to play"} />
        {extra}
      </GlassSurface>
    </View>
  );
}

/** A round glass -/+ step (44 pt). */
function Step({ testID, label, sign, onPress, off }: { testID: string; label: string; sign: "minus" | "plus"; onPress: () => void; off: boolean }) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ disabled: off }} disabled={off} onPress={onPress}
      style={[styles.step, { borderColor: colors.hairline, backgroundColor: colors.glassTop, opacity: off ? 0.45 : 1 }]}>
      <GlossOverlay radius={22} />
      {sign === "plus" ? <Icon name="plus" size={18} color={colors.text} strokeWidth={2} /> : <View style={[styles.minus, { backgroundColor: colors.text }]} />}
    </PressScale>
  );
}

const styles = StyleSheet.create({
  wrap: { position: "absolute", left: 0, right: 0, bottom: 0, paddingHorizontal: 10 },
  dock: { paddingHorizontal: 16, paddingTop: 14, paddingBottom: 14, gap: 8, maxWidth: 560, width: "100%", alignSelf: "center" },
  top: { flexDirection: "row", alignItems: "center", gap: 10 },
  valueRow: { flexDirection: "row", alignItems: "center", gap: 10 },
  value: { fontFamily: "Geist-600", fontSize: 30, lineHeight: 36, letterSpacing: -0.8, fontVariant: ["tabular-nums"], minWidth: 44 },
  tier: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 10, minHeight: 24, justifyContent: "center" },
  step: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  minus: { width: 14, height: 2, borderRadius: 1 },
});
