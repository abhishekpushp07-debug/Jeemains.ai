// P133a lighter glass: phones keep the stacked gradient views as they are (their pixel review needs the APK, P133b),
// so here the merged-layer helpers are inert. The web version is flat.web.ts.
import type { LayoutChangeEvent } from "react-native";

export const FLAT = false;
type Pt = { x: number; y: number };
export type Layer = { colors: readonly string[]; locations?: readonly number[]; start?: Pt; end?: Pt; alpha?: number };
export function flatImage(_layers: Layer[], _w: number, _h: number): string { return ""; }
const box = { w: 1, h: 1 };
const noop = (_e: LayoutChangeEvent) => {};
export function useFlatBox(): [{ w: number; h: number }, (e: LayoutChangeEvent) => void] { return [box, noop]; }
