// The 2×2 glass grid on Home (Revision 2, pocket r2-d). Pocket L1: each tile is the owner's logo (src/witcards/subjectArt.ts).
// Phase 26: each tile is a deck folder (DeckFolder.tsx); size, spacing, text and tint unchanged.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeIn, SharedValue, useSharedValue, withSpring } from "react-native-reanimated";

import { DeckPeek } from "@/src/explore/DeckFolder";
import { CLASS_LINE, COLLEGES_LINE } from "@/src/explore/explore";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { useNote } from "@/src/note/Note";
import { useMotion } from "@/src/motion/MotionProvider";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { SubjectArt, prefetchHome, useAfterFirstPaint } from "@/src/witcards/SubjectArt";
import type { ArtId } from "@/src/witcards/subjectArt";

// Pocket L2 (owner's final layout): 6 tiles per exam, 2 columns × 3 rows, in this order, each the owner's logo.
// NEET has no Biology tile: Botany and Zoology open Biology focused on that group. English and LR have no Wit Cards yet:
// the full art, a small "Soon" chip in the corner (over the glow, never the art's text) and the soft note on tap.
type TileData = { id: ArtId; title: string; line: string; href?: string; soon?: boolean };
const TILES: Record<Exam, TileData[]> = {
  JEE: [
    { id: "physics", title: "Physics", line: CLASS_LINE, href: "/subject/physics" },
    { id: "chemistry", title: "Chemistry", line: CLASS_LINE, href: "/subject/chemistry" },
    { id: "mathematics", title: "Maths", line: CLASS_LINE, href: "/subject/mathematics" },
    { id: "english", title: "English", line: "Coming soon", soon: true },
    { id: "lr", title: "LR", line: "Coming soon", soon: true },
    { id: "colleges", title: "Colleges", line: COLLEGES_LINE.JEE, href: "/colleges" },
  ],
  NEET: [
    { id: "botany", title: "Botany", line: CLASS_LINE, href: "/subject/biology?group=botany" },
    { id: "zoology", title: "Zoology", line: CLASS_LINE, href: "/subject/biology?group=zoology" },
    { id: "physics", title: "Physics", line: CLASS_LINE, href: "/subject/physics" },
    { id: "chemistry", title: "Chemistry", line: CLASS_LINE, href: "/subject/chemistry" },
    { id: "colleges", title: "Colleges", line: COLLEGES_LINE.NEET, href: "/colleges" },
    { id: "profile", title: "Profile", line: "Your account", href: "/me" },
  ],
};

export function ExploreGrid({ exam, compact }: { exam: Exam; compact: boolean }) {
  const tiles = TILES[exam];
  const rows = [tiles.slice(0, 2), tiles.slice(2, 4), tiles.slice(4, 6)];
  // The owner's art is 0.15–1 MB per image: it starts only once Home has painted (with the still tiles) and gone idle, so
  // it never competes with first paint; the same moment warms this exam's Home set into the memory-disk cache.
  const art = useAfterFirstPaint();
  const { animate } = useMotion();
  useEffect(() => { if (art) prefetchHome(exam); }, [art, exam]);
  return (
    <View testID="home-explore-grid" style={[styles.grid, { gap: compact ? 10 : 12 }]}>
      {rows.map((row, r) => (
        // the third row (measured: the 2 extra tiles cost first paint ~60–100 ms at 4× CPU) mounts just after first paint,
        // in a slot already its size (nothing below moves), with a short fade inside Home's own staggered entrance
        <View key={r} style={[styles.row, { gap: compact ? 10 : 12 }, r === 2 && { minHeight: compact ? 122 : 136 }]}>
          {r < 2 || art ? row.map((t, i) => r < 2 ? <Tile key={t.id} t={t} compact={compact} index={r * 2 + i} art={art} />
            : <Animated.View key={t.id} entering={animate ? FadeIn.duration(200) : undefined} style={styles.cell}><Tile t={t} compact={compact} index={r * 2 + i} art={art} /></Animated.View>) : null}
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

/** One tile: the approved glass tile, with its deck of cards behind (Phase 26 deck folder). */
function Tile({ t, compact, index, art }: { t: TileData; compact: boolean; index: number; art: boolean }) {
  const router = useRouter();
  const { colors, scheme } = useTheme();
  const note = useNote();
  const go = () => { if (t.soon) note(`${t.title} Wit Cards are coming soon`); else router.push(t.href as never); };
  const { animate, smoothLevel } = useMotion();
  const moves = animate && smoothLevel === 0;
  const lift = useSharedValue(0);
  const spring = { damping: 15, stiffness: 260, mass: 0.7 }; // settles in about 250 ms
  const [pressed, setPressed] = useState(false);
  const face = <Face t={t} compact={compact} />;
  return (
    <View style={styles.cell}>
      <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={t.soon ? `${t.title} Wit Cards, coming soon` : `${t.title}. ${t.line}`}
        onPressIn={() => { if (moves) { if (!pressed) setPressed(true); lift.set(withSpring(1, spring)); } }}
        onPressOut={() => { if (moves) lift.set(withSpring(0, spring)); }}
        onPress={() => (moves ? setTimeout(go, 160) : go())}>
        <DeckSlot id={t.id} lift={lift} still={!moves} index={index} dark={scheme === "dark"} pressed={pressed} />
        <GlassCard blush radius={22} style={[styles.tile, compact && styles.tileCompact]}>
          {/* Pocket L1: the owner's logo fills the tile (it carries the name itself); the orb tile is its placeholder */}
          {/* the whole glass tile, centred and fitted by height with an even margin, its own glow either side (NEET's
              tiles all 2×2 now); the name and line stay in the accessibility label, never over the art */}
          <SubjectArt testID={`home-tile-${t.id}-art`} id={t.id} radius={22} defer={!art}
            placeholder={<View style={[StyleSheet.absoluteFill, styles.ph, compact && styles.phCompact]}>{face}</View>} />
          {t.soon ? <View testID={`home-tile-${t.id}-soon`} pointerEvents="none" style={[styles.soon, { backgroundColor: colors.barFillStill, borderColor: colors.hairline }]}>
            <T variant="caption" tone="secondary" style={styles.soonText}>Soon</T>
          </View> : null}
        </GlassCard>
      </PressScale>
    </View>
  );
}

/** The placeholder under each logo until it loads (and the tile itself offline): text only (no SVG icons), so six of
 *  them cost first paint less than the old four orb tiles did, and it still names the tile. */
function Face({ t, compact }: { t: TileData; compact: boolean }) {
  return (
    <View style={styles.words}>
      <T testID={`home-tile-${t.id}-title`} variant="section" numberOfLines={1} style={compact ? styles.titleCompact : undefined}>{t.title}</T>
      <T testID={`home-tile-${t.id}-line`} variant="caption" tone="secondary" numberOfLines={1} style={compact ? styles.lineCompact : styles.line}>{t.line}</T>
    </View>
  );
}

const styles = StyleSheet.create({
  grid: {},
  row: { flexDirection: "row" },
  cell: { flex: 1 },
  tile: { height: 136 },
  tileCompact: { height: 122 },
  ph: { padding: 16, justifyContent: "flex-end" },
  phCompact: { padding: 14 },
  soon: { position: "absolute", top: 7, right: 7, height: 18, paddingHorizontal: 7, borderRadius: 9, borderWidth: 1, justifyContent: "center" },
  soonText: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4 },
  top: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between" },
  words: { gap: 3 },
  titleCompact: { fontSize: 19, lineHeight: 24, letterSpacing: -0.5 },
  line: { fontFamily: "Geist-400", fontSize: 12.5 },
  lineCompact: { fontFamily: "Geist-400", fontSize: 12 },
});
