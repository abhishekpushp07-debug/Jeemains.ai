import React from "react";
import { StyleSheet, View, useWindowDimensions } from "react-native";
import { useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { IconName, Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors, radius, space } from "@/src/theme";
import { fmtClock } from "@/src/navigation";

/** CRED-style 2×2 grid: soft hairline tiles, icon in a circle, caps label, value with chevron. `chip`: a small caps word
 *  over the name ("JEE MAIN"); `ribbon`: a red band across the top right corner ("COMING SOON"); `ribbonTone: "pink"`:
 *  that band in baby pink with blood-red words (JEE Main's "HIGH CHANCE" boxes). `onPress` in place of
 *  opening `to`; `wrap`: the value may take two lines. (`prefix` / `testID`: the JEE Main page's own boxes.)
 *  `glass` (Home only): each tile a frosted glass card with a faint baby-pink haze in its top-left corner; nothing else changes. */
export type GridItem = { id: string; icon: IconName; label: string; value: string; badge?: string; chip?: string; ribbon?: string; ribbonTone?: "pink"; to: string; onPress?: () => void; wrap?: boolean };
export function ExamGrid({ items, prefix = "home-tile", testID = "home-exam-grid", glass = false }: { items: GridItem[]; prefix?: string; testID?: string; glass?: boolean }) {
  const router = useRouter();
  const narrow = useWindowDimensions().width < 360;
  const rows = Array.from({ length: Math.ceil(items.length / 2) }, (_, r) => items.slice(r * 2, r * 2 + 2));
  return <View testID={testID} style={styles.grid}>
    {rows.map((row, r) => <View key={r} style={styles.gridRow}>
      {row.map(it => <Press key={it.id} testID={`${prefix}-${it.id}`} onPress={() => (it.onPress ? it.onPress() : router.push(it.to as any))} accessibilityLabel={[it.chip, it.label, it.value, it.ribbon].filter(Boolean).join(". ")} scaleTo={0.97} style={[styles.tilePress, glass && styles.glassPress]}>
        <LinearGradient colors={glass ? [colors.custom_glassTileFrom, colors.custom_glassTileTo] : [colors.custom_chipFrom, colors.custom_chipTo]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }}
          style={[styles.tile, narrow && styles.tileNarrow, (!!it.ribbon || glass) && styles.clip, glass && styles.glassTile]}>
          {glass ? <GlassLayers testID={`${prefix}-${it.id}-glass`} /> : null}
          <View style={styles.tileTop}>
            <View style={[styles.tileIcon, narrow && styles.tileIconNarrow]}><Glyph name={it.icon} size={narrow ? 22 : 26} color={colors.onSurface} stroke={1.4} /></View>
            {it.badge ? <LinearGradient testID={`${prefix}-${it.id}-badge`} colors={[colors.custom_chipFrom, colors.custom_successSoft]} start={{ x: 0, y: 0.5 }} end={{ x: 1, y: 0.5 }} style={styles.badge}>
              <T testID={`${prefix}-${it.id}-badge-label`} w="bold" size={10} color={colors.success} style={{ letterSpacing: 1.2 }}>{it.badge}</T>
            </LinearGradient> : null}
          </View>
          <View style={{ flex: 1 }} />
          {it.chip ? <T testID={`${prefix}-${it.id}-chip`} w="heavy" size={narrow ? 9.5 : 10} color={colors.custom_chipBlood} style={styles.chipWord} numberOfLines={1}>{it.chip}</T> : null}
          {/* A long name ("STUDENT CHOICE") is set a little smaller, so it stays on one line in half a screen; a longer one
              ("2027 JAN ATTEMPT") smaller still. */}
          <T testID={`${prefix}-${it.id}-title`} w="heavy" size={it.label.length > 16 ? (narrow ? 10.5 : 12.5) : it.label.length > 14 ? (narrow ? 11.5 : 14) : (narrow ? 15 : 17) - (it.label.length > 11 ? 3 : 0)} color={colors.custom_royalMaroon} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.8}
            style={it.label.length > 11 ? styles.longName : styles.examName}>{it.label}</T>
          <View style={styles.valueRow}>
            <T testID={`${prefix}-${it.id}-description`} w="semibold" size={it.wrap ? (narrow ? 11 : 12) : narrow ? 12.5 : 13.5} color={colors.muted} numberOfLines={it.wrap ? 2 : 1}
              adjustsFontSizeToFit={!it.wrap} minimumFontScale={0.8} style={{ flexShrink: 1 }}>{it.value}</T>
            <Glyph name="chevron-right" size={15} color={colors.muted} />
          </View>
          {it.ribbon && it.ribbonTone === "pink" ? <LinearGradient testID={`${prefix}-${it.id}-ribbon`} pointerEvents="none" colors={[colors.custom_hcPink, colors.custom_hcRose, colors.custom_hcPink]}
            start={{ x: 0, y: 0.5 }} end={{ x: 1, y: 0.5 }} style={[styles.ribbon, narrow && styles.ribbonNarrow, styles.ribbonPink]}>
            <T w="heavy" size={narrow ? 8 : 9.5} color={colors.custom_hcBlood} style={narrow ? styles.ribbonWordNarrow : styles.ribbonWord} numberOfLines={1}>{it.ribbon}</T>
          </LinearGradient> : it.ribbon ? <View testID={`${prefix}-${it.id}-ribbon`} pointerEvents="none" style={[styles.ribbon, narrow && styles.ribbonNarrow]}>
            <T w="heavy" size={it.ribbon.length > 14 ? (narrow ? 7 : 8.5) : narrow ? 8 : 9.5} color={colors.custom_chipBloodInk}
              style={it.ribbon.length > 14 ? styles.ribbonWordLong : narrow || it.ribbon.length > 11 ? styles.ribbonWordNarrow : styles.ribbonWord} numberOfLines={1}>{it.ribbon}</T>
          </View> : null}
        </LinearGradient>
      </Press>)}
    </View>)}
  </View>;
}

/** The glass on a Home tile, behind its content: the baby-pink haze forming in the top-left corner, then the gloss on the
 *  upper part of the pane. Both are see-through and never take a touch. */
function GlassLayers({ testID }: { testID: string }) {
  return <>
    <LinearGradient testID={testID} pointerEvents="none" colors={[colors.custom_glassTileHaze, colors.custom_glassTileHazeSoft, colors.custom_glassTileHazeClear]}
      locations={[0, 0.35, 0.62]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    <LinearGradient pointerEvents="none" colors={[colors.custom_glassTileGloss, colors.custom_glassTileClear]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.glassGloss} />
  </>;
}

/** "For you" row: soft grey circles with hairline icons and an optional black caps badge. */
export type CircleItem = { id: string; icon: IconName; label: string; badge?: string; onPress: () => void; testID: string; badgeTestID?: string };
export function ForYou({ items }: { items: CircleItem[] }) {
  return <View testID="home-for-you" style={styles.circles}>
    {items.map(it => <Press key={it.id} testID={it.testID} onPress={it.onPress} accessibilityLabel={it.label.replace("\n", " ") + (it.badge ? `, ${it.badge}` : "")} scaleTo={0.94} style={styles.circleItem}>
      <View style={styles.circle}>
        <Glyph name={it.icon} size={28} color={colors.onSurface} stroke={1.4} />
        {it.badge ? <View style={styles.circleBadge}><T testID={it.badgeTestID} w="bold" size={9.5} color={colors.onSurfaceInverse} style={{ letterSpacing: 0.8 }} numberOfLines={1}>{it.badge}</T></View> : null}
      </View>
      <T size={13} w="medium" color={colors.onSurface} style={styles.circleLabel} numberOfLines={2}>{it.label}</T>
    </Press>)}
  </View>;
}

/** Bill-style continue card: grey band on top, black action on the right with a small caps due line. */
export function ContinueCard({ attempt, onPress }: { attempt: any; onPress: () => void }) {
  const left = attempt.remaining_seconds ? fmtClock(Math.round(attempt.remaining_seconds)) + " left" : "";
  return <Press testID="home-continue-attempt" onPress={onPress} accessibilityLabel={`Resume ${attempt.title}`} scaleTo={0.985} style={styles.bill}>
    <View style={styles.band}>
      <Glyph name="check-circle-outline" size={15} color={colors.success} />
      <T size={12.5} color={colors.custom_softText} numberOfLines={1} style={{ flexShrink: 1 }}>your answers are saved · pick up where you left</T>
    </View>
    <View style={styles.billRow}>
      <View style={styles.billIcon}><Glyph name="clipboard-text-outline" size={22} color={colors.onSurface} stroke={1.5} /></View>
      <View style={{ flex: 1, gap: 2 }}>
        <T w="semibold" size={15} numberOfLines={1}>{attempt.title}</T>
        <T size={12.5} color={colors.muted} numberOfLines={1}>{attempt.saved_answers}/{attempt.count} saved</T>
      </View>
      <View style={{ alignItems: "center", gap: 6 }}>
        <View testID="home-continue-resume" style={styles.resume}><T w="bold" size={14} color={colors.onSurfaceInverse}>Resume</T></View>
        {left ? <T w="bold" size={9.5} color={colors.custom_timerAmber} style={{ letterSpacing: 1.2 }}>{left.toUpperCase()}</T> : null}
      </View>
    </View>
  </Press>;
}

/** Explore pills: lowercase labels with small coloured hairline icons. */
export type ChipItem = { id: string; icon: IconName; label: string; tint: string; onPress: () => void };
export function ExploreChips({ items }: { items: ChipItem[] }) {
  return <View testID="home-explore" style={styles.chips}>
    {items.map(it => <Press key={it.id} testID={"home-explore-" + it.id} onPress={it.onPress} accessibilityLabel={it.label} scaleTo={0.96}>
      <LinearGradient colors={[colors.custom_chipFrom, colors.custom_chipTo]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.chip}>
        <Glyph name={it.icon} size={19} color={it.tint} stroke={1.7} />
        <T w="semibold" size={15}>{it.label}</T>
      </LinearGradient>
    </Press>)}
  </View>;
}

const styles = StyleSheet.create({
  grid: { gap: space.md },
  gridRow: { flexDirection: "row", gap: space.md },
  tilePress: { flex: 1, minWidth: 0 },
  tile: { height: 168, borderRadius: 24, borderWidth: 1, borderColor: colors.custom_cardLineStrong, padding: space.lg, paddingBottom: 16 },
  tileNarrow: { height: 150, padding: 14 },
  // The shadow sits on the press (the tile clips its haze, which would clip a shadow on iOS); its white face lets
  // Android draw the elevation.
  glassPress: { borderRadius: 24, backgroundColor: colors.custom_glassTileFrom, shadowColor: colors.custom_glassTileShadow, shadowOpacity: 0.22,
    shadowRadius: 14, shadowOffset: { width: 0, height: 6 }, elevation: 3 },
  glassTile: { borderColor: colors.custom_glassTileRim },
  glassGloss: { position: "absolute", top: 0, left: 0, right: 0, height: "46%" },
  tileTop: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between", gap: 4 },
  tileIcon: { width: 50, height: 50, borderRadius: 25, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLine, alignItems: "center", justifyContent: "center" },
  tileIconNarrow: { width: 42, height: 42, borderRadius: 21 },
  badge: { borderRadius: 6, paddingHorizontal: 8, paddingVertical: 3 },
  clip: { overflow: "hidden" },
  chipWord: { letterSpacing: 1.6, marginBottom: 2 },
  // The corner band: wide enough to run past both edges of the corner, which the tile's rounded clip cuts off.
  ribbon: { position: "absolute", top: 22, right: -46, width: 170, paddingVertical: 5, backgroundColor: colors.custom_chipBlood, alignItems: "center", transform: [{ rotate: "45deg" }] },
  ribbonNarrow: { top: 21, right: -38, width: 150, paddingVertical: 4 },
  ribbonPink: { backgroundColor: colors.custom_hcPink, borderTopWidth: 1, borderBottomWidth: 1, borderColor: colors.custom_hcLine, paddingVertical: 6,
    shadowColor: colors.custom_tabPinkGlow, shadowOpacity: 0.45, shadowRadius: 5, shadowOffset: { width: 0, height: 1 }, elevation: 3 },
  ribbonWord: { letterSpacing: 1.8 },
  ribbonWordNarrow: { letterSpacing: 1.1 },
  // A longer word ("JALD AA RAHA HAI" on JEE Main's boxes; Home's ribbons are 12 letters at most) is set smaller to fit the corner.
  ribbonWordLong: { letterSpacing: 0.5 },
  caps: { letterSpacing: 2 },
  examName: { letterSpacing: 1 },
  longName: { letterSpacing: 0.3 },
  valueRow: { flexDirection: "row", alignItems: "center", gap: 2, marginTop: 2 },
  circles: { flexDirection: "row", justifyContent: "space-between" },
  circleItem: { flex: 1, alignItems: "center", gap: 10, minWidth: 0 },
  circle: { width: 68, height: 68, borderRadius: 34, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine, alignItems: "center", justifyContent: "center" },
  circleBadge: { position: "absolute", bottom: -9, alignSelf: "center", backgroundColor: colors.onSurface, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 3, maxWidth: 84 },
  circleLabel: { textAlign: "center", lineHeight: 17, marginTop: 2 },
  bill: { borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card, overflow: "hidden" },
  band: { flexDirection: "row", alignItems: "center", gap: 6, justifyContent: "center", paddingVertical: 10, paddingHorizontal: space.lg, backgroundColor: colors.custom_cardRaised, borderBottomWidth: 1, borderBottomColor: colors.custom_cardLine },
  billRow: { flexDirection: "row", alignItems: "center", gap: space.md, padding: space.lg },
  billIcon: { width: 46, height: 46, borderRadius: 23, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine, alignItems: "center", justifyContent: "center" },
  resume: { height: 42, paddingHorizontal: 18, borderRadius: 12, backgroundColor: colors.onSurface, alignItems: "center", justifyContent: "center" },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  chip: { flexDirection: "row", alignItems: "center", gap: 8, height: 52, paddingHorizontal: 18, borderRadius: radius.pill, borderWidth: 1, borderColor: colors.custom_cardLineStrong },
});
