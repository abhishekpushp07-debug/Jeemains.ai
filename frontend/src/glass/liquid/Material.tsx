// Phase 63a (REQ-6301..6305) → Phase 141 (REQ-14102, REQ-14109): the one glass material, now CLEAN glass. Every glass
// primitive draws ONE view under its content: a translucent fill, ONE hairline rim and ONE soft shadow. No live blur
// (no BlurView / GlassView / backdrop-filter), no sheen, caustic, refraction band, specular arc or light sweep.
// Reduce Transparency (or the dev "solid" flag) → the same view with an opaque fill.
// The old decoration exports (Specular, SpecArc, Sweep, GlossOverlay) stay as no-ops so their callers keep compiling.
import { type ReactNode } from "react";
import { memo } from "react";
import { StyleSheet, View } from "react-native";

import { liquidOf, useTheme } from "@/src/theme";
import { useLiquidFlags } from "./flags";

export type LiquidMode = "native" | "blur" | "tint" | "solid";
export type LiquidKind = "bar" | "sheet" | "control";

/** Kept for the tab navigator's layout: there is no blur target any more (no live blur anywhere). */
export function LiquidTargetProvider({ children }: { children: ReactNode }) { return <>{children}</>; }
export function LiquidTarget({ children }: { children: ReactNode }) { return <>{children}</>; }

/** Which material this surface draws: clean tint, or solid under Reduce Transparency. Never blur. */
export function useLiquidMode(_live: boolean): LiquidMode {
  const { reduceTransparency, dev } = useLiquidFlags();
  return reduceTransparency || dev === "solid" ? "solid" : "tint";
}

/** Phase 141: removed decoration (was the specular top-edge line). */
export const Specular = memo(function Specular(_: { color: string; inset?: `${number}%` }) { return null; });
/** Phase 141: removed decoration (was the curved specular arc). */
export const SpecArc = memo(function SpecArc(_: { radius: number; color: string; width?: number; inset?: number }) { return null; });
/** Phase 141: removed decorative animation (was a light sweep on first appearance). */
export const Sweep = memo(function Sweep(_: { delay?: number }) { return null; });
/** Phase 141: removed decoration (was the droplet gloss over coloured surfaces). */
export const GlossOverlay = memo(function GlossOverlay(_: { radius: number; strong?: boolean }) { return null; });

type Props = { radius: number; live?: boolean; busy?: boolean; kind?: LiquidKind; fill?: string; shadow?: boolean; testID?: string; sweep?: boolean };

/** The material: ONE absolute-fill view under a surface's content (fill + 1 hairline rim + 1 soft shadow). */
export const LiquidMaterial = memo(function LiquidMaterial({ radius, live = false, busy = false, fill, shadow = true, testID }: Props) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const mode = useLiquidMode(live);
  const base = mode === "solid" ? t.solid : fill ?? (busy || live ? t.tintBusy : t.tint);
  return (
    <View pointerEvents="none" testID={testID} accessibilityElementsHidden importantForAccessibility="no-hide-descendants"
      style={[StyleSheet.absoluteFill, styles.rim, { borderRadius: radius, backgroundColor: base, borderColor: t.rimOut }, shadow ? { boxShadow: busy ? t.shadowBusy : t.shadow } : null]} />
  );
});

const styles = StyleSheet.create({
  rim: { borderWidth: 1 },
});
