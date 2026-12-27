// The glass interaction kit: PIN digit boxes (v2). One glass box per digit over a single hidden input (so paste,
// autofill and the keyboard behave as one field); the active box glows in the accent and pops (1.04); digits drop in.
// Phase 27b (n3): the active box's glow breathes on its own layer (never on text), and `checking` sweeps a light
// underline under the boxes while the PIN is being checked.
import { ComponentRef, forwardRef, useEffect, useImperativeHandle, useRef, useState } from "react";
import { Pressable, StyleSheet, TextInput, View } from "react-native";
import Animated, { Easing, FadeInUp, useAnimatedStyle, useSharedValue, withRepeat, withSpring, withTiming } from "react-native-reanimated";

import { SPRING } from "@/src/kit/feedback";
import { SweepLine, useMoves } from "@/src/kit/motion2";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { GlossOverlay } from "@/src/glass/liquid";
import { useWaterHue } from "@/src/tint/water";
import { T } from "@/src/type/Text";

type Props = { value: string; onChangeText: (v: string) => void; label: string; testID: string; onSubmitEditing?: () => void; returnKeyType?: "next" | "done" | "go"; autoFocus?: boolean; checking?: boolean };

export const PinBoxes = forwardRef<ComponentRef<typeof TextInput>, Props>(function PinBoxes({ value, onChangeText, label, testID, onSubmitEditing, returnKeyType, autoFocus, checking }, ref) {
  const { colors } = useTheme();
  const input = useRef<ComponentRef<typeof TextInput>>(null);
  const [focused, setFocused] = useState(false);
  useImperativeHandle(ref, () => input.current as ComponentRef<typeof TextInput>);
  return (
    <View style={{ gap: 6 }}>
      <T variant="caption" tone="secondary">{label}</T>
      <Pressable accessibilityLabel={label} onPress={() => input.current?.focus()} style={styles.row}>
        {[0, 1, 2, 3].map((i) => <Box key={i} digit={value[i]} active={focused && i === Math.min(value.length, 3)} testID={`${testID}-box-${i}`} />)}
        <TextInput allowFontScaling={false} ref={input} testID={testID} value={value} onChangeText={(t) => onChangeText(t.replace(/\D/g, "").slice(0, 4))} keyboardType="number-pad" maxLength={4}
          secureTextEntry textContentType="password" autoComplete="off" autoFocus={autoFocus} caretHidden onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
          onSubmitEditing={onSubmitEditing} returnKeyType={returnKeyType} style={styles.hidden} />
      </Pressable>
      {checking ? <View pointerEvents="none" style={styles.sweepAt}><SweepLine on color={colors.sapphire} testID={`${testID}-checking`} /></View> : null}
    </View>
  );
});

// Phase 36c: glass boxes; the focused one glows in the exam's water hue (luminous rim + soft glow).
function Box({ digit, active, testID }: { digit?: string; active: boolean; testID: string }) {
  const { colors } = useTheme();
  const hue = useWaterHue();
  const { animate } = useMotion();
  const s = useSharedValue(1);
  useEffect(() => { s.value = animate ? withSpring(active ? 1.04 : 1, SPRING) : 1; }, [active, animate, s]);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  return (
    <Animated.View testID={testID} style={[styles.box, { backgroundColor: colors.glassTop, borderColor: active ? hue.stroke : colors.hairline }, st]}>
      <GlossOverlay radius={16} />
      {active ? <BoxGlow /> : null}
      {digit ? <Animated.View entering={animate ? FadeInUp.springify().damping(14) : undefined} style={[styles.dot, { backgroundColor: colors.inputText }]} /> : null}
    </Animated.View>
  );
}

/** The active box's soft glow, breathing on its own layer (mounted only on the active box). */
function BoxGlow() {
  const hue = useWaterHue();
  const moves = useMoves();
  const g = useSharedValue(moves ? 0 : 1);
  useEffect(() => { if (moves) g.value = withRepeat(withTiming(1, { duration: 1100, easing: Easing.inOut(Easing.quad) }), -1, true); }, [moves, g]);
  const glow = useAnimatedStyle(() => ({ opacity: 0.45 + g.value * 0.55 }));
  return <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.glow, { boxShadow: `0 0 14px ${hue.wash.replace(/[\d.]+\)$/, "0.55)")}`, borderColor: hue.stroke }, glow]} />;
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", gap: 12 },
  box: { flex: 1, height: 56, borderRadius: 16, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  glow: { borderRadius: 16, borderWidth: 1.5, margin: -1.5 },
  dot: { width: 12, height: 12, borderRadius: 6 },
  hidden: { position: "absolute", opacity: 0, width: 1, height: 1 },
  sweepAt: { position: "absolute", left: 0, right: 0, bottom: -10 },
});
