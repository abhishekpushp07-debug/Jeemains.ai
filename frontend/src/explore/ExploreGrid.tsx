// The 2×2 glass grid on Home (Revision 2, pocket r2-d): one glass medallion per tile, the name and one quiet line.
// Phase 26: each tile is a deck folder (DeckFolder.tsx); size, spacing, text and tint unchanged.
import { useIsFocused, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { SharedValue, useSharedValue, withSpring } from "react-native-reanimated";

import { DeckPeek } from "@/src/explore/DeckFolder";
import { GridTile, gridFor } from "@/src/explore/explore";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { LiquidOrb, type OrbTone } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { GlassMedallion } from "@/src/objects/GlassObjects";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function ExploreGrid({ exam, compact }: { exam: Exam; compact: boolean }) {
  const tiles = gridFor(exam);
  const rows = [tiles.slice(0, 2), tiles.slice(2, 4)];
  return (
    <View testID="home-explore-grid" style={[styles.grid, { gap: compact ? 10 : 12 }]}>
      {rows.map((row, r) => (
        <View key={r} style={[styles.row, { gap: compact ? 10 : 12 }]}>
          {row.map((t, i) => <Tile key={t.id} t={t} compact={compact} index={r * 2 + i} />)}
        </View>
      ))}
    </View>
  );
}

/** Phase 27b (REQ-703): the peeking cards cost Home's first paint nothing. Dark mounts them just after first paint, one
 * tile at a time; light (no cards at rest) mounts them on the first press. Only this slot re-renders after first paint. */
function DeckSlot({ id, lift, still, index, dark, pressed }: { id: string; lift: SharedValue<number>; still: boolean; index: number; dark: boolean; pressed: boolean }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (!dark || on) return;
    // once the screen is idle after first paint (web: requestIdleCallback), one tile per ~80 ms, so no frame carries them all
    const idle = (globalThis as { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number }).requestIdleCallback;
    let t: ReturnType<typeof setTimeout> | undefined;
    const go = () => { t = setTimeout(() => setOn(true), index * 80); };
    const h = idle ? idle(go, { timeout: 1200 }) : (t = setTimeout(go, 400), 0);
    return () => { if (t) clearTimeout(t); if (idle && h) (globalThis as { cancelIdleCallback?: (h: number) => void }).cancelIdleCallback?.(h); };
  }, [dark, on, index]);
  return on || pressed ? <DeckPeek id={id} lift={lift} still={still} /> : null;
}

// Phase 63d (REQ-6316): each tile's icon orb holds its own living liquid; speeds and phases differ so they never sync
const ORB: Record<string, { tone: OrbTone; speed: number; phase: number; bubbles: number; sparks?: boolean }> = {
  physics: { tone: "cyan", speed: 1.15, phase: 0.3, bubbles: 3, sparks: true },
  chemistry: { tone: "emerald", speed: 0.9, phase: 2.1, bubbles: 5 },
  mathematics: { tone: "violet", speed: 0.78, phase: 4.0, bubbles: 3 },
  colleges: { tone: "gold", speed: 0.66, phase: 5.3, bubbles: 3 },
};

/** The white line icon floating over the liquid, with a soft shade copy under it so it stays crisp in both looks. */
function OrbIcon({ name, size }: { name: React.ComponentProps<typeof Icon>["name"]; size: number }) {
  return <View>
    <View style={styles.iconShade}><Icon name={name} size={size} color="rgba(10,16,50,0.55)" strokeWidth={2.2} /></View>
    <Icon name={name} size={size} color="#FFFFFF" strokeWidth={1.8} />
  </View>;
}

/** One tile: the approved glass tile, with its deck of cards behind (Phase 26 deck folder). */
function Tile({ t, compact, index }: { t: GridTile; compact: boolean; index: number }) {
  const router = useRouter();
  const { colors, scheme } = useTheme();
  const { animate, smoothLevel } = useMotion();
  const moves = animate && smoothLevel === 0;
  const lift = useSharedValue(0);
  const spring = { damping: 15, stiffness: 260, mass: 0.7 }; // settles in about 250 ms
  const [pressed, setPressed] = useState(false);
  const focused = useIsFocused();
  const orb = ORB[t.id];
  return (
    <View style={styles.cell}>
      <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={`${t.title}. ${t.line}`}
        onPressIn={() => { if (moves) { if (!pressed) setPressed(true); lift.set(withSpring(1, spring)); } }}
        onPressOut={() => { if (moves) lift.set(withSpring(0, spring)); }}
        onPress={() => (moves ? setTimeout(() => router.push(t.href), 160) : router.push(t.href))}>
        <DeckSlot id={t.id} lift={lift} still={!moves} index={index} dark={scheme === "dark"} pressed={pressed} />
        <GlassCard blush radius={22} style={[styles.tile, compact && styles.tileCompact]}>
          <View style={styles.top}>
            {orb ? <LiquidOrb testID={`home-tile-${t.id}-orb`} size={compact ? 42 : 48} level={0.56} tone={orb.tone} speed={orb.speed} phase={orb.phase} bubbles={orb.bubbles} sparks={orb.sparks} paused={!focused} autoPause>
              <OrbIcon name={t.icon} size={compact ? 19 : 21} />
            </LiquidOrb> : <GlassMedallion blush size={compact ? 42 : 48} icon={t.icon} />}
            <Icon name="chevronRight" size={16} color={colors.iconMuted} />
          </View>
          <View style={styles.words}>
            <T testID={`home-tile-${t.id}-title`} variant="section" numberOfLines={1} style={compact ? styles.titleCompact : undefined}>{t.title}</T>
            <T testID={`home-tile-${t.id}-line`} variant="caption" tone="secondary" numberOfLines={1} style={compact ? styles.lineCompact : styles.line}>{t.line}</T>
          </View>
        </GlassCard>
      </PressScale>
    </View>
  );
}

const styles = StyleSheet.create({
  iconShade: { position: "absolute", top: 1, left: 0 },
  grid: {},
  row: { flexDirection: "row" },
  cell: { flex: 1 },
  tile: { height: 136, padding: 16, justifyContent: "space-between" },
  tileCompact: { height: 122, padding: 14 },
  top: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between" },
  words: { gap: 3 },
  titleCompact: { fontSize: 19, lineHeight: 24, letterSpacing: -0.5 },
  line: { fontFamily: "Geist-400", fontSize: 12.5 },
  lineCompact: { fontFamily: "Geist-400", fontSize: 12 },
});
