// The glass interaction kit: PIN digit boxes (v2). One glass box per digit over a single hidden input (so paste,
// autofill and the keyboard behave as one field); the active box glows in the accent and pops (1.04); digits drop in.
import { ComponentRef, forwardRef, useEffect, useImperativeHandle, useRef, useState } from "react";
import { Pressable, StyleSheet, TextInput, View } from "react-native";
import Animated, { FadeInUp, useAnimatedStyle, useSharedValue, withSpring } from "react-native-reanimated";

import { SPRING } from "@/src/kit/feedback";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Props = { value: string; onChangeText: (v: string) => void; label: string; testID: string; onSubmitEditing?: () => void; returnKeyType?: "next" | "done" | "go"; autoFocus?: boolean };

export const PinBoxes = forwardRef<ComponentRef<typeof TextInput>, Props>(function PinBoxes({ value, onChangeText, label, testID, onSubmitEditing, returnKeyType, autoFocus }, ref) {
  const input = useRef<ComponentRef<typeof TextInput>>(null);
  const [focused, setFocused] = useState(false);
  useImperativeHandle(ref, () => input.current as ComponentRef<typeof TextInput>);
  return (
    <View style={{ gap: 6 }}>
      <T variant="caption" tone="secondary">{label}</T>
      <Pressable accessibilityLabel={label} onPress={() => input.current?.focus()} style={styles.row}>
        {[0, 1, 2, 3].map((i) => <Box key={i} digit={value[i]} active={focused && i === Math.min(value.length, 3)} testID={`${testID}-box-${i}`} />)}
        <TextInput ref={input} testID={testID} value={value} onChangeText={(t) => onChangeText(t.replace(/\D/g, "").slice(0, 4))} keyboardType="number-pad" maxLength={4}
          secureTextEntry textContentType="password" autoComplete="off" autoFocus={autoFocus} caretHidden onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
          onSubmitEditing={onSubmitEditing} returnKeyType={returnKeyType} style={styles.hidden} />
      </Pressable>
    </View>
  );
});

function Box({ digit, active, testID }: { digit?: string; active: boolean; testID: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const s = useSharedValue(1);
  useEffect(() => { s.value = animate ? withSpring(active ? 1.04 : 1, SPRING) : 1; }, [active, animate, s]);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  return (
    <Animated.View testID={testID} style={[styles.box, { backgroundColor: colors.glassTop, borderColor: active ? colors.sapphire : colors.hairline }, active && { boxShadow: `0 0 12px ${colors.sapphireFill}` }, st]}>
      {digit ? <Animated.View entering={animate ? FadeInUp.springify().damping(14) : undefined} style={[styles.dot, { backgroundColor: colors.inputText }]} /> : null}
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", gap: 12 },
  box: { flex: 1, height: 56, borderRadius: 16, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  dot: { width: 12, height: 12, borderRadius: 6 },
  hidden: { position: "absolute", opacity: 0, width: 1, height: 1 },
});
