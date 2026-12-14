// The glass interaction kit: swipe actions (v3). A row slides left to reveal glass actions; a tap on the row while
// open closes it. The drag is read by the core responder (it also takes over from a row's own press, on phones and
// on web); the glide runs on the UI thread. Under Reduce Motion the actions still open, without the glide.
import { useRef } from "react";
import { PanResponder, StyleSheet, View } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withSpring } from "react-native-reanimated";

import { PressScale } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { SPRING } from "@/src/kit/feedback";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export type SwipeAction = { label: string; icon: IconName; onPress: () => void; testID: string; tone?: "sapphire" | "gold" | "ruby" };
const W = 76;

/** The row's own tap is handled here too, so a drag (which on web still ends in a click) never opens it. */
export function SwipeRow({ actions, children, testID, onPress, pressTestID }: { actions: SwipeAction[]; children: React.ReactNode; testID: string; onPress: () => void; pressTestID: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const open = -W * actions.length;
  const x = useSharedValue(0), start = useSharedValue(0);
  const to = (v: number) => x.set(animate ? withSpring(v, SPRING) : v);
  const dragged = useRef(false); // on web a drag still ends in a click: that click must not open the row
  const horizontal = (dx: number, dy: number) => Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.5;
  const pan = useRef(PanResponder.create({
    onMoveShouldSetPanResponderCapture: (_, g) => horizontal(g.dx, g.dy),
    onMoveShouldSetPanResponder: (_, g) => horizontal(g.dx, g.dy),
    onPanResponderGrant: () => { dragged.current = true; start.set(x.get()); },
    onPanResponderMove: (_, g) => x.set(Math.min(0, Math.max(open - 20, start.get() + g.dx))),
    onPanResponderRelease: (_, g) => { to(x.get() < open / 2 || g.vx < -0.4 ? open : 0); setTimeout(() => { dragged.current = false; }, 250); },
    onPanResponderTerminate: () => to(x.get() < open / 2 ? open : 0),
    onPanResponderTerminationRequest: () => false,
  })).current;
  const row = useAnimatedStyle(() => ({ transform: [{ translateX: x.value }] }));
  const shown = useAnimatedStyle(() => ({ opacity: Math.min(1, -x.value / 40) }));
  return (
    <View testID={testID}>
      <Animated.View style={[styles.actions, shown]}>
        {actions.map((a) => (
          <PressScale key={a.testID} testID={a.testID} accessibilityRole="button" accessibilityLabel={a.label} onPress={() => { to(0); a.onPress(); }}
            style={[styles.action, { borderColor: colors.hairline, backgroundColor: colors[`${a.tone ?? "sapphire"}Fill`] }]}>
            <Icon name={a.icon} size={18} color={colors[a.tone ?? "sapphire"]} strokeWidth={1.6} />
            <T variant="caption" style={{ color: colors[a.tone ?? "sapphire"] }}>{a.label}</T>
          </PressScale>
        ))}
      </Animated.View>
      <Animated.View style={row} {...pan.panHandlers}>
        <PressScale testID={pressTestID} accessibilityRole="button" onPress={() => { if (dragged.current) return; if (x.get() < -4) to(0); else onPress(); }}>{children}</PressScale>
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  actions: { position: "absolute", right: 0, top: 0, bottom: 0, flexDirection: "row", gap: 6, alignItems: "stretch" },
  action: { flex: 1, width: W - 6, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center", gap: 4 },
});
