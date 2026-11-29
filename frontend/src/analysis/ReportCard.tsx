// The analysis report as one royal card at the top of every section, about an inch high: a deep ruby folder with its tab
// and back behind it, fine gold lines, a faint gold India Gate behind the words and a gold button, all drawn in code.
// One tap gives the same PDF, the same way, as the old "Report download" button.
// Gold runs slowly round its edge and a soft gold glint crosses it; both rest when the screen is hidden, under Reduce
// Motion, or on a phone that cannot keep up (./Shine.tsx).
import React from "react";
import { ActivityIndicator, StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import Svg, { Defs, LinearGradient as SvgGradient, Path, Stop } from "react-native-svg";
import { Icon, Press, T } from "@/src/components/ui";
import { colors, rubyGoldEdge } from "@/src/theme";
import { Shine } from "./Shine";

const TAB = 14, TAB_W = 132, RADIUS = 20;
const FACE = [colors.custom_rubyHi, colors.custom_rubyMid, colors.custom_rubyDeep] as const;
const FOIL = [colors.custom_rubyGoldLight, colors.custom_rubyGold, colors.custom_rubyGoldDeep] as const;
// The folder's back with its tab (slanted on the right); its lower part hides behind the front.
const BACK = `M0.5 ${TAB + 26} V9 Q0.5 0.5 9 0.5 H${TAB_W - 4} Q${TAB_W + 2} 0.5 ${TAB_W + 5} 4 L${TAB_W + 16} ${TAB + 3} V${TAB + 26} Z`;
// India Gate as a line drawing: two steps, the piers with their panels, the great arch, the cornice, the attic with its
// inscription band, and the shallow bowl on top.
const GATE = "M4 98 H116 M10 98 V93 H110 V98 M20 93 V36 H100 V93 M44 93 V62 A16 16 0 0 1 76 62 V93 M27 86 V46 H37 V86 Z M83 86 V46 H93 V86 Z"
  + " M16 36 H104 V31 H16 Z M28 31 V16 H92 V31 M42 24 H78 M24 16 H96 M47 16 Q60 4 73 16";

function FolderBack() {
  return <View pointerEvents="none" style={styles.back}>
    <Svg width={TAB_W + 17} height={TAB + 27}>
      <Defs><SvgGradient id="rubyFolderBack" x1="0" y1="0" x2="1" y2="1">
        <Stop offset="0" stopColor={colors.custom_rubyBack} /><Stop offset="1" stopColor={colors.custom_rubyBackDeep} />
      </SvgGradient></Defs>
      <Path d={BACK} fill="url(#rubyFolderBack)" stroke={colors.custom_rubyGold} strokeWidth={1} />
      <Path d={`M14 ${TAB / 2 + 1} H${TAB_W - 20}`} stroke={colors.custom_rubyRule} strokeWidth={1} />
    </Svg>
  </View>;
}

function IndiaGate({ narrow }: { narrow: boolean }) {
  const w = narrow ? 120 : 150;
  return <View pointerEvents="none" style={[styles.gate, narrow && styles.gateNarrow]}>
    <Svg width={w} height={w / 1.2} viewBox="0 0 120 100">
      <Path d={GATE} fill="none" stroke={colors.custom_rubyGate} strokeWidth={1.4} strokeLinejoin="round" strokeLinecap="round" />
    </Svg>
  </View>;
}

export function ReportCard({ busy, disabled, narrow, rest, onPress }: { busy: boolean; disabled: boolean; narrow: boolean; rest: boolean; onPress: () => void }) {
  return <Press testID="a2-download-report" onPress={onPress} disabled={disabled} scaleTo={0.985} accessibilityLabel="Report download. Poora analysis ek PDF mein" accessibilityState={{ busy }} style={styles.folder}>
    <FolderBack />
    <View style={[styles.front, disabled && styles.flat]}>
      <Shine radius={RADIUS} ring={1.5} edge={rubyGoldEdge} gloss={colors.custom_rubyGloss} glint={colors.custom_rubyGlint} band={72} part={46} rest={rest}
        backdrop={<LinearGradient pointerEvents="none" colors={FACE} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}
        face={[styles.card, narrow && styles.cardNarrow]}>
        <IndiaGate narrow={narrow} />
        <View pointerEvents="none" style={styles.rule} />
        <View style={[styles.badge, narrow && styles.badgeNarrow]}><Icon name="file-pdf-box" size={narrow ? 26 : 32} color={colors.custom_rubyGold} /></View>
        <View style={styles.words}>
          <T testID="a2-download-report-title" w="heavy" size={narrow ? 19 : 22} color={colors.custom_rubyInk} numberOfLines={2} style={styles.title}>Report download</T>
          <T testID="a2-download-report-sub" w="semibold" size={13.5} color={colors.custom_rubyInkSoft} numberOfLines={2}>Poora analysis ek PDF mein</T>
        </View>
        <View style={styles.go}>
          <LinearGradient pointerEvents="none" colors={FOIL} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
          {busy ? <ActivityIndicator size="small" color={colors.custom_rubyOnGold} /> : <Icon name="tray-arrow-down" size={22} color={colors.custom_rubyOnGold} />}
        </View>
      </Shine>
    </View>
  </Press>;
}

const styles = StyleSheet.create({
  // The tab stands above the front, so the card keeps its full width.
  folder: { paddingTop: TAB },
  back: { position: "absolute", left: 0, top: 0 },
  // The soft ruby glow under the front; its solid colour lets Android draw it too.
  front: { borderRadius: RADIUS, backgroundColor: colors.custom_rubyDeep, shadowColor: colors.custom_rubyHalo, shadowOpacity: 0.34, shadowRadius: 16, shadowOffset: { width: 0, height: 8 }, elevation: 8 },
  // While the file is being made the card is half faded; Android would show its own shadow through it.
  flat: { elevation: 0 },
  // About one inch on a phone (an inch is 153 to 160 points): 14 for the tab, 136 for the face and 1.5 for the gold edge on each side.
  card: { minHeight: 136, flexDirection: "row", alignItems: "center", gap: 14, paddingHorizontal: 17, paddingVertical: 17 },
  cardNarrow: { gap: 10, paddingHorizontal: 11 },
  gate: { position: "absolute", right: 46, bottom: -4 },
  gateNarrow: { right: 38 },
  // The fine gold rule just inside the edge.
  rule: { position: "absolute", left: 5, top: 5, right: 5, bottom: 5, borderRadius: RADIUS - 6, borderWidth: 1, borderColor: colors.custom_rubyRule },
  badge: { width: 60, height: 60, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_rubyGlass, borderWidth: 1, borderColor: colors.custom_rubyGlassLine },
  badgeNarrow: { width: 48, height: 48, borderRadius: 15 },
  words: { flex: 1, minWidth: 0, gap: 3 },
  title: { letterSpacing: -0.5 },
  go: { width: 46, height: 46, borderRadius: 23, overflow: "hidden", alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colors.custom_rubyGoldLight },
});
