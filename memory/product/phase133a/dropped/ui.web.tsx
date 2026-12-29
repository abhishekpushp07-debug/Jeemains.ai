// Account screens kit (pockets m–q, v, y): Home's theme, the glass kit and royal red / royal blue text.
// Forms sit in a KeyboardAwareScrollView so every field and action stays above the keyboard.
import { useRouter } from "expo-router";
import { ComponentRef, forwardRef, useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, TextInput, TextInputProps, useWindowDimensions, View } from "react-native";
// P133a: web copy of src/account/ui.tsx (tests/test_phase133a.py keeps them identical apart from this import). The web has no
// keyboard events, so the keyboard-aware scroll is a plain ScrollView there; keyboard-controller stays off Home's path.
import { ScrollView, type ScrollViewProps } from "react-native";

import Animated, { useAnimatedStyle, useSharedValue, withSpring, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { RubyWordmark } from "@/src/brand/RubyWordmark";
import { GlassCard, PressScale, RoundButton } from "@/src/glass/Glass";
import { GlossOverlay, LiquidMaterial } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { ArrowChip, Confetti, PressGlow, useMoves } from "@/src/kit/motion2";
import { PinBoxes } from "@/src/kit/PinBoxes";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { GlassError } from "@/src/kit/WaterKit";
import { useWaterHue, WaterWash } from "@/src/tint/water";
const KeyboardAwareScrollView = ScrollView as unknown as React.ComponentType<ScrollViewProps & { bottomOffset?: number }>;

export function useCompact() {
  const { width, height } = useWindowDimensions();
  return width < 370 || height < 760;
}

/** Phase 36c: the account screens wear the Water Glass finish: the pearl-aqua page (Royal Navy in navy) and the form on
 *  one water-glass panel with its luminous hairline rim. Words, fields and actions are unchanged. */
export function AuthShell({ testID, title, subtitle, brand, children }: { testID: string; title: string; subtitle?: string; brand?: boolean; children: React.ReactNode }) {
  const insets = useSafeAreaInsets();
  const hue = useWaterHue();
  const router = useRouter();
  const compact = useCompact();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/me"));
  return (
    <Screen testID={testID} opaque>
      <WaterWash />
      <KeyboardAwareScrollView bottomOffset={24} keyboardShouldPersistTaps="handled" showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 18 : 20, gap: compact ? 14 : 16 }}>
        <View style={styles.backRow}>
          <RoundButton testID={`${testID}-back`} accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
        </View>
        {/* Phase 75: the sign-in screens wear the owner's ruby wordmark above the title */}
        {brand ? (
          <View testID={`${testID}-wordmark`} accessible accessibilityRole="image" accessibilityLabel="Wit Cards" style={styles.brand}>
            <RubyWordmark height={compact ? 56 : 66} />
          </View>
        ) : null}
        <View style={{ gap: 6 }}>
          <T testID={`${testID}-title`} variant="title" accessibilityRole="header" style={compact ? { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" } : undefined}>{title}</T>
          {subtitle ? <T testID={`${testID}-subtitle`} variant="callout" tone="secondary">{subtitle}</T> : null}
        </View>
        <GlassCard testID={`${testID}-panel`} tint={hue} radius={24} style={compact ? styles.panelCompact : styles.panel}>{children}</GlassCard>
      </KeyboardAwareScrollView>
    </Screen>
  );
}

type FieldProps = TextInputProps & { label: string; testID: string; prefix?: string };

export const Field = forwardRef<ComponentRef<typeof TextInput>, FieldProps>(function Field({ label, testID, prefix, style, ...rest }, ref) {
  const { colors } = useTheme();
  const hue = useWaterHue();
  const [focus, setFocus] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      <T variant="callout" tone="secondary" nativeID={`${testID}-label`}>{label}</T>
      {/* Phase 36c: a glass field; focused, a luminous rim of the exam's water hue */}
      <View style={[styles.field, { borderColor: focus ? hue.stroke : colors.hairline, boxShadow: focus ? `0 0 14px ${hue.wash.replace(/[\d.]+\)$/, "0.55)")}, inset 0 0 8px ${hue.wash.replace(/[\d.]+\)$/, "0.35)")}` : undefined }]}>
        <LiquidMaterial radius={16} shadow={false} fill={colors.glassTop} />
        {prefix ? <T variant="body" tone="secondary" style={styles.prefix}>{prefix}</T> : null}
        <TextInput allowFontScaling={false} ref={ref} testID={testID} accessibilityLabel={label} placeholderTextColor={colors.textTertiary}
          selectionColor={colors.text} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)}
          style={[styles.input, { color: colors.inputText }, style]} {...rest} />
      </View>
    </View>
  );
});

// Phase 13 kit retrofit: the PIN is 4 glass digit boxes (src/kit/PinBoxes.tsx); same props, same testIDs.
export const PinField = forwardRef<ComponentRef<typeof TextInput>, { label: string; testID: string; value: string; onChangeText: (v: string) => void; onSubmitEditing?: () => void; returnKeyType?: "next" | "done" | "go"; autoFocus?: boolean; checking?: boolean }>(function PinField(props, ref) {
  return <PinBoxes ref={ref} {...props} />;
});

export const PhoneField = forwardRef<ComponentRef<typeof TextInput>, Omit<FieldProps, "keyboardType">>(function PhoneField(props, ref) {
  return <Field ref={ref} prefix="+91" keyboardType="phone-pad" maxLength={14} autoComplete="tel" textContentType="telephoneNumber" placeholder="10-digit mobile number" {...props} />;
});

/** The main button. Phase 27b opt-ins (Wit Cards screens; default unchanged): `arrow` = the Continue pill's sliding arrow
 * chip, `glow` = the screen's one soft-glow CTA, `busyLabel` ("Creating…") and `done` / `doneLabel` = the morph to
 * "Account ready ✓" with a small confetti burst. */
/** `accent` (Phase 34c, study screens only): the lit button's hairline rim in the exam's hue. */
export function PrimaryButton({ testID, label, onPress, busy, disabled, arrow, glow, busyLabel, done, doneLabel, accent }: {
  testID: string; label: string; onPress: () => void; busy?: boolean; disabled?: boolean; arrow?: boolean; glow?: boolean; busyLabel?: string; done?: boolean; doneLabel?: string; accent?: string;
}) {
  const { colors, scheme } = useTheme();
  const extras = arrow || glow || busyLabel || doneLabel;
  if (extras) return <MotionButton {...{ testID, label, onPress, busy, disabled, arrow, glow, busyLabel, done, doneLabel, accent }} />;
  const off = disabled || busy;
  const flat = disabled && !busy && scheme === "dark"; // dark disabled: a plain frosted plate, never mistaken for the lit button
  return (
    <View style={{ opacity: disabled && !busy && scheme !== "dark" ? 0.5 : 1 }}>
      <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ disabled: !!off, busy: !!busy }} disabled={off} onPress={onPress}
        style={[styles.cta, flat ? { backgroundColor: colors.glassTop, borderColor: colors.hairline }
          : { backgroundColor: colors.ctaFill, borderColor: accent ?? (scheme === "dark" ? colors.ctaRim : colors.hairline), borderWidth: scheme === "dark" ? 1.5 : 1, boxShadow: scheme === "dark" ? `0 0 18px ${colors.ctaGlow}` : undefined }]}>
        {flat ? null : <GlossOverlay radius={26} strong />}
        {busy ? <ActivityIndicator color={colors.ctaLabel} /> : <T variant="headline" style={{ color: flat ? colors.textTertiary : colors.ctaLabel }}>{label}</T>}
      </PressScale>
    </View>
  );
}

/** PrimaryButton with the Phase 27b motion opt-ins (kept apart so plain buttons pay nothing for them). */
function MotionButton({ testID, label, onPress, busy, disabled, arrow, glow, busyLabel, done, doneLabel, accent }: Parameters<typeof PrimaryButton>[0]) {
  const { colors, scheme } = useTheme();
  const moves = useMoves();
  const press = useSharedValue(0);
  const off = disabled || busy || done;
  const flat = disabled && !busy && scheme === "dark"; // dark disabled: a plain frosted plate, never mistaken for the lit button
  const ink = flat ? colors.textTertiary : colors.ctaLabel;
  const [lit, setLit] = useState(false);
  const to = (v: number) => { if (v && glow && !lit) setLit(true); press.value = moves ? withSpring(v, { damping: 16, stiffness: 300, mass: 0.7 }) : 0; };
  return (
    <View style={{ opacity: disabled && !busy && scheme !== "dark" ? 0.5 : 1 }}>
      {glow && lit && !flat ? <PressGlow press={press} color={colors.ctaGlow} radius={styles.cta.borderRadius} /> : null}
      <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={done && doneLabel ? doneLabel : label} accessibilityState={{ disabled: !!off, busy: !!busy }} disabled={off} onPress={onPress}
        onPressIn={() => to(1)} onPressOut={() => to(0)}
        style={[styles.cta, flat ? { backgroundColor: colors.glassTop, borderColor: colors.hairline }
          : { backgroundColor: colors.ctaFill, borderColor: accent ?? (scheme === "dark" ? colors.ctaRim : colors.hairline), borderWidth: scheme === "dark" ? 1.5 : 1, boxShadow: scheme === "dark" ? `0 0 18px ${colors.ctaGlow}` : undefined }]}>
        {flat ? null : <GlossOverlay radius={26} strong />}
        <View style={styles.ctaRow}>
          {busy ? <ActivityIndicator color={colors.ctaLabel} /> : null}
          {busy && !busyLabel ? null : <T variant="headline" style={{ color: ink }}>{(busy || done) && busyLabel ? busyLabel : label}</T>}
        </View>
        {arrow && !busy && !done ? <View style={styles.ctaArrow}><ArrowChip press={press} color={colors.ctaFill} fill={colors.ctaLabel} /></View> : null}
        {done && doneLabel ? <DoneFace testID={testID} label={doneLabel} /> : null}
      </PressScale>
    </View>
  );
}

/** "Account ready ✓": a button-coloured face that fades and settles over the label, with the confetti (mounted at done). */
function DoneFace({ testID, label }: { testID: string; label: string }) {
  const { colors } = useTheme();
  const moves = useMoves();
  const d = useSharedValue(moves ? 0 : 1);
  useEffect(() => { if (moves) d.value = withTiming(1, { duration: 280 }); }, [moves, d]);
  const st = useAnimatedStyle(() => ({ opacity: d.value, transform: [{ scale: 0.92 + d.value * 0.08 }] }));
  return (
    <>
      <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.ctaRow, styles.doneFace, { backgroundColor: colors.ctaFill }, st]}>
        <T testID={`${testID}-done`} variant="headline" style={{ color: colors.ctaLabel }}>{label}</T>
        <Icon name="check" size={18} color={colors.ctaLabel} strokeWidth={2.4} />
      </Animated.View>
      <Confetti fire testID={`${testID}-confetti`} />
    </>
  );
}

export function LinkButton({ testID, label, onPress, align = "center" }: { testID: string; label: string; onPress: () => void; align?: "center" | "flex-end" | "flex-start" }) {
  return (
    <PressScale testID={testID} accessibilityRole="link" accessibilityLabel={label} onPress={onPress} style={[styles.link, { alignSelf: align }]}>
      <T variant="callout">{label}</T>
    </PressScale>
  );
}

/** The error line (role alert). With `retryAfter`, the wait counts down, then the line clears itself. */
export function ErrorLine({ testID, text }: { testID: string; text: string }) {
  if (!text) return null;
  return <GlassError compact testID={testID} textTestID={`${testID}-text`} text={text} />; // Phase 36c: the shared glass error style
}

export function useCountdown(seconds: number) {
  const [until, setUntil] = useState(0);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => { if (seconds > 0) { const t = Date.now(); setNow(t); setUntil(t + seconds * 1000); } }, [seconds]);
  useEffect(() => {
    if (!until) return;
    const timer = setInterval(() => { const t = Date.now(); setNow(t); if (t >= until) setUntil(0); }, 1000);
    return () => clearInterval(timer);
  }, [until]);
  return Math.max(0, Math.ceil((until - now) / 1000));
}

/** A block inside the account panel (Phase 36c: a frosted inset on the panel, not a second glass card). */
export function Card({ children, testID }: { children: React.ReactNode; testID?: string }) {
  const { colors } = useTheme();
  return <View testID={testID} style={[styles.card, { borderColor: colors.hairline }]}><LiquidMaterial radius={16} />{children}</View>;
}

const styles = StyleSheet.create({
  backRow: { alignSelf: "flex-start" },
  brand: { alignSelf: "flex-start", marginLeft: -6, marginTop: -2 },
  field: { flexDirection: "row", alignItems: "center", minHeight: 52, borderRadius: 16, borderWidth: 1, paddingHorizontal: 14 },
  prefix: { marginRight: 8 },
  input: { position: "relative", flex: 1, fontFamily: "Geist-500", fontSize: 17, paddingVertical: 12, letterSpacing: 0.5 },
  cta: { minHeight: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 24 },
  ctaRow: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8 },
  ctaArrow: { position: "absolute", right: 10, top: 0, bottom: 0, justifyContent: "center" },
  doneFace: { borderRadius: 26 },
  link: { minHeight: 44, justifyContent: "center", paddingHorizontal: 8 },
  card: { padding: 16, gap: 12, borderRadius: 16, borderWidth: 1 },
  panel: { padding: 20, gap: 16 },
  panelCompact: { padding: 16, gap: 12 },
});
