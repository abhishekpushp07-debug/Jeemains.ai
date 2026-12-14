// the reference app's own design pieces used by the Rank tab (Phase 27): the Pill button and the bottom sheet, copied unchanged.
import React from "react";
import { ActivityIndicator, Modal, Platform, Pressable, ScrollView, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { SlideInDown, FadeIn, useReducedMotion } from "react-native-reanimated";
import { KeyboardAvoidingView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors, radius, space, useTheme } from "@/src/jl/theme";
import { IconName, Press, T } from "./ui";
import { Glyph } from "./Glyph";

type PillKind = "light" | "dark" | "brand" | "outline" | "teal" | "danger";

export function Pill({ label, onPress, kind = "light", icon, iconRight, busy, disabled, testID, style, ink, bg, size = "md", accessibilityLabel }: {
  label: string; onPress?: () => void; kind?: PillKind; icon?: IconName; iconRight?: IconName; busy?: boolean; disabled?: boolean; testID?: string;
  style?: StyleProp<ViewStyle>; ink?: string; bg?: string; size?: "sm" | "md" | "lg"; accessibilityLabel?: string;
}) {
  const base = {
    light: [colors.onSurface, colors.onSurfaceInverse, colors.onSurface],
    dark: [colors.custom_pastelInk, colors.custom_todayCta, colors.custom_pastelInk],
    brand: [colors.brandPrimary, colors.onBrandPrimary, colors.brandPrimary],
    outline: [colors.custom_card, colors.onSurface, colors.custom_cardLineStrong],
    teal: ["transparent", colors.custom_qMarkedInk, colors.custom_qMarked],
    danger: ["transparent", colors.error, colors.error],
  }[kind];
  const fill = bg ?? base[0], fg = ink ?? base[1];
  const h = size === "lg" ? 54 : size === "sm" ? 44 : 50;
  return <Press testID={testID} onPress={onPress} disabled={disabled || busy} accessibilityLabel={accessibilityLabel || label} scaleTo={0.97}
    style={[styles.pill, { minHeight: h, backgroundColor: fill, borderColor: bg ?? base[2], borderWidth: kind === "outline" || kind === "teal" || kind === "danger" ? 1 : 0 }, style]}>
    {busy ? <ActivityIndicator color={fg} /> : icon ? <Glyph name={icon} size={18} color={fg} stroke={1.8} /> : null}
    <T testID={testID ? `${testID}-label` : undefined} w="bold" size={size === "sm" ? 13.5 : 15} color={fg} numberOfLines={1}>{label}</T>
    {iconRight && !busy ? <Glyph name={iconRight} size={18} color={fg} stroke={1.8} /> : null}
  </Press>;
}

export function DSheet({ visible, onClose, title, children, testID, closeTestID, scroll = true, keyboard }: {
  visible: boolean; onClose: () => void; title?: string; children: React.ReactNode; testID?: string; closeTestID?: string; scroll?: boolean; keyboard?: boolean;
}) {
  const insets = useSafeAreaInsets();
  const reduced = useReducedMotion();
  const { colors: c } = useTheme(); // follows the screen's palette (the dark Rank tab opens dark sheets)
  if (!visible) return null;
  const layer = <>
    <Animated.View entering={reduced ? undefined : FadeIn.duration(160)} style={StyleSheet.absoluteFill}>
      <Pressable testID={(testID ?? "sheet") + "-backdrop"} accessibilityLabel="Close" onPress={onClose} style={[StyleSheet.absoluteFill, { backgroundColor: c.custom_shade }]} />
    </Animated.View>
    <Animated.View testID={testID} entering={reduced ? undefined : SlideInDown.duration(260)} style={[styles.sheet, { backgroundColor: c.custom_card, paddingBottom: insets.bottom + space.lg }]}>
      <View style={[styles.handle, { backgroundColor: c.custom_qFreshLine }]} />
      {title ? <View style={styles.sheetTitle}>
        <T w="heavy" size={19} style={{ flex: 1 }}>{title}</T>
        <Press testID={closeTestID ?? (testID ? `${testID}-close` : undefined)} onPress={onClose} accessibilityLabel="Close" style={[styles.sheetClose, { backgroundColor: c.custom_cardRaised }]}>
          <Glyph name="close" size={18} color={c.onSurface} stroke={1.8} />
        </Press>
      </View> : null}
      {scroll ? <ScrollView contentContainerStyle={{ gap: space.md, paddingBottom: space.xs }} showsVerticalScrollIndicator={false} keyboardShouldPersistTaps="handled">{children}</ScrollView>
        : <View style={{ gap: space.md }}>{children}</View>}
    </Animated.View>
  </>;
  // A transparent Modal covers the whole window (tab bar included), wherever the sheet is declared.
  return <Modal visible transparent animationType="none" statusBarTranslucent onRequestClose={onClose}>
    {keyboard ? <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : "height"} style={styles.sheetLayer}>{layer}</KeyboardAvoidingView>
      : <View style={styles.sheetLayer}>{layer}</View>}
  </Modal>;
}

const styles = StyleSheet.create({
  pill: { borderRadius: radius.pill, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingHorizontal: 20 },
  sheetLayer: { flex: 1, justifyContent: "flex-end" },
  sheet: { backgroundColor: colors.custom_card, borderTopLeftRadius: 28, borderTopRightRadius: 28, paddingHorizontal: space.xl, paddingTop: space.md, gap: space.md, maxHeight: "88%" },
  handle: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, backgroundColor: colors.custom_qFreshLine },
  sheetTitle: { flexDirection: "row", alignItems: "center", gap: space.sm },
  sheetClose: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_cardRaised, alignItems: "center", justifyContent: "center" },
});
