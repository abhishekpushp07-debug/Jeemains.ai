// v4: the small white (or dark-ink) symbol on a droplet: one SVG path each, so it never turns into a colour emoji.
import { memo } from "react";
import Svg, { Path } from "react-native-svg";

import type { Sym } from "./colours";

const C = (x: number, y: number, r: number) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`;
const PATH: Record<Sym, string> = {
  star: "M10 1.5l2.6 5.5 6 .7-4.4 4.1 1.2 5.9L10 14.8 4.6 17.7l1.2-5.9L1.4 7.7l6-.7z",
  dot: C(10, 10, 7),
  heart: "M10 17.5S2 12.4 2 7.2C2 4.6 4 2.8 6.3 2.8c1.6 0 2.9.9 3.7 2.2.8-1.3 2.1-2.2 3.7-2.2C16 2.8 18 4.6 18 7.2c0 5.2-8 10.3-8 10.3z",
  tri: "M10 2.5l8.2 14.5H1.8z",
  square: "M3 3h14v14H3z",
  diamond: "M10 1.5l7.5 8.5-7.5 8.5L2.5 10z",
  flower: [0, 72, 144, 216, 288].map((a) => C(10 + 5 * Math.sin(a / 57.3), 10 - 5 * Math.cos(a / 57.3), 3.8)).join(""),
  sun: C(10, 10, 4.4) + "M9 0h2v3.5H9zM9 16.5h2V20H9zM0 9h3.5v2H0zM16.5 9H20v2h-3.5z",
  cross: "M7.5 2h5v5.5H18v5h-5.5V18h-5v-5.5H2v-5h5.5z",
};

export const SymbolMark = memo(function SymbolMark({ sym, color, size = 9, testID }: { sym: Sym; color: string; size?: number; testID?: string }) {
  return <Svg testID={testID} width={size} height={size} viewBox="0 0 20 20"><Path d={PATH[sym]} fill={color} /></Svg>;
});
