import React, { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, StyleSheet, View, useWindowDimensions } from "react-native";
import { Image } from "expo-image";
import Svg, { Circle, G, Text as SvgText } from "react-native-svg";
import { T } from "./ui";
import { colors, radius, space } from "@/src/theme";
import { BACKEND } from "@/src/api/client";

// Witcircle V8 card factory: a card's picture is a real source figure (an NCERT figure with its printed labels covered
// and lettered, or a question's own printed figure), kept in the server's storage. It is fetched only when the card is
// shown and kept on the phone (expo-image's disk cache), so the app itself stays small.
export type Mark = { letter: string; x: number; y: number };
export type Picture = { id: string; sha: string; w: number; h: number; marks?: Mark[] };

// The letters sit on a white book page, so their colours stay the same in both themes.
const MARK = { target: "#B45309", paper: "#FFFFFF", letter: "#111827", ring: "#374151" };
const BACKDROP = "rgba(0,0,0,0.86)"; // the enlarged picture's dim, the same in both themes
const MIN_LETTER = 9; // a letter circle's radius on screen at least
const LOAD_SECONDS = 15; // a picture still loading after this offers "Tap to try again" (a stalled network)

export const pictureUri = (p: Picture) => `${BACKEND}/api/rf/pictures/${encodeURIComponent(p.id)}?v=${encodeURIComponent(p.sha)}`;

function Drawn({ picture, target, width, height, testID }: { picture: Picture; target?: string; width: number; height: number; testID: string }) {
  const [state, setState] = useState<"loading" | "shown" | "failed">("loading");
  const [tries, setTries] = useState(0);
  const r = Math.max(MIN_LETTER * picture.w / width, picture.w / 34);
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
    {state === "failed" ? <Pressable testID={`${testID}-retry`} style={[StyleSheet.absoluteFill, styles.center]} onPress={() => { setState("loading"); setTries(tries + 1); }}
      accessibilityRole="button" accessibilityLabel="The picture did not load. Tap to try again">
      <T size={12} w="bold" color={MARK.letter} style={{ textAlign: "center" }}>The picture did not load.{"\n"}Tap to try again.</T>
    </Pressable> : null}
  </View>;
}

/** "author · licence · where from": a long author is cut to two lines, the licence and source always show. */
function Credit({ text, testID, lines = 2 }: { text: string; testID: string; lines?: number }) {
  const parts = text.split(" · ");
  const tail = parts.length >= 3 ? 2 : parts.length - 1; // "NCERT Biology XI, Figure 3.2 · © NCERT": the "© NCERT" line too
  const author = parts.slice(0, parts.length - tail).join(" · "), rest = parts.slice(parts.length - tail).join(" · ");
  return <View testID={testID}>
    <T size={11} color={colors.muted} numberOfLines={lines}>{author}</T>
    {rest ? <T testID={`${testID}-licence`} size={11} color={colors.muted} numberOfLines={1}>{rest}</T> : null}
  </View>;
}

/** The picture fitted into the card (at most `maxH` high); a tap opens it large. The round's clock keeps running. */
export function CardPicture({ picture, target, title, credit, maxH, testID, creditLines }: { picture: Picture; target?: string; title?: string; credit?: string; maxH: number; testID: string; creditLines?: number }) {
  const [w, setW] = useState(0), [big, setBig] = useState(false);
  const screen = useWindowDimensions();
  const height = Math.min(w * picture.h / picture.w, maxH), width = height * picture.w / picture.h;
  const bigW = Math.min(screen.width - 24, (screen.height * 0.78) * picture.w / picture.h), bigH = bigW * picture.h / picture.w;
  return <View testID={testID} style={styles.panel}>
    {title || target ? <View style={styles.heading}>
      {title ? <T testID={`${testID}-title`} size={10} w="bold" color={colors.muted} style={{ flex: 1 }}>{title}</T> : null}
      {target ? <T testID={`${testID}-target`} size={11} w="heavy" color={colors.custom_neonAmber}>LABEL {target}</T> : null}
    </View> : null}
    <Pressable testID={`${testID}-open`} onPress={() => setBig(true)} accessibilityRole="imagebutton" accessibilityLabel={`${title || "Picture"}. Show it large`}
      style={styles.paper} onLayout={(e) => setW(Math.round(e.nativeEvent.layout.width))}>
      {w ? <Drawn picture={picture} target={target} width={width} height={height} testID={testID} /> : null}
    </Pressable>
    {credit ? <Credit text={credit} testID={`${testID}-credit`} lines={creditLines} /> : null}
    {big ? <Modal visible transparent animationType="fade" onRequestClose={() => setBig(false)} supportedOrientations={["portrait"]}>
      <Pressable testID={`${testID}-big`} style={styles.backdrop} onPress={() => setBig(false)} accessibilityRole="button" accessibilityLabel="Close the large picture">
        <View style={styles.bigPaper}><Drawn picture={picture} target={target} width={bigW} height={bigH} testID={`${testID}-big`} /></View>
        <T size={12} w="bold" color={MARK.paper}>Tap anywhere to close{credit ? " · " + credit : ""}</T>
      </Pressable>
    </Modal> : null}
  </View>;
}

/** A card's figure (diagram kind "picture"): a lettered NCERT figure (`target` is the letter asked) or the question's
 * own printed figure (no target). */
export type PictureSpec = { kind: "picture"; target: string; title: string; note: string; credit: string; picture: Picture };
export function PictureDiagram({ diagram, testID, compact }: { diagram: PictureSpec; testID: string; compact?: boolean }) {
  const screen = useWindowDimensions();
  // at most this high in a card, so the four options stay on screen on a small phone (as the other figures);
  // compact: a duel, whose scoreboard takes room above the card
  const maxH = compact ? (screen.height < 760 ? 104 : 170) : screen.height < 760 ? 172 : 205;
  return <CardPicture picture={diagram.picture} target={diagram.target || undefined} title={diagram.title} credit={diagram.credit}
    maxH={maxH} testID={testID} creditLines={compact && screen.height < 760 ? 1 : 2} />;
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
  center: { alignItems: "center", justifyContent: "center" },
  backdrop: { flex: 1, backgroundColor: BACKDROP, alignItems: "center", justifyContent: "center", gap: 12, padding: 12 },
  bigPaper: { backgroundColor: MARK.paper, borderRadius: radius.md, overflow: "hidden", padding: 4 },
});
