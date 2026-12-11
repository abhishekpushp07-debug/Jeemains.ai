// Scroll reveal (Revision 3, r3-i): a big card fades and rises in softly, once, when it scrolls into view.
// Under Reduce Motion or Smooth Mode it is simply there.
import { useEffect } from "react";
import { LayoutChangeEvent } from "react-native";
import Animated, { Easing, SharedValue, useAnimatedReaction, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";

export function Reveal({ children, scrollY, viewH, offsetY, testID }: {
  children: React.ReactNode; scrollY: SharedValue<number>; viewH: SharedValue<number>; offsetY: SharedValue<number>; testID?: string;
}) {
  const { animate, smoothLevel } = useMotion();
  const still = !animate || smoothLevel > 0;
  const top = useSharedValue(-1);
  const p = useSharedValue(still ? 1 : 0);
  useEffect(() => { if (still) p.set(1); }, [still, p]);
  useAnimatedReaction(
    () => top.value >= 0 && viewH.value > 0 && scrollY.value + viewH.value > offsetY.value + top.value + 48,
    (visible) => { if (visible && p.value === 0) p.set(withTiming(1, { duration: 560, easing: Easing.out(Easing.cubic) })); },
  );
  const style = useAnimatedStyle(() => ({ opacity: p.value, transform: [{ translateY: (1 - p.value) * 22 }] }));
  const onLayout = (e: LayoutChangeEvent) => { top.set(e.nativeEvent.layout.y); };
  return <Animated.View testID={testID} onLayout={onLayout} style={style}>{children}</Animated.View>;
}
