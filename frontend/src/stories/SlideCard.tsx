// Phase 34b: the body of one slide, JEELIVE's jewel card (reference: frontend/src/stories/JewelCard.tsx + SlideCard.tsx):
// the same Shine as the Rank tiles (a running edge, gloss on the upper half, a glint crossing corner to corner), the
// card rising 12 points as it fades in over 220 ms, only on the story in front and never under Reduce Motion. Laid out
// as the partner book's formula slide (9.3): the eyebrow (subject · chapter), the formula big (the pre-rendered SVG of
// the theme in use, light or navy; 60 points, 48 on a short phone; a wide one shrinks to the card, never cut), the
// title, the text and the note as a glass row. Its face is Wit Cards' glass (light / navy), so the formula's look
// matches it. Text is never cut: it wraps. Its room: 72 below the top inset to 144 above the bottom inset.
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import React, { useMemo, useState } from "react";
import { StyleSheet, useWindowDimensions, View, type LayoutChangeEvent } from "react-native";
import Animated, { Keyframe } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import type { StorySubject } from "@/src/home/homeConfig";
import { Icon } from "@/src/icons/Icon";
import { faceSpec } from "@/src/keyfact/fit";
import { KeyFactFace } from "@/src/keyfact/KeyFactFace";
import { Shine } from "@/src/jl/analysis/Shine";
import { useMotion } from "@/src/motion/MotionProvider";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { SUBJECT_ICON, type Look, type Slide } from "./api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
export const RISE = new Keyframe({ 0: { opacity: 0, transform: [{ translateY: 12 }] }, 100: { opacity: 1, transform: [{ translateY: 0 }] } }).duration(220);
const EX_PER_PT = 0.431; // MathJax's ex is 0.431 of the font size
const GLOSS = "rgba(255,255,255,0.22)", GLINT = "rgba(255,255,255,0.5)"; // JEELIVE's storyFx shine, the same in every theme

export const SlideCard = React.memo(function SlideCard({ slide, look, subject, front = true, testID }: { slide: Slide; look: Look; subject: StorySubject; front?: boolean; testID?: string }) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const { animate } = useMotion();
  const compact = useWindowDimensions().height < 760;
  const [room, setRoom] = useState(0);
  // Never cut: a card taller than its room (a long text on a short phone) is drawn smaller as a whole, to fit.
  const [roomH, setSpace] = useState(0), [cardH, setCardH] = useState(0);
  const fit = roomH && cardH > roomH ? roomH / cardH : 1;
  const f = slide.svg?.[look];
  const ex = (compact ? 48 : 60) * EX_PER_PT;
  const w = f ? parseFloat(String(f.width)) * ex : 0, h = f ? parseFloat(String(f.height)) * ex : 0;
  const scale = w && room ? Math.min(1, room / w) : 1;
  const onFormulaRoom = (e: LayoutChangeEvent) => setRoom(Math.floor(e.nativeEvent.layout.width));
  const face = useMemo(() => faceSpec(slide.figure), [slide.figure]);
  const [faceW, setFaceW] = useState(0);
  return (
    <View testID={testID} style={[styles.body, { paddingTop: insets.top + 72, paddingBottom: insets.bottom + 144 }]}>
      <View style={styles.room} onLayout={(e) => setSpace(Math.floor(e.nativeEvent.layout.height))}>
      <Animated.View key={front ? "front" : "side"} testID="story-jewel" entering={!animate || !front ? undefined : RISE} style={[styles.wrap, fit < 1 && { transform: [{ scale: fit }] }]}
        onLayout={(e) => setCardH(Math.ceil(e.nativeEvent.layout.height))}>
        <Shine radius={28} ring={2} gloss={GLOSS} glint={GLINT} band={56} part={34} corner face={[styles.face, compact && styles.faceCompact]}
          backdrop={<LinearGradient pointerEvents="none" colors={[colors.lensTop, colors.lensBottom]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}>
          <View style={styles.top}>
            <View style={[styles.chip, { backgroundColor: colors.glassTop, borderColor: colors.rimBright }]}>
              <Icon name={SUBJECT_ICON[subject]} size={20} color={colors.iconMuted} />
            </View>
            <T testID="story-slide-kind" variant="eyebrow" style={[styles.eyebrow, { color: colors.textTertiary }]}>{`${subject} · ${slide.chapter}`.toUpperCase()}</T>
          </View>
          {face ? ( // Phase 76 (REQ-7602): a slide whose Wit Card is a key-fact face shows it live (only if the ring sends the figure)
            <View testID="story-slide-face" pointerEvents="none" onLayout={(e) => setFaceW(Math.floor(e.nativeEvent.layout.width))}>
              {faceW ? <KeyFactFace spec={face} w={faceW} h={Math.round(faceW / 1.5)} sheen={front} testID={front ? "keyfact-face" : undefined} fallback={null} /> : <View style={{ height: 1 }} />}
            </View>
          ) : null}
          {f ? (
            <View testID="story-slide-formula" onLayout={onFormulaRoom} style={styles.formula}>
              {room ? <Image source={{ uri: `${BASE}${f.url}` }} accessibilityLabel={slide.latex} contentFit="contain" transition={0} style={{ width: w * scale, height: h * scale }} /> : <View style={{ height: h }} />}
            </View>
          ) : null}
          <T testID="story-slide-title" variant="title" style={[styles.title, compact && styles.titleCompact]}>{slide.title}</T>
          <T testID="story-slide-text" variant="body" tone="secondary">{slide.text}</T>
          {slide.asked_in || slide.beyond_ncert ? (
            <View style={styles.tags}>
              {slide.asked_in ? (
                <View testID="story-slide-asked" style={[styles.tag, { backgroundColor: colors.glassTop, borderColor: colors.rimBright }]}>
                  <T variant="label" style={{ color: colors.onSurface }}>{slide.asked_in}</T>
                </View>
              ) : null}
              {slide.beyond_ncert ? (
                <View testID="story-slide-beyond" style={[styles.tag, { backgroundColor: colors.glassTop, borderColor: colors.brand }]}>
                  <T variant="label" style={{ color: colors.brand }}>Beyond NCERT</T>
                </View>
              ) : null}
            </View>
          ) : null}
          {slide.note ? (
            <View style={[styles.row, { backgroundColor: colors.glassTop, borderColor: colors.rim }]}>
              <View style={[styles.dot, { backgroundColor: colors.brand }]} />
              <T testID="story-slide-note" variant="callout" tone="secondary" style={styles.rowText}>{slide.note}</T>
            </View>
          ) : null}
        </Shine>
      </Animated.View>
      </View>
    </View>
  );
});

const styles = StyleSheet.create({
  body: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: space.xl, gap: space.sm },
  room: { flex: 1, alignSelf: "stretch", justifyContent: "center" },
  wrap: { alignSelf: "stretch" },
  face: { padding: space.xl, gap: space.sm },
  faceCompact: { padding: space.lg, gap: space.xs },
  top: { flexDirection: "row", alignItems: "center", gap: space.md, marginBottom: space.xs },
  chip: { width: 40, height: 40, borderRadius: 20, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  eyebrow: { flex: 1, letterSpacing: 1.5 },
  formula: { alignSelf: "stretch", alignItems: "flex-start", justifyContent: "center", marginVertical: space.sm },
  title: { fontSize: 26, lineHeight: 31 },
  titleCompact: { fontSize: 23, lineHeight: 28 },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, marginTop: space.md, borderRadius: radius.md, borderWidth: 1, paddingHorizontal: space.lg, paddingVertical: space.md },
  dot: { width: 8, height: 8, borderRadius: 4 },
  rowText: { flex: 1, minWidth: 0 },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: space.sm, marginTop: space.xs },
  tag: { borderRadius: radius.pill, borderWidth: 1, paddingHorizontal: space.md, paddingVertical: space.xs },
});
