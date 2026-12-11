// Wit Cards logo (pocket k): the mark (two layered glass cards with a quiet spark) + the outlined wordmark.
import { useId } from "react";
import { View } from "react-native";
import Svg, { Defs, G, LinearGradient, Path, Rect, Stop } from "react-native-svg";

import { useTheme } from "@/src/theme";
import { WORDMARK_D, WORDMARK_H, WORDMARK_W } from "./wordmarkPath";

export function LogoMark({ size = 30, testID }: { size?: number; testID?: string }) {
  const { scheme, colors } = useTheme();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const d = scheme === "dark";
  return (
    <Svg testID={testID} width={size} height={size} viewBox="0 0 48 48" accessibilityLabel="Wit Cards logo">
      <Defs>
        <LinearGradient id={`${id}b`} x1="0" y1="0" x2="0" y2="1">
          <Stop offset="0" stopColor={d ? "#FFFFFF" : "#FFFFFF"} stopOpacity={d ? 0.18 : 0.75} />
          <Stop offset="1" stopColor={d ? "#FFFFFF" : "#DDE2EC"} stopOpacity={d ? 0.04 : 0.7} />
        </LinearGradient>
        <LinearGradient id={`${id}f`} x1="0" y1="0" x2="0.4" y2="1">
          <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.34 : 1} />
          <Stop offset="1" stopColor={d ? "#FFFFFF" : "#EDF0F5"} stopOpacity={d ? 0.07 : 1} />
        </LinearGradient>
        <LinearGradient id={`${id}r`} x1="0" y1="0" x2="0" y2="1">
          <Stop offset="0" stopColor={d ? "#FFFFFF" : "#1B1F2E"} stopOpacity={d ? 0.7 : 0.34} />
          <Stop offset="1" stopColor={d ? "#FFFFFF" : "#1B1F2E"} stopOpacity={d ? 0.14 : 0.14} />
        </LinearGradient>
      </Defs>
      <G transform="rotate(-12 19.5 24)">
        <Rect x="9" y="9.5" width="21" height="29" rx="5.5" fill={`url(#${id}b)`} stroke={d ? "rgba(255,255,255,0.26)" : "rgba(27,31,46,0.22)"} strokeWidth="1" />
      </G>
      <G transform="rotate(6 27.5 25)">
        <Rect x="17" y="10.5" width="21" height="29" rx="5.5" fill={`url(#${id}f)`} stroke={`url(#${id}r)`} strokeWidth="1" />
        <Path d="M21.5 14.5h9" stroke={d ? "rgba(255,255,255,0.55)" : "rgba(255,255,255,1)"} strokeWidth="1.2" strokeLinecap="round" />
      </G>
      <Path d="M37 4.5Q37.6 10.4 43.5 11Q37.6 11.6 37 17.5Q36.4 11.6 30.5 11Q36.4 10.4 37 4.5Z" fill={colors.brandPrimary} />
    </Svg>
  );
}

export function Wordmark({ height = 14, testID }: { height?: number; testID?: string }) {
  const { colors } = useTheme();
  return (
    <Svg testID={testID} width={(height * WORDMARK_W) / WORDMARK_H} height={height} viewBox={`0 0 ${WORDMARK_W} ${WORDMARK_H}`} accessibilityLabel="Wit Cards">
      <Path d={WORDMARK_D} fill={colors.textLarge} />
    </Svg>
  );
}

/** Mark + wordmark lockup. The wordmark is also exposed as accessible text "Wit Cards". */
export function Logo({ mark = 30, word = 14, gap = 9, testID }: { mark?: number; word?: number; gap?: number; testID?: string }) {
  return (
    <View testID={testID} accessible accessibilityRole="header" accessibilityLabel="Wit Cards" style={{ flexDirection: "row", alignItems: "center", gap }}>
      <LogoMark size={mark} />
      <Wordmark height={word} />
    </View>
  );
}
