// Phase 59 (REQ-1245): the Power sheet: Exam shortcut (green), Insight, Example and Trap in their section colours.
import { useRouter } from "expo-router";
import { useEffect } from "react";
import { Modal, Platform, Pressable, ScrollView, StyleSheet, useWindowDimensions, View, type ViewStyle } from "react-native";
import { Gesture, GestureDetector, GestureHandlerRootView } from "react-native-gesture-handler";
import Animated, { runOnJS, useAnimatedStyle, useSharedValue, withSpring } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Icon } from "@/src/icons/Icon";

import { GlassCard } from "@/src/glass/Glass";
import { DropletLens, LiquidMaterial, SpecArc } from "@/src/glass/liquid";
import { type Hue, liquidOf, useTheme } from "@/src/theme";
import { useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import type { WitCard } from "./data";
import { bloodInk } from "./Balloon";

const solidWash = (wash: string) => ((Platform.OS === "web" ? { backgroundImage: `linear-gradient(${wash}, ${wash})` } : { experimental_backgroundImage: `linear-gradient(${wash}, ${wash})` }) as ViewStyle);
type SectionIcon = "bolt" | "info" | "formula" | "target" | "book";
/** Phase 62-UI (REQ-1295): one Power section, the Chapter Stories band (WitCardView's Labelled, kept as is there) with
 *  its heading in blood red; the band, icon and body keep their section colours. */
function Section({ testID, icon, label, text, hue }: { testID: string; icon: SectionIcon; label: string; text: string; hue: Hue }) {
  const { colors, scheme } = useTheme();
  const light = scheme === "light";
  return (
    // Phase 63b: each section on a solid, readable inner panel (its section wash over the solid surface)
    <View testID={testID} style={[styles.block, styles.band, solidWash(hue.wash), { backgroundColor: colors.surface, borderColor: hue.wash.replace(/[\d.]+\)$/, light ? "0.22)" : "0.2)"), borderLeftColor: hue.stroke }]}>
      <View style={styles.tag}>
        <Icon name={icon} size={13} color={hue.stroke} strokeWidth={icon === "bolt" ? 1.9 : 1.5} filled={icon === "bolt"} />
        <T testID={`${testID}-head`} variant="eyebrow" style={{ color: bloodInk(scheme) }}>{label}</T>
      </View>
      <T variant="callout" style={{ color: colors.textSecondary }}>{text}</T>
    </View>
  );
}

export function PowerSheet({ card, more, onClose }: { card: WitCard | null; more?: string; onClose: () => void }) {
  const { colors, scheme } = useTheme();
  const ink = bloodInk(scheme);
  const insets = useSafeAreaInsets();
  const h = useHues();
  const router = useRouter();
  const y = useSharedValue(0);
  const f = card?.figure;
  // 18 Dec: what the line says per kind; a drawn (kit) figure shows its own credit, and no credit means no line
  const credit = !f ? "" : f.kind === "ai" ? "Illustration: AI-generated for Wit Cards" : f.kind === "owned" ? `Image: ${f.source ?? "web"}` : f.kind === "kit" ? (f.credit ?? "").trim()
    : [f.source, f.licence].filter(Boolean).join(" · ") ? `Figure: ${[f.source, f.licence].filter(Boolean).join(" · ")}` : "";
  const { height: winH } = useWindowDimensions();
  // JRN-710: it also closes with a swipe down (past 80 pt or a flick)
  const drag = Gesture.Pan().activeOffsetY(8)
    .onUpdate((e) => { y.set(Math.max(0, e.translationY)); })
    .onEnd((e) => { if (e.translationY > 80 || e.velocityY > 900) runOnJS(onClose)(); else y.set(withSpring(0, { damping: 18 })); });
  const slide = useAnimatedStyle(() => ({ transform: [{ translateY: y.get() }] }));
  useEffect(() => { if (card) y.set(0); }, [card, y]);
  if (!card) return null;
  const parts = [
    more ? { k: "more", icon: "book" as const, label: "More", text: more, hue: h.indigo } : null,
    card.shortcut ? { k: "shortcut", icon: "bolt" as const, label: "Exam shortcut", text: card.shortcut, hue: h.green } : null,
    card.insight ? { k: "insight", icon: "info" as const, label: "Insight", text: card.insight, hue: h.sky } : null,
    card.example ? { k: "example", icon: "formula" as const, label: "Example", text: card.example, hue: h.amber } : null,
    card.trap ? { k: "trap", icon: "target" as const, label: "Trap", text: card.trap, hue: h.coral } : null,
  ].filter(Boolean) as { k: string; icon: SectionIcon; label: string; text: string; hue: (typeof h)["green"] }[];
  return <Modal transparent animationType="slide" visible onRequestClose={onClose}>
    <GestureHandlerRootView style={styles.root}>
    <Pressable testID="power-sheet-backdrop" accessibilityLabel="Close" style={styles.back} onPress={onClose} />
    <Animated.View style={[styles.sheetBox, slide]}>
    <GlassCard testID="power-sheet" style={[styles.sheet, { paddingBottom: insets.bottom + 16, maxHeight: winH * 0.78 }]}>
      {/* Phase 63b: a frosted Liquid Glass sheet (real blur under a lighter surface veil) with a bright top edge */}
      <LiquidMaterial radius={28} live kind="sheet" shadow={false} />
      <View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.under, { backgroundColor: colors.surface }]} />
      <SpecArc radius={28} color={liquidOf(colors).spec} width={2} inset={10} />
      <GestureDetector gesture={drag}>
        <View testID="power-sheet-handle" style={styles.handle}>
          <DropletLens radius={4} style={styles.grip} />
          <View style={styles.head}>
            <T variant="headline" numberOfLines={2} style={[styles.flex, { color: colors.text }]}>{card.title}</T>
            <Pressable testID="power-sheet-x" onPress={onClose} accessibilityRole="button" accessibilityLabel="Close" hitSlop={4} style={[styles.x, { borderColor: colors.borderStrong }]}>
              <Icon name="close" size={18} color={colors.text} />
            </Pressable>
          </View>
        </View>
      </GestureDetector>
      <ScrollView style={styles.list} contentContainerStyle={styles.gap}>
        {parts.length ? parts.map((p) => <Section key={p.k} testID={`power-${p.k}`} icon={p.icon} label={p.label} text={p.text} hue={p.hue} />)
          : <T variant="callout" style={{ color: colors.textSecondary }}>Is card ke liye abhi koi power tip nahi.</T>}
      </ScrollView>
      {card.ncert ? <View testID="power-ncert" style={styles.source}>
        <View style={styles.tag}>
          <Icon name="book" size={13} color={ink} strokeWidth={1.5} />
          <T testID="power-ncert-head" variant="eyebrow" style={{ color: ink }}>Source</T>
          {card.beyond_ncert ? <T testID="power-beyond-ncert" variant="eyebrow" style={{ color: colors.onBrandTertiary }}>· Beyond NCERT</T> : null}
        </View>
        <T variant="caption" style={{ color: colors.textSecondary }}>{card.ncert}</T>
        {card.not_in_neet ? <T testID="power-not-in-neet" variant="caption" style={{ color: colors.muted }}>Not in NEET 2026 syllabus</T> : null}
        {card.source_line ? <T testID="power-source-line" variant="caption" style={{ color: colors.textSecondary }}>{card.source_line}</T> : null}
      </View> : null}
      {card.figure?.url && credit ? <Pressable testID="power-figure-credits" accessibilityRole="link" accessibilityLabel="Figure credits for this chapter"
        onPress={() => { onClose(); router.push(`/cards/credits/${card.chapter_id}`); }} style={styles.credits}>
        <Icon name="info" size={16} color={colors.textSecondary} />
        <T variant="caption" numberOfLines={2} style={[styles.creditText, { color: colors.textSecondary }]}>{`${credit} · Figure credits`}</T>
      </Pressable> : null}
      <Pressable testID="power-sheet-close" onPress={onClose} accessibilityRole="button" style={[styles.close, { borderColor: colors.borderStrong }]}>
        <T variant="label" style={{ color: colors.text }}>Done</T>
      </Pressable>
    </GlassCard>
    </Animated.View>
    </GestureHandlerRootView>
  </Modal>;
}

const styles = StyleSheet.create({
  back: { flex: 1, backgroundColor: "rgba(0,0,0,0.35)" }, // the scrim, same in both themes
  root: { flex: 1 },
  credits: { minHeight: 44, flexDirection: "row", alignItems: "center", gap: 8 },
  creditText: { flexShrink: 1 },
  source: { gap: 4, paddingVertical: 4 },
  block: { gap: 4 },
  // the same band as WitCardView's Labelled: padding and hairline taken back by negative margins
  band: {
    marginLeft: -10.5, paddingLeft: 8, borderLeftWidth: 2.5, marginRight: -10 - StyleSheet.hairlineWidth, paddingRight: 10,
    marginVertical: -5 - StyleSheet.hairlineWidth, paddingVertical: 5, borderRadius: 14, borderWidth: StyleSheet.hairlineWidth,
  },
  tag: { flexDirection: "row", alignItems: "center", gap: 6 },
  under: { opacity: 0.8, borderTopLeftRadius: 28, borderTopRightRadius: 28 }, // legibility: the card must not show through
  sheetBox: { position: "absolute", left: 0, right: 0, bottom: 0 },
  handle: { gap: 10 },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 12 },
  flex: { flex: 1 },
  x: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  sheet: { borderTopLeftRadius: 28, borderTopRightRadius: 28, paddingHorizontal: 20, paddingTop: 10, gap: 12 },
  grip: { alignSelf: "center", width: 44, height: 7, borderRadius: 4 },
  list: { flexGrow: 0, flexShrink: 1 },
  gap: { gap: 16, paddingHorizontal: 11, paddingVertical: 6 }, // room for the bands' negative margins (Labelled)
  close: { minHeight: 48, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
