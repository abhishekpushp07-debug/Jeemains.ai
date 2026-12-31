// The 2×2 glass grid on Home (Revision 2, pocket r2-d). Pocket L1: each tile is the owner's logo (src/witcards/subjectArt.ts).
// Phase 26: each tile is a deck folder (DeckFolder.tsx); size, spacing, text and tint unchanged.
import { useRouter } from "expo-router";
import { useEffect } from "react";
import { Platform, StyleSheet, View } from "react-native";

import { CLASS_LINE, COLLEGES_LINE } from "@/src/explore/explore";
import { PressScale } from "@/src/glass/Glass";
import { Icon, type IconName } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { useAfterFirstPaint } from "@/src/witcards/SubjectArt";
import { type ArtId } from "@/src/witcards/subjectArt";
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

/** Phase 141 (REQ-14104, JRN-14106): CRED-like soft circles. Phones: 3 per row (2 rows); from 560 px (unfolded fold,
 *  tablet) and the wide shelf: all 6 in one row. Each cell is a circle of clean glass with a monochrome line icon and the
 *  plain label below. Pure arithmetic on the width Home passes in, so a fold / unfold / rotate re-lays in the same frame. */
export function gridLayout(avail: number, _wideShelf = false): { cols: number; gap: number; w: number; h: number; d: number } {
  const cols = avail < 560 ? 3 : 6;
  const gap = cols === 3 ? 12 : 16;
  const w = Math.floor(Math.min(cols === 3 ? 124 : 132, (avail - gap * (cols - 1)) / cols));
  const d = Math.min(cols === 3 ? 100 : 104, w - 6); // the circle
  return { cols, gap, w, h: d + 52, d };
}

const ICON: Record<string, IconName> = { physics: "atom", chemistry: "flask", mathematics: "pi", english: "book", lr: "concept", colleges: "college", botany: "leaf", zoology: "paw", profile: "me" };

export function ExploreGrid({ exam, compact, width, wideShelf = false }: { exam: Exam; compact: boolean; width: number; wideShelf?: boolean }) {
  const tiles = TILES[exam];
  const L = gridLayout(width, wideShelf);
  const rows: TileData[][] = [];
  for (let i = 0; i < tiles.length; i += L.cols) rows.push(tiles.slice(i, i + L.cols));
  const ready = useAfterFirstPaint();
  // Phase 102 (web, async routes): once Home has settled, fetch the code of the screens its tiles open, so a tap does not
  // wait on a chunk download (measured ~0.4–0.7 s at Fast 4G). Same chunks the router loads; native has no chunks.
  useEffect(() => {
    if (!ready || Platform.OS !== "web") return;
    const t = setTimeout(() => {
      void import("@/app/subject/[subject]").catch(() => undefined);
      void import("@/app/colleges/index").catch(() => undefined);
      void import("@/app/colleges/[id]").catch(() => undefined);
    }, 2500);
    return () => clearTimeout(t);
  }, [ready]);
  return (
    <View testID="home-explore-grid" style={[styles.grid, { gap: compact ? 14 : 18, width: L.w * L.cols + L.gap * (L.cols - 1) }]}>
      {rows.map((row, r) => (
        <View key={r} style={[styles.row, { gap: L.gap }]}>
          {row.map((t) => <Tile key={t.id} t={t} w={L.w} d={L.d} />)}
        </View>
      ))}
    </View>
  );
}

/** One entry: a soft glass circle (fill + 1 hairline rim; its 1 soft shadow on an empty under-layer) with a monochrome
 *  line icon, the plain label and a quiet line below, and at most one small badge ("Soon"). */
function Tile({ t, w, d }: { t: TileData; w: number; d: number }) {
  const router = useRouter();
  const { colors } = useTheme();
  const note = useNote();
  const go = () => { if (t.soon) note(`${t.title} Wit Cards are coming soon`); else router.push(t.href as never); };
  return (
    <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={t.soon ? `${t.title} Wit Cards, coming soon` : `${t.title}. ${t.line}`}
      onPress={() => afterPaint(go)} style={[styles.tile, { width: w }]}>
      <View style={{ width: d, height: d }}>
        <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: d / 2, boxShadow: `0 10px 24px -12px ${colors.dropShadow}` }]} />
        <View testID={`home-tile-${t.id}-card`} style={[styles.circle, { width: d, height: d, borderRadius: d / 2, backgroundColor: colors.glassTop, borderColor: colors.rim }]}>
          <Icon name={ICON[t.id] ?? "book"} size={Math.round(d * 0.32)} strokeWidth={1.5} color={t.soon ? colors.iconMuted : colors.onSurface} />
        </View>
        {t.soon ? <View testID={`home-tile-${t.id}-soon`} pointerEvents="none" style={[styles.soon, { backgroundColor: colors.surfaceInverse }]}>
          <T variant="caption" style={[styles.soonText, { color: colors.onSurfaceInverse }]}>SOON</T>
        </View> : null}
      </View>
      <View style={styles.words}>
        <T testID={`home-tile-${t.id}-title`} variant="label" numberOfLines={1} style={styles.title}>{t.title}</T>
        <T testID={`home-tile-${t.id}-line`} variant="caption" tone="tertiary" numberOfLines={1} style={styles.line}>{t.line}</T>
      </View>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  grid: { alignSelf: "center" },
  row: { flexDirection: "row" },
  tile: { alignItems: "center", gap: 10, minHeight: 44 },
  circle: { borderWidth: 1, alignItems: "center", justifyContent: "center" },
  // the one small badge, on the circle's bottom edge
  soon: { position: "absolute", bottom: -6, alignSelf: "center", height: 20, paddingHorizontal: 8, borderRadius: 10, justifyContent: "center" },
  soonText: { fontSize: 10, lineHeight: 12, letterSpacing: 1, fontFamily: "Geist-600" },
  words: { alignItems: "center", gap: 2 },
  title: { fontSize: 16, lineHeight: 20, fontFamily: "Geist-600" },
  line: { fontFamily: "Geist-400", fontSize: 12, lineHeight: 15 },
});
