// P133a lighter glass (web): several stacked full-size gradient views become one view with CSS multiple backgrounds,
// measured once. CSS paints the first background on top, so `layers` is given TOP FIRST. Each layer is the exact string
// expo-linear-gradient's web view would give itself (same angle from the same measured size), so the pixels stay put.
import { useCallback, useState } from "react";
import type { LayoutChangeEvent } from "react-native";
import { getLinearGradientBackgroundImage } from "expo-linear-gradient/build/NativeLinearGradient.web";

export const FLAT = true;
type Pt = { x: number; y: number };
export type Layer = { colors: readonly string[]; locations?: readonly number[]; start?: Pt; end?: Pt; alpha?: number };

const scale = (c: string, k: number) => {
  if (k === 1 || c === "transparent") return c;
  const m = c.match(/^rgba?\(([^)]+)\)$/);
  if (m) { const p = m[1].split(",").map((s) => s.trim()); const a = p.length > 3 ? Number(p[3]) : 1; return `rgba(${p[0]}, ${p[1]}, ${p[2]}, ${+(a * k).toFixed(4)})`; }
  const h = c.match(/^#([0-9a-f]{6})([0-9a-f]{2})?$/i);
  if (h) { const n = parseInt(h[1], 16); const a = h[2] ? parseInt(h[2], 16) / 255 : 1; return `rgba(${n >> 16}, ${(n >> 8) & 255}, ${n & 255}, ${+(a * k).toFixed(4)})`; }
  return c;
};

/** one CSS background-image value for `layers` (top first) in a box of w x h (1 x 1 before the first layout, as expo does) */
export function flatImage(layers: Layer[], w: number, h: number): string {
  return layers.map((l) => {
    const cols = l.alpha != null ? l.colors.map((c) => scale(c, l.alpha as number)) : [...l.colors];
    const locs = l.locations && cols.length !== l.locations.length ? l.locations.slice(0, cols.length) : l.locations;
    const s: [number, number] | undefined = l.start ? [l.start.x, l.start.y] : undefined, e: [number, number] | undefined = l.end ? [l.end.x, l.end.y] : undefined;
    return getLinearGradientBackgroundImage(cols, locs as number[] | undefined, s, e, w, h);
  }).join(", ");
}

/** the measured size the merged view needs (one onLayout instead of one per diagonal gradient) */
export function useFlatBox(): [{ w: number; h: number }, (e: LayoutChangeEvent) => void] {
  const [box, setBox] = useState({ w: 1, h: 1 });
  const onLayout = useCallback((e: LayoutChangeEvent) => {
    const { width, height } = e.nativeEvent.layout;
    setBox((b) => (b.w === width && b.h === height ? b : { w: width, h: height }));
  }, []);
  return [box, onLayout];
}
