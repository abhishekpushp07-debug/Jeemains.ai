// Phase 137 (root, iteration_144): a dev-only way to reach the crash screens. Gate = /perf-lab's: EXPO_PUBLIC_DEV_ROUTES=1 and a
// preview/local backend (a production build talks to the production backend, so this redirects home there). No link anywhere.
// - /crash-lab?throw=1 (or "Throw in render"): the screen throws while rendering -> the route error screen (Details, Copy).
// - "Simulate a fatal crash": saves the note the native fatal handler saves, then reloads (web) -> "The app closed last time".
import { Redirect, useLocalSearchParams } from "expo-router";
import { useState } from "react";
import { Platform, Pressable, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { noteFatalForTest } from "@/src/boot/Stability";
import { PREVIEW_BACKEND } from "@/src/devRoutes";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export default function CrashLab() {
  const { throw: now } = useLocalSearchParams<{ throw?: string }>();
  const [boom, setBoom] = useState(now === "1");
  const [saved, setSaved] = useState(false);
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  if (!__DEV__ || process.env.EXPO_PUBLIC_DEV_ROUTES !== "1" || !PREVIEW_BACKEND) return <Redirect href="/" />; // Phase 144 REQ-14402: never in a release build
  if (boom) throw new Error("crash-lab: test render error");
  const fatal = () => {
    void noteFatalForTest(new Error("crash-lab: test fatal crash")).then(() => {
      setSaved(true);
      if (Platform.OS === "web" && typeof window !== "undefined") window.location.assign("/home");
    });
  };
  return (
    <View testID="crash-lab" style={[styles.root, { backgroundColor: colors.surface, paddingTop: insets.top + 24, paddingBottom: insets.bottom + 24 }]}>
      <T variant="title">Crash lab (dev only)</T>
      <Pressable testID="crash-lab-throw" accessibilityRole="button" onPress={() => setBoom(true)} style={[styles.btn, { backgroundColor: colors.brandPrimary }]}>
        <T variant="body" style={{ color: colors.onBrandPrimary }}>Throw in render</T>
      </Pressable>
      <Pressable testID="crash-lab-fatal" accessibilityRole="button" onPress={fatal} style={[styles.btn, { borderColor: colors.border, borderWidth: 1 }]}>
        <T variant="body">Simulate a fatal crash</T>
      </Pressable>
      {saved ? <T testID="crash-lab-fatal-saved" variant="caption" tone="secondary">Saved. Reopen the app to see the card.</T> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, paddingHorizontal: 24, gap: 16 },
  btn: { minHeight: 48, borderRadius: 14, alignItems: "center", justifyContent: "center", paddingHorizontal: 16 },
});
