// Phase 34e Water Glass (the owner's pick, Design Lab D, moved here from the lab): the water-glass sheet (frosted
// water, a refraction band, a luminous edge), its Class switch and progress bar, the pearl-aqua page wash and the
// Wit Card's water-card skin. JEE: deep water-teal; NEET: light baby pink + light teal. Navy: luminous glass, white text.
import React, { createContext, useContext, useState } from "react";
import Animated from "react-native-reanimated";
import { StyleProp, StyleSheet, View, ViewStyle } from "react-native";

import { PressScale, Under } from "@/src/glass/Glass";
import { DropletLens, GlossOverlay, useDroplet } from "@/src/glass/liquid";
import { Icon, type IconName } from "@/src/icons/Icon";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { useTheme, water, type WaterInk } from "@/src/theme";
import { T } from "@/src/type/Text";

export type Exam = "JEE" | "NEET";
type Cls = "Class 11" | "Class 12";

/** The look, the exam (the prefs' one unless given) and the ink for text on its sheet. */
export function useWater(exam?: Exam) {
  const { scheme } = useTheme();
  const prefs = usePrefs();
  const look = scheme === "light" ? "light" : "dark";
  const ex: Exam = (exam ?? prefs.exam) === "NEET" ? "NEET" : "JEE";
  const pale = look === "light"; // Phase 141: every light sheet is clean white glass (dark ink); dark = white ink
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
  const { look, ex, ink } = useWater(exam);
  // Phase 141 (REQ-14102): one clean glass sheet - the fill and ONE hairline rim on the sheet, ONE soft shadow under it
  return (
    <View testID={testID} style={[styles.sheet, { borderRadius: radius, borderWidth: 1, borderColor: water.rim[look][ex], backgroundColor: water.sheet[look][ex][0] }, style]}>
      <Under radius={radius} shadow={look === "light" ? water.lift : "0 10px 28px -14px rgba(0,0,0,0.6)"} />
      <SheetInk.Provider value={ink}>{children}</SheetInk.Provider>
    </View>
  );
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
      style={[styles.track, { backgroundColor: ink.track, borderColor: ink.faint }]}>
      {cell > 0 ? <Animated.View testID={`${testID}-lens`} pointerEvents="none" style={[styles.lens, { width: cell, height: box.h + 8 }, lens]}>
        <DropletLens style={styles.lensBody} />
      </Animated.View> : null}
      {(["Class 11", "Class 12"] as const).map((v, i) => {
        const on = v === value;
        return (
          <View key={v} style={styles.cell}><PressScale testID={ids?.[i] ?? `${testID}-${v.slice(-2)}`} hitSlop={{ top: 2, bottom: 2 }} accessibilityRole="tab" accessibilityState={{ selected: on }} onPress={() => onChange(v)}
            style={[styles.seg, cell > 0 ? null : on && { backgroundColor: colors.lensTop, borderColor: colors.lensRim }]}>
            <T variant="label" style={[{ color: on ? (deep ? "#FFFFFF" : colors.text) : ink.soft }]}>{v}</T>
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

/** The pearl-aqua page under the sheet. `inside`: the chapter / deck / favourites pages add the champagne-yellow
 *  hint in the bottom corner. NEET: a soft pink glow in the top corner over the aqua. */
export function WaterWash(_: { inside?: boolean }) {
  return null; // Phase 141 (REQ-14101): plain page (was the pearl-aqua wash with exam / champagne glows)
}

/** The Wit Card's water-card skin, drawn under its text (first child of the card): the exam's lightest tint
 *  (JEE peach-apricot, NEET blush-rose) as frosted water, a refraction highlight, an inner glow and a luminous rim. */
export function WaterCardSkin({ radius }: { radius: number }) {
  const { look, ex } = useWater();
  const c = water.card[look][ex];
  // Phase 141: the Wit Card is one clean glass panel (fill + 1 hairline rim); its one soft shadow is the card's own Under
  return <View pointerEvents="none" testID="water-card" style={[StyleSheet.absoluteFill, { borderRadius: radius, borderWidth: 1, borderColor: c.rim, backgroundColor: c.base }]} />;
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
  chip: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  track: { flexDirection: "row", borderRadius: 999, borderWidth: 1, padding: 4, gap: 4 },
  cell: { flex: 1 },
  lens: { position: "absolute", left: 4, top: -4 },
  lensBody: { position: "absolute", left: 0, right: 0, top: 4, bottom: 4 },
  seg: { minHeight: 40, borderRadius: 999, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: "transparent" },
  bar: { height: 4, borderRadius: 2, overflow: "hidden" },
  barFill: { height: 4, borderRadius: 2 },
});
