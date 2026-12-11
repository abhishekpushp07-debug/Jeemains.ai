// The All India card's five looks (REQ-430), redrawn for Wit Cards glass as small vector scenes (no images to download):
// Space Race, World Cup, Lion Clash, Cavalry Race, Bullseye. Each sits over a soft fire glow.
import { useId } from "react";
import { View } from "react-native";
import Svg, { Circle, Defs, Ellipse, G, Path, RadialGradient, Rect, Stop } from "react-native-svg";

import { DailyLook } from "@/src/daily/api";
import { useTheme } from "@/src/theme";

export function DailyScene({ look, width = 132, height = 100 }: { look: DailyLook; width?: number; height?: number }) {
  const { colors } = useTheme();
  const g = colors.gold, r = colors.ruby, s = colors.sapphire, w = colors.silver;
  const fire = `fire${useId().replace(/[^a-zA-Z0-9]/g, "")}`; // one gradient id per scene: two scenes on a screen never share it
  return (
    <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
    <Svg width={width} height={height} viewBox="0 0 132 100">
      <Defs>
        <RadialGradient id={fire} cx="50%" cy="100%" r="52%">
          <Stop offset="0" stopColor={r} stopOpacity="0.55" />
          <Stop offset="0.55" stopColor={g} stopOpacity="0.22" />
          <Stop offset="1" stopColor={g} stopOpacity="0" />
        </RadialGradient>
      </Defs>
      <Rect x="0" y="0" width="132" height="100" fill={`url(#${fire})`} />
      {look === 1 ? ( // Space Race: a rocket out of the fire into the stars
        <G>
          {[[18, 16], [40, 8], [104, 14], [120, 34], [86, 6], [12, 44]].map(([x, y], k) => <Circle key={k} cx={x} cy={y} r={k % 2 ? 1.4 : 2} fill={w} />)}
          <Path d="M66 12 C78 24 80 44 76 62 L56 62 C52 44 54 24 66 12 Z" fill={w} />
          <Circle cx="66" cy="34" r="6" fill={s} />
          <Path d="M56 50 L46 66 L57 62 Z M76 50 L86 66 L75 62 Z" fill={r} />
          <Path d="M58 64 Q66 92 74 64 Z" fill={g} />
          <Path d="M61 64 Q66 82 71 64 Z" fill={r} />
        </G>
      ) : look === 2 ? ( // World Cup: the golden cup over the battleground
        <G>
          <Path d="M44 14 H88 V30 C88 48 78 58 66 60 C54 58 44 48 44 30 Z" fill={g} />
          <Path d="M44 20 C30 20 30 40 46 42 M88 20 C102 20 102 40 86 42" stroke={g} strokeWidth="4" fill="none" />
          <Rect x="61" y="60" width="10" height="12" fill={g} />
          <Rect x="50" y="72" width="32" height="8" rx="2" fill={g} />
          <Path d="M58 24 L62 36 L54 28 H64 L56 36 Z" fill={w} opacity="0.85" />
          <Ellipse cx="66" cy="92" rx="52" ry="6" fill={r} opacity="0.35" />
        </G>
      ) : look === 3 ? ( // Lion Clash: two lions leap into a white-hot burst
        <G>
          <Circle cx="66" cy="44" r="12" fill={w} />
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => <Path key={a} d="M66 44 L66 18" stroke={g} strokeWidth="3" transform={`rotate(${a} 66 44)`} />)}
          <Circle cx="34" cy="56" r="15" fill={g} /><Circle cx="38" cy="54" r="9" fill={r} opacity="0.9" />
          <Path d="M20 70 L46 66 L40 84 Z" fill={g} />
          <Circle cx="98" cy="56" r="15" fill={g} /><Circle cx="94" cy="54" r="9" fill={r} opacity="0.9" />
          <Path d="M112 70 L86 66 L92 84 Z" fill={g} />
        </G>
      ) : look === 4 ? ( // Cavalry Race: three riders on the burning ridge
        <G>
          <Path d="M0 80 Q40 62 70 72 T132 66 V100 H0 Z" fill={r} opacity="0.45" />
          {[[22, 60], [60, 52], [98, 46]].map(([x, y], k) => (
            <G key={k} transform={`translate(${x} ${y})`}>
              <Path d="M0 12 Q6 2 18 4 L24 0 L22 8 Q20 16 12 16 L4 24 L2 16 Z" fill={k === 1 ? g : w} />
              <Circle cx="12" cy="-4" r="3.5" fill={k === 1 ? g : s} />
              <Path d="M10 0 L14 6" stroke={k === 1 ? g : s} strokeWidth="3" />
            </G>
          ))}
        </G>
      ) : ( // Bullseye: one arrow across the fire, dead centre
        <G>
          {[34, 26, 18, 10].map((rr, k) => <Circle key={rr} cx="70" cy="48" r={rr} fill={k % 2 ? w : r} opacity={k % 2 ? 0.9 : 0.8} />)}
          <Circle cx="70" cy="48" r="4" fill={g} />
          <Path d="M8 22 L70 48" stroke={g} strokeWidth="3" />
          <Path d="M6 16 L14 22 L6 28 Z" fill={s} />
          <Path d="M92 16 h18 v12 h-18 z" fill={g} />
        </G>
      )}
    </Svg>
    </View>
  );
}
