// Phase 34e Water Glass (the owner's pick, Design Lab D, moved here from the lab): the water-glass sheet (frosted
// water, a refraction band, a luminous edge), its Class switch and progress bar, the pearl-aqua page wash and the
// Wit Card's water-card skin. JEE: deep water-teal; NEET: light baby pink + light teal. Navy: luminous glass, white text.
import { LinearGradient } from "@/src/kit/Gradient";
import React, { createContext, useContext, useState } from "react";
import Animated from "react-native-reanimated";
import { Platform, StyleProp, StyleSheet, View, ViewStyle } from "react-native";

import { PressScale, Under } from "@/src/glass/Glass";
import { DomeLens, GlossOverlay, SpecArc, Sweep, useDroplet } from "@/src/glass/liquid";
import { Icon, type IconName } from "@/src/icons/Icon";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { lab, useTheme, water, type WaterInk } from "@/src/theme";
import { T } from "@/src/type/Text";

export type Exam = "JEE" | "NEET";
type Cls = "Class 11" | "Class 12";

/** The look, the exam (the prefs' one unless given) and the ink for text on its sheet. */
export function useWater(exam?: Exam) {
  const { scheme } = useTheme();
  const prefs = usePrefs();
  const look = scheme === "light" ? "light" : "dark";
  const ex: Exam = (exam ?? prefs.exam) === "NEET" ? "NEET" : "JEE";
  const pale = look === "light" && ex === "NEET";
  return { look, ex, pale, ink: water.ink[pale ? "pale" : "deep"] } as const;
}

/** The ink of the sheet a control sits on (none: not on a sheet; deep fields of the lab default to white). */
const SheetInk = createContext<WaterInk | null>(null);
export const useSheetInk = () => useContext(SheetInk);
/** Phase 36c: the shared glass sheet gives its text the glass ink the same way. */
export const SheetInkProvider = SheetInk.Provider;

const SHEET_R = 30;
/** The water-glass sheet. Text inside reads `useSheetInk()` (white on deep water, deep ink on NEET's pale water). */
export function WaterSheet({ children, exam, style, testID, radius = SHEET_R }: { children: React.ReactNode; exam?: Exam; style?: StyleProp<ViewStyle>; testID?: string; radius?: number }) {
  const { look, ex, pale, ink } = useWater(exam);
  const rim = water.rim[look][ex];
  return (
    <View testID={testID} style={[styles.sheet, { borderRadius: radius }, style]}>
      {pale ? <Under radius={radius} shadow={water.lift} /> : null}
      <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden", borderWidth: 1, borderColor: rim }]}>
        <LinearGradient colors={water.sheet[look][ex]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
        {/* refraction: a soft diagonal band of light through the water, and a luminous top edge */}
        <LinearGradient colors={["transparent", water.refraction[pale ? "pale" : "deep"], "transparent"]} locations={[0.25, 0.42, 0.6]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
        <Caustic pale={pale} />
        <View style={[styles.edge, { backgroundColor: rim }]} />
        {/* Phase 63a-WOW: the sheet's bright glass arc and one light sweep when it appears */}
        <SpecArc radius={radius} color={pale ? "rgba(255,255,255,0.95)" : "rgba(235,250,255,0.6)"} width={2} inset={8} />
        <Sweep delay={200} />
      </View>
      <SheetInk.Provider value={ink}>{children}</SheetInk.Provider>
    </View>
  );
}

/** The sheet's static caustic (no animation, one layer): a brighter thread inside the refraction band and a gentle
 *  light ripple (two soft arcs) under the top edge. */
function Caustic({ pale }: { pale: boolean }) {
  const c = water.caustic[pale ? "pale" : "deep"];
  const layers = [
    `radial-gradient(70% 34px at 34% 0%, ${c.ripple} 0%, rgba(255,255,255,0) 100%)`,
    `radial-gradient(58% 46px at 30% -10px, rgba(255,255,255,0) 64%, ${c.ripple} 76%, rgba(255,255,255,0) 90%)`,
    `radial-gradient(44% 60px at 72% -26px, rgba(255,255,255,0) 70%, ${c.thread} 80%, rgba(255,255,255,0) 90%)`,
    `linear-gradient(135deg, rgba(255,255,255,0) 37%, ${c.thread} 40%, rgba(255,255,255,0) 43%)`,
  ].join(", ");
  return <View style={[StyleSheet.absoluteFill, css(layers)]} />;
}

/** Text in the sheet's ink (Phase 34h: the Battles and Me titles on their water sheets). */
export function SheetText({ style, soft, ...rest }: React.ComponentProps<typeof T> & { soft?: boolean }) {
  const ink = useSheetInk() ?? water.ink.deep;
  return <T {...rest} style={[style, { color: soft ? ink.soft : ink.on }]} />;
}

/** A round 44 pt button on the sheet (back, favourites): a frosted chip in the sheet's ink. */
export function SheetButton({ testID, icon, label, onPress, on }: { testID: string; icon: IconName; label: string; onPress: () => void; on?: boolean }) {
  const ink = useSheetInk() ?? water.ink.deep;
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress} style={[styles.chip, { borderColor: ink.faint, backgroundColor: ink.track }]}>
      <GlossOverlay radius={22} />
      <Icon name={icon} size={20} color={on ? ink.on : ink.soft} strokeWidth={on ? 2 : 1.6} filled={on} />
    </PressScale>
  );
}

/** The two-way Class switch on a water sheet (or the lab's deep fields): a frosted track, the chosen side a pearl pill. */
export function WaterSwitch({ value, onChange, testID, ids, exam }: { value: Cls; onChange: (v: Cls) => void; testID: string; ids?: [string, string]; exam?: Exam }) {
  const { colors } = useTheme();
  const { ex } = useWater(exam);
  const onSheet = useSheetInk();
  const ink = onSheet ?? water.ink.deep;
  // Phase 63a: the chosen side is a pearl water droplet that slides with the liquid stretch-and-settle
  const [box, setBox] = useState({ w: 0, h: 0 });
  const cell = box.w > 0 ? (box.w - 2 - 8 - 4) / 2 : 0; // the track's 1 pt rim, 4 pt padding and 4 pt gap
  const lens = useDroplet(value === "Class 12" ? 1 : 0, cell + 4, cell);
  const deep = ink.on === water.ink.deep.on; // a deep coloured sheet (white ink)
  return (
    <View testID={testID} accessibilityRole="tablist" onLayout={(e) => { const { width: w, height: h } = e.nativeEvent.layout; setBox((b) => (b.w === w && b.h === h ? b : { w, h })); }}
      style={[styles.track, { backgroundColor: ink.track, borderColor: deep ? "rgba(0,0,0,0.38)" : ink.faint, boxShadow: deep ? "inset 0 1px 0 rgba(255,255,255,0.45), inset 0 -2px 0 rgba(0,0,0,0.28), 0 3px 10px -3px rgba(0,0,0,0.4)" : "inset 0 1px 0 #FFFFFF, inset 0 -2px 0 rgba(31,59,92,0.12)" }]}>
      {/* Phase 63e (owner's tab reference): a raised frosted glass bar of two segments with a bright seam, and a clear
          water-droplet dome over the chosen class */}
      <View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.face]}>
        <LinearGradient colors={[deep ? "rgba(255,255,255,0.16)" : "rgba(255,255,255,0.7)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.55 }} style={StyleSheet.absoluteFill} />
        <View style={[styles.seam, { backgroundColor: deep ? "rgba(255,255,255,0.34)" : "#FFFFFF" }]} />
      </View>
      {cell > 0 ? <Animated.View testID={`${testID}-lens`} pointerEvents="none" style={[styles.lens, { width: cell, height: box.h + 8 }, lens]}>
        <DomeLens onDeep={deep} style={StyleSheet.absoluteFill} />
      </Animated.View> : null}
      {(["Class 11", "Class 12"] as const).map((v, i) => {
        const on = v === value;
        return (
          <View key={v} style={styles.cell}><PressScale testID={ids?.[i] ?? `${testID}-${v.slice(-2)}`} hitSlop={{ top: 2, bottom: 2 }} accessibilityRole="tab" accessibilityState={{ selected: on }} onPress={() => onChange(v)}
            style={[styles.seg, cell > 0 ? null : on && { backgroundColor: lab.pearl.light, borderColor: lab.pearlRim.light, boxShadow: onSheet ? water.pillGlow[ex] : undefined }]}>
            <T variant="label" style={[{ color: on ? (deep ? "#FFFFFF" : colors.text) : ink.on }, on && styles.magnify, on && deep && styles.lit]}>{v}</T>
          </PressScale></View>
        );
      })}
    </View>
  );
}

export function WaterBar({ value, testID }: { value: number; testID?: string }) {
  const ink = useSheetInk() ?? water.ink.deep;
  return (
    <View testID={testID} style={[styles.bar, { backgroundColor: ink === water.ink.deep ? ink.track : ink.faint }]}>
      <View style={[styles.barFill, { width: `${Math.max(2, Math.round(value * 100))}%`, backgroundColor: ink.on }]} />
    </View>
  );
}

const css = (layers: string) => (Platform.OS === "web" ? { backgroundImage: layers } : { experimental_backgroundImage: layers }) as ViewStyle;

/** The pearl-aqua page under the sheet. `inside`: the chapter / deck / favourites pages add the champagne-yellow
 *  hint in the bottom corner. NEET: a soft pink glow in the top corner over the aqua. */
export function WaterWash({ inside }: { inside?: boolean }) {
  const { look, ex } = useWater();
  const p = water.page[look], g = water.glow[look];
  const layers = [
    ...(ex === "NEET" ? [`radial-gradient(75% 42% at 100% 0%, ${g.NEET} 0%, rgba(255,255,255,0) 100%)`] : []),
    ...(inside ? [`radial-gradient(85% 40% at 0% 100%, ${g.yellow} 0%, rgba(255,255,255,0) 100%)`] : []),
    `linear-gradient(180deg, ${p[0]} 0%, ${p[1]} 50%, ${p[2]} 100%)`,
  ].join(", ");
  return <View pointerEvents="none" testID="water-wash" style={[StyleSheet.absoluteFill, css(layers)]} />;
}

/** The Wit Card's water-card skin, drawn under its text (first child of the card): the exam's lightest tint
 *  (JEE peach-apricot, NEET blush-rose) as frosted water, a refraction highlight, an inner glow and a luminous rim. */
export function WaterCardSkin({ radius }: { radius: number }) {
  const { look, ex } = useWater();
  const c = water.card[look][ex];
  const fill = `linear-gradient(160deg, ${c.base} 0%, ${c.deep} 100%)`;
  const light = look === "light";
  return (
    <View pointerEvents="none" testID="water-card" style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden", borderWidth: 1, borderColor: c.rim,
      boxShadow: `inset 0 0 22px -8px ${c.glow}, inset 0 1px 0 ${light ? "rgba(255,255,255,0.95)" : "rgba(255,240,230,0.35)"}` }, css(fill)]}>
      <LinearGradient colors={["transparent", light ? "rgba(255,255,255,0.5)" : "rgba(255,255,255,0.06)", "transparent"]} locations={[0.18, 0.3, 0.44]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      <View style={[styles.edge, { backgroundColor: light ? "rgba(255,255,255,1)" : c.rim }]} />
    </View>
  );
}

/** The insides' water hue (glass of the start card and favourite rows): teal water for JEE, pink water for NEET. */
export function useWaterHue() {
  const { look, ex } = useWater();
  return water.hue[look][ex];
}

/** The insides' filter chip skin: pearl glass; chosen, a water fill and the exam's ink (colour and border only). */
export function useWaterChip(selected: boolean) {
  const { look, ex } = useWater();
  const k = water.chip[look];
  return { style: { backgroundColor: selected ? k[ex].fill : k.base, borderColor: selected ? k[ex].ink : k.rim }, ink: k[ex].ink };
}

const styles = StyleSheet.create({
  sheet: { padding: 21, gap: 14 },
  edge: { position: "absolute", top: 0, left: 30, right: 30, height: 1.5, borderRadius: 1 },
  chip: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  track: { flexDirection: "row", borderRadius: 999, borderWidth: 1, padding: 4, gap: 4 },
  cell: { flex: 1 },
  lens: { position: "absolute", left: 4, top: -5 },
  magnify: { transform: [{ scale: 1.1 }] },
  lit: { textShadowColor: "rgba(200,225,255,0.6)", textShadowRadius: 6, textShadowOffset: { width: 0, height: 0 } },
  face: { borderRadius: 999, overflow: "hidden" },
  seam: { position: "absolute", left: "50%", top: "24%", bottom: "24%", width: 1 },
  seg: { minHeight: 40, borderRadius: 999, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: "transparent" },
  bar: { height: 4, borderRadius: 2, overflow: "hidden" },
  barFill: { height: 4, borderRadius: 2 },
});
