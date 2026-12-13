import React, { useEffect, useState, useSyncExternalStore } from "react";
import { Modal, Pressable, StyleSheet, View } from "react-native";
import { Gesture, GestureDetector, GestureHandlerRootView } from "react-native-gesture-handler";
import Animated, { useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { scheduleOnRN } from "react-native-worklets";
import { Icon, T } from "./ui";

// The large picture: pinch or double-tap to zoom (up to 4×), drag to look around, a tap (not zoomed) or ✕ closes it.
// The colours sit on a dark backdrop, so they stay the same in both themes.
const BACKDROP = "rgba(0,0,0,0.95)", INK = "#FFFFFF", MAX = 4, DOUBLE = 2.5;

// Whether a large picture is open: a round waits (no auto-advance) while a student is studying the picture.
let opened = 0;
const listeners = new Set<() => void>();
const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l); }; };
export const useZoomOpen = () => useSyncExternalStore(subscribe, () => opened > 0, () => false);

export function PictureZoom({ width, height, onClose, testID, footer, children }:
  { width: number; height: number; onClose: () => void; testID: string; footer?: React.ReactNode; children: React.ReactNode }) {
  useEffect(() => {
    opened += 1; listeners.forEach((l) => l());
    return () => { opened -= 1; listeners.forEach((l) => l()); };
  }, []);
  const scale = useSharedValue(1), start = useSharedValue(1);
  const x = useSharedValue(0), y = useSharedValue(0), sx = useSharedValue(0), sy = useSharedValue(0);
  const [stage, setStage] = useState({ w: width, h: height }); // the area the picture is centred in: taps are measured in it
  const insets = useSafeAreaInsets();

  const clamp = (v: number, s: number, size: number) => {
    "worklet";
    const room = (size * s - size) / 2; // how far the zoomed picture may move before an edge shows
    return Math.min(room, Math.max(-room, v));
  };
  const settle = (s: number) => {
    "worklet";
    scale.set(withTiming(s, { duration: 180 }));
    x.set(withTiming(clamp(x.get(), s, width), { duration: 180 }));
    y.set(withTiming(clamp(y.get(), s, height), { duration: 180 }));
  };

  const pinch = Gesture.Pinch()
    .onStart(() => { start.set(scale.get()); })
    .onUpdate((e) => { scale.set(Math.min(MAX, Math.max(1, start.get() * e.scale))); })
    .onEnd(() => { settle(scale.get() < 1.05 ? 1 : scale.get()); });
  const pan = Gesture.Pan().minDistance(4)
    .onStart(() => { sx.set(x.get()); sy.set(y.get()); })
    .onUpdate((e) => {
      x.set(clamp(sx.get() + e.translationX, scale.get(), width));
      y.set(clamp(sy.get() + e.translationY, scale.get(), height));
    });
  const double = Gesture.Tap().numberOfTaps(2).onEnd((e, ok) => {
    if (!ok) return;
    if (scale.get() > 1.05) { x.set(withTiming(0, { duration: 180 })); y.set(withTiming(0, { duration: 180 })); scale.set(withTiming(1, { duration: 180 })); return; }
    // zoom in towards the tapped spot: e.x / e.y are in the stage, whose centre is the picture's centre
    x.set(withTiming(clamp((stage.w / 2 - e.x) * (DOUBLE - 1), DOUBLE, width), { duration: 180 }));
    y.set(withTiming(clamp((stage.h / 2 - e.y) * (DOUBLE - 1), DOUBLE, height), { duration: 180 }));
    scale.set(withTiming(DOUBLE, { duration: 180 }));
  });
  const single = Gesture.Tap().requireExternalGestureToFail(double).onEnd((_e, ok) => {
    if (ok && scale.get() <= 1.05) scheduleOnRN(onClose);
  });
  const gesture = Gesture.Simultaneous(pinch, pan, Gesture.Exclusive(double, single));

  const moved = useAnimatedStyle(() => ({ transform: [{ translateX: x.get() }, { translateY: y.get() }, { scale: scale.get() }] }));

  return <Modal visible transparent animationType="fade" onRequestClose={onClose} supportedOrientations={["portrait"]}>
    <GestureHandlerRootView style={styles.fill}>
      <View style={[styles.backdrop, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 16 }]}>
        <Pressable testID={`${testID}-close`} onPress={onClose} style={styles.close} hitSlop={8} accessibilityRole="button" accessibilityLabel="Close the large picture">
          <Icon name="close" size={24} color={INK} />
        </Pressable>
        <GestureDetector gesture={gesture}>
          <View testID={testID} style={styles.stage} onLayout={(e) => setStage({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })} accessibilityLabel="Large picture. Pinch or double-tap to zoom. Tap to close"
            accessibilityHint="Pinch or double-tap to zoom">
            <Animated.View style={[styles.paper, { width: width + 8, height: height + 8 }, moved]}>{children}</Animated.View>
          </View>
        </GestureDetector>
        <T size={12} w="bold" color={INK} style={styles.foot} numberOfLines={1}>Pinch or double-tap to zoom · tap to close</T>
        {footer}
      </View>
    </GestureHandlerRootView>
  </Modal>;
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  backdrop: { flex: 1, backgroundColor: BACKDROP, paddingHorizontal: 12, gap: 8 },
  close: { alignSelf: "flex-end", width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  stage: { flex: 1, alignItems: "center", justifyContent: "center", overflow: "hidden" },
  paper: { backgroundColor: INK, borderRadius: 12, overflow: "hidden", padding: 4, pointerEvents: "none" }, // the gestures, not the browser's image drag
  foot: { textAlign: "center" },
});
