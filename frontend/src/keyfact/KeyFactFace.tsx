// Phase 76 (REQ-7601..7618): the key-fact "card face" drawn live as a subject-tinted glass panel (smoked glass in the
// dark look, pearl glass in the light look) instead of the old server-drawn white-box image. Same box as the image it
// replaces, gradients and highlights only (no blur view, no loop), one <= 560 ms sheen when it first shows (none under
// Reduce Motion), pointerEvents none so the viewers' own tap handling owns every touch. Text is real text; it is never
// cut: the fit (fit.ts) steps the sizes down, a runtime guard steps further if the phone's layout is taller than the
// estimate, and past the floors the caller's existing image is shown.
// Phase 76 v2 (anti-duplication): every surface that shows a face also shows the card's title outside it, so the panel
// never repeats the term: it shows a label (KEY FORMULA / KEY NUMBER / KEY CONTRAST / KEY IDEA) and then the chip as
// the hero in large glowing type, or the whole gist as a highlighted takeaway. `withTerm` keeps the term for a
// surface without its own title (none today). Where the gist itself is shown below the panel (the Important deck),
// the caller shows the slim KeyFactStrip instead of a panel.
import { memo, type ReactNode, useEffect, useMemo, useState } from "react";
import { Platform, StyleSheet, Text, useColorScheme, View, type ViewStyle } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { fonts, palettes } from "@/src/theme";
import { CHIP_PX, CHIP_PY, chipParts, chipSpoken, type FaceSpec, faceLabel, fitFace, heroBreaks, TAKE_BAR, TAKE_GAP } from "./fit";

/** The Home Liquid Glass families (LiquidOrb tones: Physics cyan, Chemistry emerald, Maths violet); Biology, which
 *  has no Home orb, takes a leaf lime that stays apart from Chemistry's emerald. */
export const FACE_TONES = {
  phy: { name: "Physics", icon: "atom", glow: "56,200,255", orb: ["#38E8FF", "#1546D6"], label: { dark: "#8FEFFF", light: "#0E3A9E" }, ink: "#0E3A9E" },
  chem: { name: "Chemistry", icon: "flask", glow: "60,240,160", orb: ["#4DFFB0", "#037A4A"], label: { dark: "#8DFFCB", light: "#035A37" }, ink: "#035A37" },
  math: { name: "Maths", icon: "pi", glow: "160,120,255", orb: ["#B78CFF", "#3A1FB0"], label: { dark: "#CDB2FF", light: "#2E1898" }, ink: "#2E1898" },
  bio: { name: "Biology", icon: "dna", glow: "160,225,70", orb: ["#C6F25A", "#3F7A0A"], label: { dark: "#D4F78A", light: "#2C5A05" }, ink: "#224603" },
} as const;

const WEB = Platform.OS === "web";
const bg = (layers: string) => (WEB ? { backgroundImage: layers } : { experimental_backgroundImage: layers }) as ViewStyle;
const R = 18;
export const FACE_INK = {
  dark: { term: "#FFFFFF", gist: "#E6E9FF", chip: "#FFFFFF" },
  light: { term: palettes.light.text, gist: palettes.light.textSecondary },
} as const;

/** The look the student chose (or the phone's), even inside viewers that pin their own dark palette (Chapter Stories). */
function useAppLook(): "light" | "dark" {
  const { look } = usePrefs();
  const phone = useColorScheme();
  return look === "system" ? (phone === "light" ? "light" : "dark") : look;
}

export const KeyFactFace = memo(function KeyFactFace({ spec, w, h, fallback, sheen = true, testID, withTerm = false }: {
  spec: FaceSpec; w: number; h: number; fallback: ReactNode; sheen?: boolean; testID?: string; withTerm?: boolean;
}) {
  // the runtime guard: a layout taller than the estimate takes one more fitting step (reset for every new spec)
  const [guard, setGuard] = useState<{ spec: FaceSpec; skip: number }>({ spec, skip: 0 });
  const skip = guard.spec === spec ? guard.skip : 0;
  const fit = useMemo(() => fitFace(spec, w, h, skip, withTerm), [spec, w, h, skip, withTerm]);
  const look = useAppLook();
  if (!fit || w <= 0 || h <= 0) return <>{fallback}</>;
  const tone = FACE_TONES[spec.subject];
  const dark = look === "dark";
  const ink = dark ? FACE_INK.dark : FACE_INK.light;
  const g = tone.glow;
  const panel = dark
    ? bg(`linear-gradient(180deg, rgba(255,255,255,0.11) 0%, rgba(255,255,255,0.04) 40%, rgba(255,255,255,0) 62%), radial-gradient(85% 75% at 100% 0%, rgba(${g},0.34) 0%, rgba(${g},0) 70%), radial-gradient(70% 60% at 0% 100%, rgba(${g},0.14) 0%, rgba(${g},0) 75%), linear-gradient(155deg, #252B66 0%, #181C4A 52%, #10133A 100%)`)
    : bg(`linear-gradient(180deg, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.4) 40%, rgba(255,255,255,0) 62%), radial-gradient(85% 75% at 100% 0%, rgba(${g},0.30) 0%, rgba(${g},0) 70%), radial-gradient(70% 60% at 0% 100%, rgba(${g},0.14) 0%, rgba(${g},0) 75%), linear-gradient(155deg, #FFFFFF 0%, #F3F5FC 55%, #E8ECF8 100%)`);
  const shadow = dark ? `0 10px 26px rgba(4,6,26,0.45), 0 0 0 0.5px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.28), inset 0 0 22px rgba(${g},0.16)`
    : `0 10px 24px rgba(28,44,96,0.14), 0 0 0 0.5px rgba(28,44,96,0.16), inset 0 1px 0 rgba(255,255,255,1), inset 0 0 22px rgba(${g},0.14)`;
  const head = fit.term ? tone.name.toUpperCase() : faceLabel(spec);
  const label = fit.term ? `${spec.term}. ${spec.chip ? chipSpoken(spec.chip) : spec.gist}` : `${tone.name}, ${head.toLowerCase()}: ${spec.chip ? chipSpoken(spec.chip) : spec.gist}`;
  return (
    <View testID={testID} pointerEvents="none" accessible accessibilityRole="text" accessibilityLabel={label}
      style={[styles.panel, { width: w, height: h, borderColor: dark ? "rgba(255,255,255,0.16)" : "rgba(255,255,255,0.95)", boxShadow: shadow }, panel]}>
      <View style={[styles.spec, bg(`linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,${dark ? 0.55 : 1}) 50%, rgba(255,255,255,0) 100%)`)]} />
      <View style={{ flex: 1, padding: fit.pad }}>
        <View style={[styles.head, { height: fit.orb, marginBottom: fit.gapHead, gap: fit.orb < 20 ? 6 : 8 }]} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
          <Orb size={fit.orb} tone={tone} dark={dark} />
          <Text allowFontScaling={false} style={[styles.label, { fontSize: fit.label, lineHeight: Math.ceil(fit.label * 1.3), letterSpacing: fit.label * 0.14, color: tone.label[look] }]}>{head}</Text>
        </View>
        <View style={styles.middle}>
          <View onLayout={(e) => { if (e.nativeEvent.layout.height > fit.avail + 1) setGuard({ spec, skip: skip + 1 }); }}>
            {!fit.term ? (spec.chip ? <ChipText testID="keyfact-chip" text={spec.chip} hero size={fit.body.size} line={fit.body.line}
              style={{ fontFamily: fonts.bold, letterSpacing: -0.01 * fit.body.size, color: dark ? "#FFFFFF" : tone.ink, textShadowColor: `rgba(${g},${dark ? 0.6 : 0.3})`, textShadowRadius: dark ? 18 : 14, textShadowOffset: { width: 0, height: 0 } }} />
              : <View style={styles.take}>
                <View style={[styles.bar, { boxShadow: `0 0 10px rgba(${g},${dark ? 0.8 : 0.55})` }, bg(`linear-gradient(180deg, ${tone.orb[0]} 0%, ${tone.orb[1]} 100%)`)]} />
                <Text testID="keyfact-gist" allowFontScaling={false} style={{ flex: 1, fontFamily: fit.body.weight === 400 ? fonts.regular : fonts.semibold, fontSize: fit.body.size, lineHeight: fit.body.line, color: dark ? "#F4F6FF" : palettes.light.text }}>{spec.gist}</Text>
              </View>)
            : <>
              <Text testID="keyfact-term" allowFontScaling={false}
                style={{ fontFamily: fonts.bold, fontSize: fit.term.size, lineHeight: fit.term.line, letterSpacing: -0.01 * fit.term.size, color: ink.term }}>{spec.term}</Text>
              {spec.chip ? <Chip text={spec.chip} size={fit.body.size} line={fit.body.line} glow={g} dark={dark} color={dark ? FACE_INK.dark.chip : tone.ink} top={fit.gap} />
                : <Text testID="keyfact-gist" allowFontScaling={false} style={{ marginTop: fit.gap, fontFamily: fonts.regular, fontSize: fit.body.size, lineHeight: fit.body.line, color: ink.gist }}>{spec.gist}</Text>}
            </>}
          </View>
        </View>
      </View>
      {sheen ? <Sheen w={w} /> : null}
    </View>
  );
});

/** The small static subject glyph orb: a glass sphere in the subject's Home colours with a white line icon. */
function Orb({ size, tone, dark }: { size: number; tone: (typeof FACE_TONES)[keyof typeof FACE_TONES]; dark: boolean }) {
  return <View style={[styles.orb, { width: size, height: size, borderRadius: size / 2, borderColor: dark ? "rgba(220,230,255,0.5)" : "rgba(255,255,255,0.95)",
    boxShadow: `0 0 ${Math.round(size * 0.45)}px rgba(${tone.glow},${dark ? 0.55 : 0.4}), 0 0 0 0.5px ${dark ? "rgba(0,0,0,0.5)" : "rgba(28,44,96,0.2)"}` },
    bg(`radial-gradient(40% 30% at 34% 24%, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0) 100%), radial-gradient(120% 120% at 30% 20%, ${tone.orb[0]} 0%, ${tone.orb[1]} 100%)`)]}>
    <Icon name={tone.icon} size={Math.round(size * 0.54)} color="#FFFFFF" strokeWidth={2} />
  </View>;
}

/** The chip: a glossy glass pill with a soft glow in the subject colour. */
function Chip({ text, size, line, glow, dark, color, top }: { text: string; size: number; line: number; glow: string; dark: boolean; color: string; top: number }) {
  return <View testID="keyfact-chip" style={[styles.chip, { marginTop: top, paddingHorizontal: CHIP_PX, paddingVertical: CHIP_PY, borderColor: dark ? "rgba(255,255,255,0.4)" : `rgba(${glow},0.65)`,
    boxShadow: `0 0 18px rgba(${glow},${dark ? 0.45 : 0.38}), inset 0 1px 0 rgba(255,255,255,${dark ? 0.5 : 1})` },
    bg(dark ? `linear-gradient(180deg, rgba(${glow},0.46) 0%, rgba(${glow},0.24) 100%)` : `linear-gradient(180deg, rgba(255,255,255,0.96) 0%, rgba(${glow},0.26) 100%)`)]}>
    <ChipText text={text} size={size} line={line} style={{ fontFamily: fonts.semibold, color }} />
  </View>;
}

/** A chip's text with caret notation shown as real superscripts (fit.ts `chipParts`): a raised, smaller span on the
 *  web; an inline raised view on phones (iOS has no raised text style). Other text is unchanged. */
function ChipText({ text, size, line, style, testID, hero }: { text: string; size: number; line: number; style: object; testID?: string; hero?: boolean }) {
  const parts = useMemo(() => chipParts(text).map((p) => (hero && !p.sup ? { ...p, text: heroBreaks(p.text) } : p)), [text, hero]);
  const sup = Math.round(size * 0.62);
  return <Text testID={testID} allowFontScaling={false} style={[{ fontSize: size, lineHeight: line }, style]}>
    {parts.map((p, i) => !p.sup ? p.text : WEB
      ? <Text key={i} testID="keyfact-sup" style={{ fontSize: sup, lineHeight: sup, verticalAlign: "super" } as object}>{p.text}</Text>
      : <View key={i} style={{ transform: [{ translateY: -size * 0.36 }] }}><Text allowFontScaling={false} style={[style, { fontSize: sup, lineHeight: Math.ceil(sup * 1.2) }]}>{p.text}</Text></View>)}
  </Text>;
}

/** Phase 76 v2: where the card's title and gist are the hero (the Important deck), the face is only a slim glass strip:
 *  the subject orb and the subject's name (the NCERT section is already in the card's meta row). */
export const KeyFactStrip = memo(function KeyFactStrip({ spec, w, testID }: { spec: FaceSpec; w: number; testID?: string }) {
  const look = useAppLook();
  const dark = look === "dark";
  const tone = FACE_TONES[spec.subject];
  const g = tone.glow;
  return <View testID={testID} pointerEvents="none" accessible accessibilityRole="text" accessibilityLabel={tone.name}
    style={[styles.strip, { width: w, borderColor: dark ? "rgba(255,255,255,0.16)" : "rgba(255,255,255,0.95)",
      boxShadow: dark ? `0 6px 18px rgba(4,6,26,0.4), 0 0 0 0.5px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.26)` : `0 6px 16px rgba(28,44,96,0.12), 0 0 0 0.5px rgba(28,44,96,0.16), inset 0 1px 0 #FFFFFF` },
      bg(dark ? `radial-gradient(60% 140% at 100% 0%, rgba(${g},0.32) 0%, rgba(${g},0) 70%), linear-gradient(155deg, #252B66 0%, #181C4A 60%, #10133A 100%)`
        : `radial-gradient(60% 140% at 100% 0%, rgba(${g},0.28) 0%, rgba(${g},0) 70%), linear-gradient(180deg, #FFFFFF 0%, #F0F3FB 100%)`)]}>
    <Orb size={24} tone={tone} dark={dark} />
    <Text allowFontScaling={false} style={[styles.label, { fontSize: 11, lineHeight: 15, letterSpacing: 1.5, color: tone.label[look] }]}>{tone.name.toUpperCase()}</Text>
  </View>;
});
export const STRIP_H = 44;

/** One diagonal light sweep across the glass (<= 560 ms) when the face first shows; never under Reduce Motion. */
function Sheen({ w }: { w: number }) {
  const { animate } = useMotion();
  const x = useSharedValue(-w * 0.7);
  const [done, setDone] = useState(!animate);
  useEffect(() => {
    if (!animate) return;
    x.set(withTiming(w * 1.15, { duration: 560, easing: Easing.out(Easing.quad) }));
    const t = setTimeout(() => setDone(true), 600);
    return () => clearTimeout(t);
  }, [animate, w, x]);
  const st = useAnimatedStyle(() => ({ transform: [{ translateX: x.get() }, { rotate: "18deg" }] }));
  if (done) return null;
  return <Animated.View testID="keyfact-sheen" pointerEvents="none" style={[styles.sheen, { width: w * 0.45 }, bg("linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.24) 50%, rgba(255,255,255,0) 100%)"), st]} />;
}

const styles = StyleSheet.create({
  panel: { borderRadius: R, borderWidth: 1, overflow: "hidden" },
  spec: { position: "absolute", top: 0, left: R, right: R, height: 1 },
  head: { flexDirection: "row", alignItems: "center" },
  label: { fontFamily: fonts.bold },
  middle: { flex: 1, justifyContent: "center" },
  orb: { borderWidth: 1, alignItems: "center", justifyContent: "center" },
  chip: { alignSelf: "flex-start", maxWidth: "100%", borderRadius: 999, borderWidth: 1 },
  sheen: { position: "absolute", top: -40, bottom: -40, left: 0 },
  take: { flexDirection: "row", gap: TAKE_GAP },
  bar: { width: TAKE_BAR, borderRadius: 2 },
  strip: { height: 44, borderRadius: 14, borderWidth: 1, flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 12, overflow: "hidden" },
});
