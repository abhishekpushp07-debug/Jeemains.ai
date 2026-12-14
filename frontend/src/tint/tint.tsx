// Phase 34c: colour life for the study screens, as a whisper inside glass (owner refinement). Exam and subject hues
// only tint the glass faintly and draw thin strokes, icons and small markers; at most one tint per surface.
// Home, Rapid Fire, Rank and Colleges' photo surfaces never use this.
import { Platform, StyleSheet, View, type ViewStyle } from "react-native";

import { usePrefs } from "@/src/prefs/PrefsProvider";
import { hues, innerWash, type Hue, type HueKey, useTheme } from "@/src/theme";

export const EXAM_HUE: Record<"JEE" | "NEET", HueKey> = { JEE: "coral", NEET: "teal" };
export const NEET_SECOND: HueKey = "pink";

/** The hue table of the theme in use (light pearl or Royal Navy). */
export function useHues(): Record<HueKey, Hue> {
  const { scheme } = useTheme();
  return hues[scheme === "light" ? "light" : "dark"];
}

/** The student's exam hue (JEE coral, NEET teal). */
export function useExamHue(): Hue {
  const { exam } = usePrefs();
  return useHues()[EXAM_HUE[exam === "NEET" ? "NEET" : "JEE"]];
}

/** A hue's stroke at a lower strength: a hairline rim that whispers (e.g. a primary button's exam-hue rim). */
export const soft = (h: Hue, a = 0.55) => h.wash.replace(/[\d.]+\)$/, `${a})`);

/** A subject's hue from its name or id ("Physics", "physics", "jee-phy-11-…", "Botany", "Zoology"). */
export function subjectHueKey(s?: string | null): HueKey {
  const v = (s ?? "").toLowerCase();
  if (v.includes("zoo")) return "rose";
  if (v.includes("bot") || v.includes("bio")) return "green";
  if (v.includes("chem")) return "violet";
  if (v.includes("math")) return "amber";
  return "sky";
}

/** The inner screens' base: a light-teal (light: pearl-aqua with a lavender-pink corner sheen) wash and the exam's own faint glow in the top corner (JEE a
 *  blush of coral, NEET a blush of pink over the teal). Drawn behind the content, under the glass. */
export function InnerWash() {
  const { scheme } = useTheme();
  const { exam } = usePrefs();
  const w = innerWash[scheme === "light" ? "light" : "dark"];
  const glow = w[exam === "NEET" ? "NEET" : "JEE"];
  // One view, CSS gradients placed exactly (the exam glow in the top-right corner, the pearl sheen in the bottom-left,
  // over the vertical base), on the web and natively alike.
  const layers = [
    `radial-gradient(75% 45% at 100% 0%, ${glow} 0%, rgba(255,255,255,0) 100%)`,
    ...(w.sheen && w.sheen2 ? [`radial-gradient(80% 40% at 0% 100%, ${w.sheen} 0%, ${w.sheen2} 45%, rgba(255,255,255,0) 100%)`] : []),
    `linear-gradient(180deg, ${w.base[0]} 0%, ${w.base[1]} ${w.sheen ? 45 : 30}%, ${w.base[2]} ${w.sheen ? 100 : 80}%)`,
  ].join(", ");
  return <View pointerEvents="none" testID="inner-wash" style={[StyleSheet.absoluteFill, (Platform.OS === "web" ? { backgroundImage: layers } : { experimental_backgroundImage: layers }) as ViewStyle]} />;
}

/** A glass band's fine marker: a short rounded stroke in the hue on the band's left edge (absolute: no layout change). */
export function Marker({ color, top = 10, bottom = 10, left = 0 }: { color: string; top?: number; bottom?: number; left?: number }) {
  return <View pointerEvents="none" style={[styles.marker, { top, bottom, left, backgroundColor: color }]} />;
}

const styles = StyleSheet.create({
  marker: { position: "absolute", width: 2.5, borderRadius: 2 },
});
