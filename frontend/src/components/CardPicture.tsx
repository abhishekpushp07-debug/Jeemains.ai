import React, { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, View, useWindowDimensions } from "react-native";
import { Image } from "expo-image";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Svg, { Circle, G, Text as SvgText } from "react-native-svg";
import { Icon, T } from "./ui";
import { PictureZoom } from "./PictureZoom";
import { colors, radius, space } from "@/src/theme";
import { BACKEND } from "@/src/api/client";

// Witcircle V8 card factory: a card's picture is a real source figure (an NCERT figure with its printed labels covered
// and lettered, or a question's own printed figure), kept in the server's storage. It is fetched only when the card is
// shown and kept on the phone (expo-image's disk cache), so the app itself stays small.
export type Mark = { letter: string; x: number; y: number };
export type Picture = { id: string; sha: string; w: number; h: number; marks?: Mark[] };

// The letters sit on a white book page, so their colours stay the same in both themes.
const MARK = { target: "#B45309", paper: "#FFFFFF", letter: "#111827", ring: "#374151" };
const MIN_LETTER = 9; // a letter circle's radius on screen at least
const LOAD_SECONDS = 15; // a picture still loading after this offers "Tap to try again" (a stalled network)

export const pictureUri = (p: Picture) => `${BACKEND}/api/rf/pictures/${encodeURIComponent(p.id)}?v=${encodeURIComponent(p.sha)}`;

function Drawn({ picture, target, width, height, testID, retry = true }: { picture: Picture; target?: string; width: number; height: number; testID: string; retry?: boolean }) {
  const [state, setState] = useState<"loading" | "shown" | "failed">("loading");
  const [tries, setTries] = useState(0);
  // a letter circle: at least MIN_LETTER on screen, but never wider than half the gap to its nearest neighbour (never
  // under 6 px), so no letter hides another where the figure is shown small (iteration 232)
  const near = useMemo(() => {
    const m = picture.marks || [];
    let d = Infinity;
    for (let i = 0; i < m.length; i++) for (let j = i + 1; j < m.length; j++) d = Math.min(d, Math.hypot(m[i].x - m[j].x, m[i].y - m[j].y));
    return d;
  }, [picture.marks]);
  const r = Math.max(Math.min(Math.max(MIN_LETTER * picture.w / width, picture.w / 34), near * 0.48), 6 * picture.w / width);
  useEffect(() => {
    if (state !== "loading") return;
    const t = setTimeout(() => setState((s) => (s === "loading" ? "failed" : s)), LOAD_SECONDS * 1000);
    return () => clearTimeout(t);
  }, [state, tries]);
  return <View style={{ width, height }}>
    <Image key={tries} testID={`${testID}-image`} source={{ uri: pictureUri(picture) }} style={{ width, height }} contentFit="contain" cachePolicy="disk"
      onLoad={() => setState("shown")} onError={() => setState("failed")} accessibilityIgnoresInvertColors />
    {state === "shown" && picture.marks?.length ? <Svg testID={`${testID}-letters`} style={StyleSheet.absoluteFill} width={width} height={height} viewBox={`0 0 ${picture.w} ${picture.h}`}>
      {picture.marks.map((m) => {
        const on = m.letter === target;
        return <G key={m.letter}>
          <Circle cx={m.x} cy={m.y} r={r} fill={on ? MARK.target : MARK.paper} stroke={on ? MARK.target : MARK.ring} strokeWidth={r * 0.16} />
          <SvgText testID={`${testID}-letter-${m.letter.toLowerCase()}`} x={m.x} y={m.y + r * 0.4} textAnchor="middle" fontSize={r * 1.15} fontWeight="bold" fill={on ? MARK.paper : MARK.letter}>{m.letter}</SvgText>
        </G>;
      })}
    </Svg> : null}
    {state === "loading" ? <View style={[StyleSheet.absoluteFill, styles.center]}><ActivityIndicator color={colors.muted} /></View> : null}
    {state === "failed" && !retry ? <View style={[StyleSheet.absoluteFill, styles.center]}>
      <T size={12} w="bold" color={MARK.letter} style={{ textAlign: "center" }}>The picture did not load.{"\n"}Close it and try again.</T>
    </View> : null}
    {state === "failed" && retry ? <Pressable testID={`${testID}-retry`} style={[StyleSheet.absoluteFill, styles.center]} onPress={() => { setState("loading"); setTries(tries + 1); }}
      accessibilityRole="button" accessibilityLabel="The picture did not load. Tap to try again">
      <T size={12} w="bold" color={MARK.letter} style={{ textAlign: "center" }}>The picture did not load.{"\n"}Tap to try again.</T>
    </Pressable> : null}
  </View>;
}

/** "author · licence · where from": a long author is cut to two lines, the licence and source always show.
 * `slim`: one line, the licence and source first (so they always show) and the author after them. */
function Credit({ text, testID, lines = 2, color = colors.muted, slim }: { text: string; testID: string; lines?: number; color?: string; slim?: boolean }) {
  const parts = text.split(" · ");
  const tail = parts.length >= 3 ? 2 : parts.length - 1; // "NCERT Biology XI, Figure 3.2 · © NCERT": the "© NCERT" line too
  const author = parts.slice(0, parts.length - tail).join(" · "), rest = parts.slice(parts.length - tail).join(" · ");
  if (slim) return <T testID={testID} size={10} color={color} numberOfLines={1}>{rest ? `${rest} · ${author}` : author}</T>;
  return <View testID={testID}>
    <T size={11} color={color} numberOfLines={lines}>{author}</T>
    {rest ? <T testID={`${testID}-licence`} size={11} color={color} numberOfLines={1}>{rest}</T> : null}
  </View>;
}

/** The picture fitted into the card (at most `maxH` high); a tap opens it large. The round's clock keeps running.
 * `slim` (a short screen, little room): no heading, a one-line credit. `chip` (a long question): a small picture beside
 * its credit, so the question and its four options keep the screen (iteration 227). */
export function CardPicture({ picture, target, title, credit, maxH, testID, creditLines, slim, chip, link, room, minPic = 48 }: { picture: Picture; target?: string; title?: string; credit?: string; maxH: number; testID: string; creditLines?: number; slim?: boolean; chip?: boolean; link?: boolean; room?: number; minPic?: number }) {
  const [w, setW] = useState(0), [big, setBig] = useState(false), [panelH, setPanelH] = useState(0), [paperH, setPaperH] = useState(0);
  const screen = useWindowDimensions(), insets = useSafeAreaInsets();
  // room: the measured height the whole panel may take; the picture gets it less the panel's own heading and credit
  // ("chrome": the panel's height less the picture's, both from the same layout pass; iteration 230). minPic: the
  // picture's own floor (a photo to name, a lettered figure), not the panel's
  const padV = slim ? 2 : 4, chrome = panelH && paperH ? Math.max(0, panelH - (paperH - 2 * padV)) : 0;
  const cap = room === undefined ? maxH : Math.max(minPic, room - chrome);
  const height = Math.min(w * picture.h / picture.w, maxH, cap), width = height * picture.w / picture.h;
  // the large picture: the screen's width, or its height less the close button, help line, credit and the phone's notch / home bar
  const bigW = Math.min(screen.width - 32, (screen.height - 230 - insets.top - insets.bottom) * picture.w / picture.h), bigH = bigW * picture.h / picture.w;
  const zoom = big ? <PictureZoom width={bigW} height={bigH} onClose={() => setBig(false)} testID={`${testID}-big`}
    footer={credit ? <Credit text={credit} testID={`${testID}-big-credit`} lines={3} color={MARK.paper} /> : null}>
    <Drawn picture={picture} target={target} width={bigW} height={bigH} testID={`${testID}-big`} retry={false} />
  </PictureZoom> : null;
  if (link) {  // no room even for a small picture (a very long question): one line that opens it, the credit kept
    return <View testID={testID} style={[styles.panel, styles.slim]}>
      <Pressable testID={`${testID}-open`} onPress={() => setBig(true)} accessibilityRole="button" accessibilityLabel={`See the picture${title ? ": " + title : ""}`} style={styles.linkRow} hitSlop={6}>
        <Icon name="image-outline" size={18} color={colors.onSurface} />
        <T size={12} w="bold" color={colors.onSurface}>See the picture</T>
      </Pressable>
      {credit ? <Credit text={credit} testID={`${testID}-credit`} slim /> : null}
      {zoom}
    </View>;
  }
  if (chip) {
    const cw = Math.min(maxH * picture.w / picture.h, 120), ch = cw * picture.h / picture.w;
    return <View testID={testID} style={[styles.panel, styles.chip]}>
      <Pressable testID={`${testID}-open`} onPress={() => setBig(true)} accessibilityRole="imagebutton" accessibilityLabel={`${title || "Picture"}. Show it large`}
        style={[styles.paper, styles.chipPaper]}>
        <Drawn picture={picture} target={target} width={cw} height={ch} testID={testID} />
      </Pressable>
      <View style={styles.chipText}>
        {title ? <T testID={`${testID}-title`} size={10} w="bold" color={colors.muted} numberOfLines={1}>{title}</T> : null}
        <T size={11} w="bold" color={colors.onSurface} numberOfLines={1}>Tap to see it large</T>
        {credit ? <Credit text={credit} testID={`${testID}-credit`} slim /> : null}
      </View>
      {zoom}
    </View>;
  }
  return <View testID={testID} style={[styles.panel, slim && styles.slim]} onLayout={(e) => setPanelH(Math.round(e.nativeEvent.layout.height))}>
    {title && !slim ? <View style={styles.heading}>
      <T testID={`${testID}-title`} size={10} w="bold" color={colors.muted} style={{ flex: 1 }}>{title}</T>
      {target ? <T testID={`${testID}-target`} size={11} w="heavy" color={colors.custom_neonAmber}>LABEL {target}</T> : null}
    </View> : target && !slim ? <View style={styles.heading}>
      <T testID={`${testID}-target`} size={11} w="heavy" color={colors.custom_neonAmber}>LABEL {target}</T>
    </View> : null}
    <Pressable testID={`${testID}-open`} onPress={() => setBig(true)} accessibilityRole="imagebutton" accessibilityLabel={`${title || "Picture"}. Show it large`}
      style={[styles.paper, slim && styles.slimPaper]} onLayout={(e) => { setW(Math.round(e.nativeEvent.layout.width)); setPaperH(Math.round(e.nativeEvent.layout.height)); }}>
      {w ? <Drawn picture={picture} target={target} width={width} height={height} testID={testID} /> : null}
    </Pressable>
    {credit ? <Credit text={credit} testID={`${testID}-credit`} lines={creditLines} slim={slim} /> : null}
    {zoom}
  </View>;
}

/** A card's figure (diagram kind "picture"): a lettered NCERT figure (`target` is the letter asked) or the question's
 * own printed figure (no target). */
export type PictureSpec = { kind: "picture"; target: string; title: string; note: string; credit: string; picture: Picture; context?: boolean };
export function PictureDiagram({ diagram, testID, compact, rows, long, fit }: { diagram: PictureSpec; testID: string; compact?: boolean; rows?: boolean; long?: boolean; fit?: number }) {
  const screen = useWindowDimensions();
  // at most this high in a card, so the four options stay on screen on a small phone (as the other figures);
  // compact: a duel, whose scoreboard takes room above the card. Smaller still when the options sit one per row or
  // the picture is only the question's context (iteration 226), and on a short screen with no heading and a one-line
  // credit (iteration 227: at 340 x 720 option D was still 30-45 px under the bar); a long question's picture is a chip
  const small = screen.height < 760, tight = !!rows || !!diagram.context, slim = small && tight;
  // a question's context picture shows no letters: they mean nothing for a text question and clash with its A-D
  // options (iteration 233; the server sends none since, this covers a card a phone already holds)
  const picture = diagram.context && diagram.picture.marks?.length ? { ...diagram.picture, marks: [] } : diagram.picture;
  if (fit !== undefined) {  // measured (usePictureFit): the picture takes the room there is
    const common = { picture, title: diagram.title, credit: diagram.credit, testID };
    // only a question's context picture may shrink to a chip or a one-line button; when the picture is the question
    // (a photo to name, a lettered figure) it keeps a size to be read at (iteration 229)
    if (diagram.context && (long || fit < 120)) {
      return fit >= 60 ? <CardPicture key={`${diagram.picture.id}-chip`} {...common} maxH={Math.min(compact ? 52 : 64, fit - 12)} chip />
        : <CardPicture key={`${diagram.picture.id}-link`} {...common} maxH={0} link />;
    }
    // measured, so no fixed duel cap (iteration 230: a duel's pictures were 104 px with 190 px free)
    const cap = small ? 172 : 205;
    // a picture with letters (either card about it) gets the lettered floor (iteration 231)
    const floor = diagram.context ? 48 : diagram.picture.marks?.length ? (small ? 124 : 140) : small ? 112 : 130;
    return <CardPicture key={`${diagram.picture.id}-fit`} {...common} target={diagram.target || undefined} maxH={cap} room={fit} minPic={floor}
      creditLines={compact && small ? 1 : 2} slim={slim || fit < 200} />;
  }
  if (long && diagram.context) return <CardPicture key={`${diagram.picture.id}-chip`} picture={picture} title={diagram.title} credit={diagram.credit} maxH={compact ? 52 : 64} testID={testID} chip />;
  const maxH = compact ? (tight ? (small ? 64 : 140) : small ? 104 : 170) : tight ? (small ? 84 : 160) : small ? 172 : 205;
  return <CardPicture key={`${diagram.picture.id}-fixed`} picture={picture} target={diagram.target || undefined} title={diagram.title} credit={diagram.credit}
    maxH={maxH} testID={testID} creditLines={compact && small ? 1 : 2} slim={slim} />;
}

export type Reveal = Picture & { title: string; credit: string };
type Sourced = { reveal?: Reveal | null; source?: { credit?: string } | null };

/** Shown only after a card is answered: the book's figure the card is about (its labels left on), and where the card is from. */
export function AfterAnswer({ card: any_, testID }: { card: object; testID: string }) {
  const card = any_ as Sourced;
  if (!card.reveal && !card.source?.credit) return null;
  return <View style={{ gap: space.xs }}>
    {card.reveal ? <CardPicture picture={card.reveal} title={card.reveal.title} credit={card.reveal.credit} maxH={190} testID={`${testID}-reveal`} /> : null}
    {card.source?.credit ? <T testID={`${testID}-source`} size={11} color={colors.muted}>Source: {card.source.credit}</T> : null}
  </View>;
}

const styles = StyleSheet.create({
  panel: { backgroundColor: colors.surface, borderRadius: radius.md, padding: space.sm, borderWidth: 1, borderColor: colors.border, gap: 2 },
  heading: { flexDirection: "row", alignItems: "center", gap: space.sm },
  paper: { backgroundColor: MARK.paper, borderRadius: radius.sm, alignItems: "center", overflow: "hidden", paddingVertical: 4 },
  slim: { padding: space.xs },
  slimPaper: { paddingVertical: 2 },
  chip: { flexDirection: "row", alignItems: "center", gap: space.sm, padding: space.xs },
  chipPaper: { paddingVertical: 0, justifyContent: "center" },
  chipText: { flex: 1, gap: 2 },
  linkRow: { flexDirection: "row", alignItems: "center", gap: space.xs, minHeight: 28 },
  center: { alignItems: "center", justifyContent: "center" },
});
