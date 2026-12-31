// The glass grid on Home (Revision 2, pocket r2-d). Pocket L1: each tile carries the owner's logo (src/witcards/subjectArt.ts).
// Phase 141 revision 2 (REQ-14111/14112, JRN-14107): the owner's 2-column large rounded-square tiles are back with his
// colourful subject art and coloured words, drawn as clean clear glass: a near-transparent fill, one thin light hairline
// (a faint hint of the subject colour), one very soft shadow. The owner's tile pictures had the bevelled frosted slab
// baked in with the icon, so the icons are icon-only cutouts of those same pictures (assets/images/tiles, made by
// memory/product/phase141/cutout_r2.py: the slab un-mixed away, colours untouched) and the printed word is live text in
// the word's own colour (a shade darker / lighter where needed for 4.5:1).
import { Image } from "expo-image";
import { useRouter } from "expo-router";
import { useEffect } from "react";
import { Platform, StyleSheet, View } from "react-native";

import { CLASS_LINE, COLLEGES_LINE } from "@/src/explore/explore";
import { PressScale } from "@/src/glass/Glass";
import { useNote } from "@/src/note/Note";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { useAfterFirstPaint } from "@/src/witcards/SubjectArt";
import { TILE_ASPECT, type ArtId } from "@/src/witcards/subjectArt";
import { afterPaint } from "@/src/kit/afterPaint";

// Pocket L2 (owner's final layout): 6 tiles per exam, 2 columns × 3 rows, in this order, each the owner's logo.
// NEET has no Biology tile: Botany and Zoology open Biology focused on that group. English and LR have no Wit Cards yet:
// a small "Soon" pill in the corner and the soft note on tap. `word`: the name as the owner's tile prints it.
type TileData = { id: ArtId; title: string; word?: string; line: string; href?: string; soon?: boolean };
const TILES: Record<Exam, TileData[]> = {
  JEE: [
    { id: "physics", title: "Physics", line: CLASS_LINE, href: "/subject/physics" },
    { id: "chemistry", title: "Chemistry", line: CLASS_LINE, href: "/subject/chemistry" },
    { id: "mathematics", title: "Maths", line: CLASS_LINE, href: "/subject/mathematics" },
    { id: "english", title: "English", line: "Coming soon", soon: true },
    { id: "lr", title: "LR", line: "Coming soon", soon: true },
    { id: "colleges", title: "Colleges", word: "College", line: COLLEGES_LINE.JEE, href: "/colleges" },
  ],
  NEET: [
    { id: "botany", title: "Botany", line: CLASS_LINE, href: "/subject/biology?group=botany" },
    { id: "zoology", title: "Zoology", line: CLASS_LINE, href: "/subject/biology?group=zoology" },
    { id: "physics", title: "Physics", line: CLASS_LINE, href: "/subject/physics" },
    { id: "chemistry", title: "Chemistry", line: CLASS_LINE, href: "/subject/chemistry" },
    { id: "colleges", title: "Colleges", word: "College", line: COLLEGES_LINE.NEET, href: "/colleges" },
    { id: "profile", title: "Profile", line: "Your account", href: "/me" },
  ],
};

// the icon-only art (light: un-mixed against the white slab; dark: the same icon kept in its own light colours)
const ART: Partial<Record<ArtId, { light: number; dark: number }>> = {
  physics: { light: require("@/assets/images/tiles/physics.webp"), dark: require("@/assets/images/tiles/physics_dark.webp") },
  chemistry: { light: require("@/assets/images/tiles/chemistry.webp"), dark: require("@/assets/images/tiles/chemistry_dark.webp") },
  mathematics: { light: require("@/assets/images/tiles/mathematics.webp"), dark: require("@/assets/images/tiles/mathematics_dark.webp") },
  english: { light: require("@/assets/images/tiles/english.webp"), dark: require("@/assets/images/tiles/english_dark.webp") },
  lr: { light: require("@/assets/images/tiles/lr.webp"), dark: require("@/assets/images/tiles/lr_dark.webp") },
  colleges: { light: require("@/assets/images/tiles/colleges.webp"), dark: require("@/assets/images/tiles/colleges_dark.webp") },
  botany: { light: require("@/assets/images/tiles/botany.webp"), dark: require("@/assets/images/tiles/botany_dark.webp") },
  zoology: { light: require("@/assets/images/tiles/zoology.webp"), dark: require("@/assets/images/tiles/zoology_dark.webp") },
  profile: { light: require("@/assets/images/tiles/profile.webp"), dark: require("@/assets/images/tiles/profile_dark.webp") },
};

/** The printed word's colour per tile: the owner's red (Zoology blue, Botany green), as text colours with ≥ 4.5:1 on
 *  the clear tile in each mode; `hint` is the same hue for the tile's hairline. */
const RED = { light: "#C8231B", dark: "#FF7A6E", hint: "232,60,50" };
const WORD: Partial<Record<ArtId, { light: string; dark: string; hint: string }>> = {
  zoology: { light: "#1C66C4", dark: "#8CC2FF", hint: "70,150,235" },
  botany: { light: "#23782A", dark: "#7FDB88", hint: "70,175,80" },
  chemistry: { ...RED, hint: "60,180,200" },
  physics: { ...RED, hint: "225,170,60" },
  english: { ...RED, hint: "150,140,225" },
  lr: { ...RED, hint: "90,140,220" },
};

/** Phones: 2 columns of the owner's tile shape (TILE_ASPECT), size-capped, the grid centred with even gaps. Fold-open /
 *  tablet portrait / small landscape: 3 columns (2 rows). A wide landscape screen (≥ 1100 px): one shelf of 6. Pure
 *  arithmetic on the width Home passes in, so a fold / unfold / rotate re-lays in the same frame (no measuring pass). */
export function gridLayout(avail: number, wideShelf: boolean): { cols: number; gap: number; w: number; h: number } {
  const cols = avail < 560 ? 2 : wideShelf ? 6 : 3;
  const gap = cols === 2 ? 14 : cols === 3 ? 20 : 18;
  const cap = cols === 2 ? 190 : cols === 3 ? (avail >= 760 ? 228 : 208) : 160;
  const w = Math.floor(Math.min(cap, (avail - gap * (cols - 1)) / cols));
  return { cols, gap, w, h: Math.round(w / TILE_ASPECT) };
}

export function ExploreGrid({ exam, compact, width, wideShelf = false }: { exam: Exam; compact: boolean; width: number; wideShelf?: boolean }) {
  const tiles = TILES[exam];
  const L = gridLayout(width, wideShelf);
  const rows: TileData[][] = [];
  for (let i = 0; i < tiles.length; i += L.cols) rows.push(tiles.slice(i, i + L.cols));
  // the icons come in once Home has painted and gone idle (the words and the glass are there from the first frame)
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
    <View testID="home-explore-grid" style={[styles.grid, { gap: L.gap }]}>
      {rows.map((row, r) => (
        <View key={r} style={[styles.row, { gap: L.gap }]}>
          {row.map((t) => <Tile key={t.id} t={t} w={L.w} h={L.h} art={ready} compact={compact} />)}
        </View>
      ))}
    </View>
  );
}

/** One tile: clear glass (near-transparent fill + one thin light hairline + one very soft shadow), the owner's icon, the
 *  coloured word under it and, for English / LR, a "Soon" pill in the top-right corner. */
function Tile({ t, w, h, art, compact }: { t: TileData; w: number; h: number; art: boolean; compact: boolean }) {
  const router = useRouter();
  const { colors, scheme } = useTheme();
  const note = useNote();
  const dark = scheme === "dark";
  const go = () => { if (t.soon) note(`${t.title} Wit Cards are coming soon`); else router.push(t.href as never); };
  const r = Math.round(w * 0.105); // the owner's slab corner (subjectArt.ts)
  const ink = WORD[t.id] ?? RED;
  const src = ART[t.id];
  const icon = Math.round(w * 0.7); // the cutouts' window is 0.707 of the slab's width, so the icons keep the slab's scale
  return (
    <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={t.soon ? `${t.title} Wit Cards, coming soon` : `${t.title}. ${t.line}`}
      onPress={() => afterPaint(go)} style={{ width: w, height: h, borderRadius: r }}>
      <View testID={`home-tile-${t.id}-card`} style={[styles.card, {
        width: w, height: h, borderRadius: r,
        backgroundColor: dark ? "rgba(255,255,255,0.035)" : "rgba(255,255,255,0.5)",
        borderColor: dark ? `rgba(${ink.hint},0.26)` : `rgba(${ink.hint},0.22)`,
        boxShadow: dark ? "0 10px 24px -14px rgba(0,0,0,0.6)" : "0 10px 24px -16px rgba(30,40,80,0.22)",
      }]}>
        <View style={{ width: icon, height: icon }}>
          {art && src ? <Image testID={`home-tile-${t.id}-art`} source={dark ? src.dark : src.light} contentFit="contain" transition={120} style={StyleSheet.absoluteFill} accessible={false} /> : null}
        </View>
        <T testID={`home-tile-${t.id}-title`} variant="label" numberOfLines={1} style={[styles.word, compact && styles.wordCompact, { color: dark ? ink.dark : ink.light }]}>{t.word ?? t.title}</T>
        {t.soon ? <View testID={`home-tile-${t.id}-soon`} pointerEvents="none" style={[styles.soon, { top: Math.round(r * 0.6), right: Math.round(r * 0.6), backgroundColor: colors.barFillStill, borderColor: colors.hairline }]}>
          <T variant="caption" tone="secondary" style={styles.soonText}>Soon</T>
        </View> : null}
      </View>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  grid: { alignSelf: "center" },
  row: { flexDirection: "row" },
  card: { borderWidth: 1, alignItems: "center", justifyContent: "center", paddingBottom: 6 },
  word: { marginTop: -4, fontFamily: fonts.bold, fontSize: 18, lineHeight: 23, letterSpacing: -0.3 },
  wordCompact: { fontSize: 16, lineHeight: 20 },
  soon: { position: "absolute", height: 20, paddingHorizontal: 8, borderRadius: 10, borderWidth: 1, justifyContent: "center" },
  soonText: { fontSize: 11, lineHeight: 13, letterSpacing: 0.2 },
});
