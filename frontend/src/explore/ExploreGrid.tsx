// The 2×2 glass grid on Home (Revision 2, pocket r2-d). Pocket L1: each tile is the owner's logo (src/witcards/subjectArt.ts).
// Phase 26: each tile is a deck folder (DeckFolder.tsx); size, spacing, text and tint unchanged.
import { useRouter } from "expo-router";
import { startTransition, useEffect, useState } from "react";
import { Platform, StyleSheet, View } from "react-native";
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
import { TILE_ASPECT, type ArtId } from "@/src/witcards/subjectArt";
import { afterPaint } from "@/src/kit/afterPaint";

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

/** Phase 103 (wide screens): each tile is the owner's glass slab at its own shape (TILE_ASPECT), size-capped, the grid
 *  centred with even gaps. Phones: 2 columns. Fold-open / tablet portrait / small landscape: 3 columns (2 rows). A wide
 *  landscape screen (≥ 1100 px): one shelf of 6. Pure arithmetic on the width Home passes in, so a fold / unfold / rotate
 *  re-lays in the same frame (no measuring pass). The order is the same row by row. */
export function gridLayout(avail: number, wideShelf: boolean): { cols: number; gap: number; w: number; h: number } {
  const cols = avail < 560 ? 2 : wideShelf ? 6 : 3;
  const gap = cols === 2 ? 12 : cols === 3 ? 20 : 18;
  const cap = cols === 2 ? 190 : cols === 3 ? (avail >= 760 ? 228 : 208) : 160;
  const w = Math.floor(Math.min(cap, (avail - gap * (cols - 1)) / cols));
  return { cols, gap, w, h: Math.round(w / TILE_ASPECT) };
}

export function ExploreGrid({ exam, compact, width, wideShelf = false }: { exam: Exam; compact: boolean; width: number; wideShelf?: boolean }) {
  const tiles = TILES[exam];
  const L = gridLayout(width, wideShelf);
  const rows: TileData[][] = [];
  for (let i = 0; i < tiles.length; i += L.cols) rows.push(tiles.slice(i, i + L.cols));
  // The owner's art starts only once Home has painted (with the still tiles) and gone idle, so it never competes with
  // first paint; the same moment warms this exam's Home set into the memory-disk cache.
  const art = useAfterFirstPaint();
  // Phase 102 part 2 (P2): tiles 5 and 6 mount two frames after first paint (they waited for the art's idle moment,
  // which at 6x CPU came ~3 s later, so the College tile was the last thing on Home to become tappable)
  const [late, setLate] = useState(false);
  useEffect(() => {
    let f2 = 0;
    const f1 = requestAnimationFrame(() => { f2 = requestAnimationFrame(() => setLate(true)); });
    return () => { cancelAnimationFrame(f1); cancelAnimationFrame(f2); };
  }, []);
  const { animate } = useMotion();
  useEffect(() => { if (art) prefetchHome(exam); }, [art, exam]);
  // Phase 102 (web, async routes): once Home has settled, fetch the code of the screens its tiles open, so a tap does not
  // wait on a chunk download (measured ~0.4–0.7 s at Fast 4G). Same chunks the router loads; native has no chunks.
  useEffect(() => {
    if (!art || Platform.OS !== "web") return;
    const t = setTimeout(() => {
      void import("@/app/subject/[subject]").catch(() => undefined);
      void import("@/app/colleges/index").catch(() => undefined);
      void import("@/app/colleges/[id]").catch(() => undefined);
    }, 2500);
    return () => clearTimeout(t);
  }, [art]);
  return (
    <View testID="home-explore-grid" style={[styles.grid, { gap: L.gap }]}>
      {rows.map((row, r) => (
        // tiles 5 and 6 (measured: the 2 extra tiles cost first paint ~60–100 ms at 4× CPU) mount just after first paint (phase 102 p2: two frames after),
        // in a slot already their size (nothing moves), with a short fade inside Home's own staggered entrance
        <View key={r} style={[styles.row, { gap: L.gap }]}>
          {row.map((t, i) => {
            const k = r * L.cols + i;
            return k < 4 ? <Tile key={t.id} t={t} compact={compact} index={k} art={art} w={L.w} h={L.h} />
              : <View key={t.id} style={{ width: L.w, height: L.h }}>{late || art ? <Animated.View entering={animate ? FadeIn.duration(200) : undefined}><Tile t={t} compact={compact} index={k} art={art} w={L.w} h={L.h} /></Animated.View> : null}</View>;
          })}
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

/** One tile: the owner's glass slab (phase 103: cropped to the slab, clipped with its own corner radius, a very soft
 *  shadow under it so it floats), with its deck of cards behind (Phase 26 deck folder). */
function Tile({ t, compact, index, art, w, h }: { t: TileData; compact: boolean; index: number; art: boolean; w: number; h: number }) {
  const router = useRouter();
  const { colors, scheme } = useTheme();
  const note = useNote();
  const go = () => { if (t.soon) note(`${t.title} Wit Cards are coming soon`); else router.push(t.href as never); };
  const { animate, smoothLevel } = useMotion();
  const moves = animate && smoothLevel === 0;
  const lift = useSharedValue(0);
  const spring = { damping: 15, stiffness: 260, mass: 0.7 }; // settles in about 250 ms
  const [pressed, setPressed] = useState(false);
  const r = Math.round(w * 0.105); // the slab's own corner (subjectArt.ts)
  const face = <Face t={t} compact={compact} />;
  return (
    <View style={{ width: w, height: h }}>
      <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={t.soon ? `${t.title} Wit Cards, coming soon` : `${t.title}. ${t.line}`}
        style={{ borderRadius: r }}
        onPressIn={() => { if (moves) { if (!pressed) setPressed(true); lift.set(withSpring(1, spring)); } }}
        onPressOut={() => { if (moves) lift.set(withSpring(0, spring)); }}
        onPress={() => (moves ? setTimeout(() => startTransition(go), 160) : afterPaint(go))}>
        <DeckSlot id={t.id} lift={lift} still={!moves} index={index} dark={scheme === "dark"} pressed={pressed} />
        <View testID={`home-tile-${t.id}-card`} style={[styles.card, { width: w, height: h, borderRadius: r, boxShadow: `0 10px 22px -12px ${colors.shadow}` }]}>
          {/* the owner's slab fills the card (it carries the name itself); a plain glass card with the name is its
              placeholder until it loads, and the tile itself offline; the name stays in the accessibility label */}
          <SubjectArt testID={`home-tile-${t.id}-art`} id={t.id} radius={r} defer={!art}
            placeholder={<GlassCard blush radius={r} style={StyleSheet.absoluteFill}><View style={[styles.ph, compact && styles.phCompact]}>{face}</View></GlassCard>} />
          {/* Soon sits in the slab's top-right corner, clear of the printed name at the bottom */}
          {t.soon ? <View testID={`home-tile-${t.id}-soon`} pointerEvents="none" style={[styles.soon, { top: Math.round(r * 0.55), right: Math.round(r * 0.55), backgroundColor: colors.barFillStill, borderColor: colors.hairline }]}>
            <T variant="caption" tone="secondary" style={styles.soonText}>Soon</T>
          </View> : null}
        </View>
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
  grid: { alignSelf: "center" },
  row: { flexDirection: "row" },
  card: {},
  ph: { flex: 1, padding: 16, justifyContent: "flex-end" },
  phCompact: { padding: 14 },
  soon: { position: "absolute", height: 18, paddingHorizontal: 7, borderRadius: 9, borderWidth: 1, justifyContent: "center" },
  soonText: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4 },
  top: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between" },
  words: { gap: 3 },
  titleCompact: { fontSize: 19, lineHeight: 24, letterSpacing: -0.5 },
  line: { fontFamily: "Geist-400", fontSize: 12.5 },
  lineCompact: { fontFamily: "Geist-400", fontSize: 12 },
});
