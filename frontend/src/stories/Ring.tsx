import React, { useCallback, useEffect, useMemo, useState } from "react";
import { AppState, StyleSheet, View } from "react-native";
import { useFocusEffect } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import Animated, { cancelAnimation, Easing, interpolate, useAnimatedStyle, useReducedMotion, useSharedValue, withRepeat,
  withTiming, type SharedValue } from "react-native-reanimated";
import { colors } from "@/src/theme";

// The moving ring of a story not opened today (plan SR1, Instagram look): Instagram's five ring colours blended into one
// smooth gradient, no gaps, turning in one continuous circle; a glossy sheen on the face and a light ray that crosses
// from the upper corner to the lower one now and then. All rings share one clock (two shared values on the UI thread:
// no re-renders); it stops while Home is not in front, while the app is in the background, and never starts when the
// phone asks for reduced motion (the ring then stands still, same colours).
const SPIN_MS = 4000, RAY_MS = 3600, RAY_PART = 0.32, STAGGER = 0.09, BAND = 3;
const FIVE = [colors.custom_storyRing1, colors.custom_storyRing2, colors.custom_storyRing3, colors.custom_storyRing4, colors.custom_storyRing5] as const;

export type RingClock = { spin: SharedValue<number>; ray: SharedValue<number> };

export function useRingClock(): RingClock {
  const spin = useSharedValue(0), ray = useSharedValue(0);
  const reduced = useReducedMotion();
  const [awake, setAwake] = useState(AppState.currentState !== "background");
  const [front, setFront] = useState(true);
  useEffect(() => { const sub = AppState.addEventListener("change", s => setAwake(s === "active")); return () => sub.remove(); }, []);
  useFocusEffect(useCallback(() => { setFront(true); return () => setFront(false); }, []));
  useEffect(() => {
    if (reduced || !awake || !front) { cancelAnimation(spin); cancelAnimation(ray); return; }
    // Carry on from where the ring stopped (one turn later looks the same), so coming back never jumps.
    const from = spin.get() % 1;
    spin.set(from);
    spin.set(withRepeat(withTiming(from + 1, { duration: SPIN_MS, easing: Easing.linear }), -1, false));
    ray.set(0);
    ray.set(withRepeat(withTiming(1, { duration: RAY_MS, easing: Easing.linear }), -1, false));
    return () => { cancelAnimation(spin); cancelAnimation(ray); };
  }, [reduced, awake, front, spin, ray]);
  // One object for the row's life, so the memoised rings never re-render because of the clock.
  return useMemo(() => ({ spin, ray }), [spin, ray]);
}

export function MovingRing({ clock, index, size, testID, children }: { clock: RingClock; index: number; size: number; testID?: string; children: React.ReactNode }) {
  const turn = useAnimatedStyle(() => ({ transform: [{ rotate: `${clock.spin.get() * 360}deg` }] }));
  const ray = useAnimatedStyle(() => {
    // Each ring's ray a little after the one before it: a soft wave along the row.
    const p = ((clock.ray.get() + index * STAGGER) % 1) / RAY_PART;
    const d = interpolate(Math.min(p, 1), [0, 1], [-size, size]);
    return { opacity: p < 1 ? 1 : 0, transform: [{ translateX: d }, { translateY: d }] };
  });
  const box = { width: size, height: size, borderRadius: size / 2 };
  const inner = size - BAND * 2, face = { top: BAND, left: BAND, width: inner, height: inner, borderRadius: inner / 2 };
  return (
    <View style={[styles.box, box]} testID={testID}>
      {/* One gradient disc (yellow → orange → pink → purple → blue, blended), turning; the face covers its middle,
          so only a smooth band of colour shows around it. */}
      <Animated.View style={[styles.fill, turn]}>
        <LinearGradient colors={FIVE} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={[styles.fill, box]} />
      </Animated.View>
      {children}
      {/* The sheen on the face only (the ring's colours stay pure); the ray crosses the whole circle. */}
      <View pointerEvents="none" style={[styles.clip, styles.abs, face]}>
        <LinearGradient colors={[colors.custom_storyGloss, colors.custom_storyClear]} start={{ x: 0.2, y: 0.05 }} end={{ x: 0.5, y: 0.5 }} style={styles.fill} />
      </View>
      <View pointerEvents="none" style={[styles.fill, styles.clip, box]}>
        <Animated.View style={[styles.fill, ray]}>
          <LinearGradient colors={[colors.custom_storyClear, colors.custom_storyRay, colors.custom_storyClear]} locations={[0.4, 0.5, 0.6]}
            start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.fill} />
        </Animated.View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  box: { alignItems: "center", justifyContent: "center" },
  fill: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  abs: { position: "absolute" },
  clip: { overflow: "hidden" },
});
