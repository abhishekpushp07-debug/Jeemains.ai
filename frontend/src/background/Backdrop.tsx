// Phase 141 (REQ-14101): the background is ONE plain colour on every screen (light: near-white #F7F8FA; dark: one deep
// near-black navy). No gradient, orbs, art or drift (was: a three-stop gradient + three drifting light orbs).
import { useEffect } from "react";
import { StyleSheet, View } from "react-native";

import { useTheme } from "@/src/theme";

/** Kept for the pages that used to pause the orbs while covering the backdrop (nothing moves any more). */
export function useCoverBackdrop() {
  useEffect(() => undefined, []);
}

/** `live` is accepted for older callers; the backdrop is always still. */
export function Backdrop(_: { live?: boolean }) {
  const { colors } = useTheme();
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, { backgroundColor: colors.surface }]} />;
}
