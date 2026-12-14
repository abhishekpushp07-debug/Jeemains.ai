// Phase 20 look kit: avatars (our own characters, downloaded from our server only when shown), frames and entry effects drawn
// in code, refined rather than loud. JEWEL hexes stay the same in light and dark (they are the gems' own colours).
import { Image } from "expo-image";
import { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withSequence, withTiming } from "react-native-reanimated";

import { Icon, IconName } from "@/src/icons/Icon";
import { useStill } from "@/src/rapid/Celebrate";
import { useTheme } from "@/src/theme";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
export const JEWEL = { ruby: "#D7263D", sapphire: "#2F6BFF", emerald: "#14A36B", gold: "#D9A520", kohinoor: "#E9F1FF", neon: "#22D3EE", fire: "#F97316", diamond: "#BFD7FF" };
export const avatarUri = (id?: string | null) => `${BASE}/api/rf/art/avatar/${id && id.startsWith("av_") ? id : "av_robo"}.webp?v=jl1`;

const FRAMES: Record<string, { rim: string; second?: string; pulse?: boolean }> = {
  frame_gold: { rim: JEWEL.gold }, frame_neon: { rim: JEWEL.neon, pulse: true }, frame_fire: { rim: JEWEL.fire, second: JEWEL.ruby }, frame_diamond: { rim: JEWEL.diamond, second: JEWEL.gold },
  frame_ruby: { rim: JEWEL.ruby }, frame_sapphire: { rim: JEWEL.sapphire, pulse: true }, frame_emerald: { rim: JEWEL.emerald }, frame_kohinoor: { rim: JEWEL.kohinoor, second: JEWEL.gold, pulse: true },
};

export function Avatar({ avatar, frame, size = 44, testID }: { avatar?: string | number | null; frame?: string | null; size?: number; testID?: string }) {
  const { colors } = useTheme();
  const still = useStill();
  const f = frame ? FRAMES[frame] : undefined;
  const glow = useSharedValue(0.5);
  useEffect(() => { if (f?.pulse && !still) glow.value = withRepeat(withTiming(1, { duration: 1400, easing: Easing.inOut(Easing.sin) }), -1, true); }, [f?.pulse, still]); // eslint-disable-line react-hooks/exhaustive-deps
  const ring = useAnimatedStyle(() => ({ opacity: f?.pulse ? glow.value : 1 }));
  const pad = f ? Math.max(3, Math.round(size * 0.08)) : 0;
  return (
    <View testID={testID} style={{ width: size, height: size }}>
      {f ? <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.round, { borderWidth: pad, borderColor: f.rim, boxShadow: `0 0 ${size / 5}px ${f.rim}` }, ring]} /> : null}
      {f?.second ? <View pointerEvents="none" style={[styles.round, { position: "absolute", inset: pad - 1, borderWidth: 1, borderColor: f.second }]} /> : null}
      <Image source={{ uri: avatarUri(typeof avatar === "string" ? avatar : null) }} cachePolicy="disk" transition={120}
        style={[styles.round, { position: "absolute", inset: pad + (f?.second ? 1 : 0), backgroundColor: colors.glassTop }]} contentFit="cover" />
    </View>
  );
}

const ENTRIES: Record<string, { icon: IconName; tone: string }> = {
  entry_spark: { icon: "sparkle", tone: JEWEL.neon }, entry_rocket: { icon: "rocket", tone: JEWEL.fire }, entry_lightning: { icon: "bolt", tone: JEWEL.sapphire },
  entry_supercar: { icon: "bolt", tone: JEWEL.ruby }, entry_crown: { icon: "crown", tone: JEWEL.gold }, entry_tornado: { icon: "refresh", tone: JEWEL.diamond },
  entry_meteor: { icon: "flame", tone: JEWEL.fire }, entry_dragon: { icon: "flame", tone: JEWEL.ruby }, entry_phoenix: { icon: "flame", tone: JEWEL.gold },
  entry_galaxy: { icon: "sparkle", tone: JEWEL.sapphire }, entry_blackhole: { icon: "target", tone: JEWEL.kohinoor }, entry_ruby: { icon: "gem", tone: JEWEL.ruby },
  entry_sapphire: { icon: "gem", tone: JEWEL.sapphire }, entry_emerald: { icon: "gem", tone: JEWEL.emerald }, entry_kohinoor: { icon: "gem", tone: JEWEL.kohinoor },
};
export const entryTone = (e?: string | null) => (ENTRIES[e ?? ""] ?? ENTRIES.entry_crown).tone;

/** The entry effect around a player's avatar on the entry show: a soft burst of 8 jewel sparks and the effect's glyph. */
export function EntryFx({ entry, size = 96, children, testID }: { entry?: string | null; size?: number; children?: React.ReactNode; testID?: string }) {
  const still = useStill();
  const e = ENTRIES[entry ?? ""] ?? ENTRIES.entry_crown; // no pick: the default Royal entry
  const t = useSharedValue(still ? 1 : 0);
  useEffect(() => { if (!still) t.value = withDelay(120, withSequence(withTiming(1, { duration: 900, easing: Easing.out(Easing.cubic) }))); }, [entry, still]); // eslint-disable-line react-hooks/exhaustive-deps
  const halo = useAnimatedStyle(() => ({ opacity: 0.55 * (1 - t.value * 0.6), transform: [{ scale: 0.7 + t.value * 0.5 }] }));
  const glyph = useAnimatedStyle(() => ({ opacity: t.value, transform: [{ translateY: (1 - t.value) * 14 }] }));
  return (
    <View testID={testID} style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.round, { backgroundColor: e.tone, opacity: 0.25 }, halo]} />
      {Array.from({ length: 8 }, (_, k) => <Spark key={k} k={k} t={t} tone={e.tone} r={size / 2} />)}
      {children}
      <Animated.View pointerEvents="none" style={[styles.glyph, glyph]}><Icon name={e.icon} size={Math.round(size / 5)} color={e.tone} filled /></Animated.View>
    </View>
  );
}

function Spark({ k, t, tone, r }: { k: number; t: { value: number }; tone: string; r: number }) {
  const a = (k / 8) * Math.PI * 2;
  const st = useAnimatedStyle(() => ({ opacity: 1 - t.value * 0.7, transform: [{ translateX: Math.cos(a) * r * (0.5 + t.value * 0.55) }, { translateY: Math.sin(a) * r * (0.5 + t.value * 0.55) }, { rotate: `${k * 45}deg` }] }));
  return <Animated.View pointerEvents="none" style={[styles.spark, { backgroundColor: tone }, st]} />;
}

const styles = StyleSheet.create({
  round: { borderRadius: 999 },
  glyph: { position: "absolute", top: -4, right: -4 },
  spark: { position: "absolute", width: 5, height: 10, borderRadius: 3 },
});
