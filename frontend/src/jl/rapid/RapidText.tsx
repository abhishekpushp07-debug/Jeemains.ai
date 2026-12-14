import React, { memo, useMemo } from "react";
import { StyleSheet, Text, View } from "react-native";
import { notation as nt } from "@/src/rapid/notation";
import { fonts, rapidColors as colors } from "@/src/jl/theme";
import { flat, parse, rich, type Piece } from "./notation";
import { T } from "./ui";

type Weight = NonNullable<React.ComponentProps<typeof T>["w"]>;
type Props = { text: string; size?: number; testID: string; color?: string; w?: Weight };
// Card text keeps its real scientific notation. Typed indices (x^2, v_max, e^{iπ}, ∫₀^(π/2)) are read by ./notation:
// short ones become ordinary text (x², vₘ); the rest are typeset as real superscripts and subscripts, in the page
// itself on web and by the bundled offline typesetter on phones. Explicit TeX ($…$) goes to the app's KaTeX as before.
// Wit Cards: the phone draws indices the way the web page does (nested text moved off the baseline), so no WebView or
// KaTeX is shipped; explicit TeX ($…$), rare on Rapid Fire cards, is read as plain notation (Wit Cards' own notation).
export const RapidText = memo(function RapidText({ text, size = 16, testID, color = colors.custom_onReading, w = "semibold" }: Props) {
  const explicit = /\$[^$]+\$|\\\(|\\\[/.test(text);
  const line = useMemo(() => {
    if (explicit) return { plain: nt(text.replace(/\$|\\[()[\]]/g, "")), pieces: null };
    const pieces = parse(text), plain = flat(pieces);
    return { plain, pieces: plain == null ? rich(pieces) : null };
  }, [text, explicit]);
  if (line.plain != null) return <T testID={testID} size={size} w={w} color={color} style={styles.text}>{line.plain}</T>;
  return <T testID={testID} size={size} w={w} color={color} style={[styles.text, { lineHeight: Math.round(size * 1.5) }]}>{draw(line.pieces || [], size, { color, fontFamily: fonts[w] })}</T>;
});

// Web: an index is nested text moved off the baseline, so the line keeps its height. Two indices on one base sit in a
// small column; text inside it starts a new block on web, so it is given the line's colour and face again.
function draw(pieces: Piece[], size: number, face: { color: string; fontFamily: string }): React.ReactNode[] {
  const small = Math.max(9, size * 0.72);
  return pieces.map((p, k) => {
    if (typeof p === "string") return p;
    if (p.kind === "keep") return <Text key={k} style={styles.keep}>{draw(p.body, size, face)}</Text>;
    if (p.kind === "both") return <View key={k} style={styles.both}>
      {[p.sup, p.sub].map((body, row) => <Text key={row} style={[face, { fontSize: small, lineHeight: Math.round(small * 1.05) }]}>{draw(body, small, face)}</Text>)}
    </View>;
    return <Text key={k} style={[styles.index, { fontSize: small, top: p.kind === "sup" ? -size * 0.4 : size * 0.2 }]}>{draw(p.body, small, face)}</Text>;
  });
}
const styles = StyleSheet.create({ math: { width: "100%" }, text: { flexShrink: 1 }, index: { position: "relative" }, both: { flexDirection: "column", verticalAlign: "middle" } as object, keep: { whiteSpace: "nowrap" } as object });
