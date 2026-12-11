// Account screens kit (pockets m–q, v, y): Home's theme, the glass kit and royal red / royal blue text.
// Forms sit in a KeyboardAwareScrollView so every field and action stays above the keyboard.
import { useRouter } from "expo-router";
import { ComponentRef, forwardRef, useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, TextInput, TextInputProps, useWindowDimensions, View } from "react-native";
import { KeyboardAwareScrollView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, RoundButton } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { PinBoxes } from "@/src/kit/PinBoxes";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function useCompact() {
  const { width, height } = useWindowDimensions();
  return width < 370 || height < 760;
}

export function AuthShell({ testID, title, subtitle, children }: { testID: string; title: string; subtitle?: string; children: React.ReactNode }) {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const compact = useCompact();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/me"));
  return (
    <Screen testID={testID} opaque>
      <KeyboardAwareScrollView bottomOffset={24} keyboardShouldPersistTaps="handled" showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 18 : 20, gap: compact ? 14 : 16 }}>
        <View style={styles.backRow}>
          <RoundButton testID={`${testID}-back`} accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
        </View>
        <View style={{ gap: 6 }}>
          <T testID={`${testID}-title`} variant="title" accessibilityRole="header" style={compact ? { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" } : undefined}>{title}</T>
          {subtitle ? <T testID={`${testID}-subtitle`} variant="callout" tone="secondary">{subtitle}</T> : null}
        </View>
        {children}
      </KeyboardAwareScrollView>
    </Screen>
  );
}

type FieldProps = TextInputProps & { label: string; testID: string; prefix?: string };

export const Field = forwardRef<ComponentRef<typeof TextInput>, FieldProps>(function Field({ label, testID, prefix, style, ...rest }, ref) {
  const { colors } = useTheme();
  const [focus, setFocus] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      <T variant="callout" tone="secondary" nativeID={`${testID}-label`}>{label}</T>
      <View style={[styles.field, { backgroundColor: colors.glassTop, borderColor: focus ? colors.rimBright : colors.hairline }]}>
        {prefix ? <T variant="body" tone="secondary" style={styles.prefix}>{prefix}</T> : null}
        <TextInput ref={ref} testID={testID} accessibilityLabel={label} placeholderTextColor={colors.textTertiary}
          selectionColor={colors.text} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)}
          style={[styles.input, { color: colors.inputText }, style]} {...rest} />
      </View>
    </View>
  );
});

// Phase 13 kit retrofit: the PIN is 4 glass digit boxes (src/kit/PinBoxes.tsx); same props, same testIDs.
export const PinField = forwardRef<ComponentRef<typeof TextInput>, { label: string; testID: string; value: string; onChangeText: (v: string) => void; onSubmitEditing?: () => void; returnKeyType?: "next" | "done" | "go"; autoFocus?: boolean }>(function PinField(props, ref) {
  return <PinBoxes ref={ref} {...props} />;
});

export const PhoneField = forwardRef<ComponentRef<typeof TextInput>, Omit<FieldProps, "keyboardType">>(function PhoneField(props, ref) {
  return <Field ref={ref} prefix="+91" keyboardType="phone-pad" maxLength={14} autoComplete="tel" textContentType="telephoneNumber" placeholder="10-digit mobile number" {...props} />;
});

export function PrimaryButton({ testID, label, onPress, busy, disabled }: { testID: string; label: string; onPress: () => void; busy?: boolean; disabled?: boolean }) {
  const { colors, scheme } = useTheme();
  const off = disabled || busy;
  const flat = disabled && !busy && scheme === "dark"; // dark disabled: a plain frosted plate, never mistaken for the lit button
  return (
    <View style={{ opacity: disabled && !busy && scheme !== "dark" ? 0.5 : 1 }}>
      <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ disabled: !!off, busy: !!busy }} disabled={off} onPress={onPress}
        style={[styles.cta, flat ? { backgroundColor: colors.glassTop, borderColor: colors.hairline }
          : { backgroundColor: colors.ctaFill, borderColor: scheme === "dark" ? colors.ctaRim : colors.hairline, borderWidth: scheme === "dark" ? 1.5 : 1, boxShadow: `0 0 18px ${colors.ctaGlow}` }]}>
        {busy ? <ActivityIndicator color={colors.ctaLabel} /> : <T variant="headline" style={{ color: flat ? colors.textTertiary : colors.ctaLabel }}>{label}</T>}
      </PressScale>
    </View>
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
  const { colors } = useTheme();
  if (!text) return null;
  return (
    <View testID={testID} accessibilityRole="alert" accessibilityLiveRegion="polite" style={[styles.error, { borderColor: colors.hairline, backgroundColor: colors.glassBottom }]}>
      <Icon name="info" size={16} color={colors.text} />
      <T testID={`${testID}-text`} variant="callout" style={{ flex: 1 }}>{text}</T>
    </View>
  );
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

export function Card({ children, testID }: { children: React.ReactNode; testID?: string }) {
  return <GlassCard testID={testID} style={styles.card}>{children}</GlassCard>;
}

const styles = StyleSheet.create({
  backRow: { alignSelf: "flex-start" },
  field: { flexDirection: "row", alignItems: "center", minHeight: 52, borderRadius: 16, borderWidth: 1, paddingHorizontal: 14 },
  prefix: { marginRight: 8 },
  input: { position: "relative", flex: 1, fontFamily: "Geist-500", fontSize: 17, paddingVertical: 12, letterSpacing: 0.5 },
  cta: { minHeight: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 24 },
  link: { minHeight: 44, justifyContent: "center", paddingHorizontal: 8 },
  error: { flexDirection: "row", alignItems: "center", gap: 10, borderRadius: 14, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 10 },
  card: { padding: 18, gap: 14 },
});
