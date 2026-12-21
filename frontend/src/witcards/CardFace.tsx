// Phase 59 (REQ-1241, REQ-1248, REQ-1250): the Inshorts-style Wit Card. The top half (50 %) is the figure: the
// code-drawn diagram (with the formula under it), else the formula, else a subject-hue placeholder (never empty).
// The bottom half is the title (<= 2 lines) and the core (<= 4 lines). Nothing scrolls and nothing is cut: a core
// longer than 4 lines shows its first whole sentences, the rest is in the Power sheet ("More").
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { memo, useEffect, useMemo, useState } from "react";
import { StyleSheet, View } from "react-native";

import { Icon } from "@/src/icons/Icon";
import { type FaceSpec, faceSpec, repeatsFormula } from "@/src/keyfact/fit";
import { KeyFactFace, KeyFactStrip, STRIP_H } from "@/src/keyfact/KeyFactFace";
import { fonts, type Hue, radius, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import type { WitCard } from "./data";
import { BloodGloss, bloodInk } from "./Balloon";
import { type Fit, PAD } from "./fit";
import { Diagram, Formula } from "./WitCardView";

export const FIG = 0.5; // the figure's share of the card (49-52 %)
const FORMULA_H = 52;
const DPAD = 30; // diagram units of room each side, for labels drawn near the plate's edge

/** Phase 76 v2: a gist face would repeat the card's own title and gist (the deck's text half shows both), and a chip
 *  that repeats the card's typeset formula (shown under the figure) would show it twice, so either is a slim glass
 *  subject strip instead of a panel, and the title + gist take the hero room. */
export const stripFace = (card: WitCard) => { const f = card.figure?.url ? faceSpec(card.figure) : null; return f && (!f.chip || repeatsFormula(f, card.formula_svg)) ? f : null; };
/** The figure half's height (the text half is the rest): half the card, or the strip (+ the formula under it). */
export const deckFigH = (card: WitCard, h: number) => (stripFace(card) ? STRIP_H + 28 + (card.formula_svg ? FORMULA_H + 8 : 0) : Math.round(h * FIG));
/** The text half's height the deck fits the title + gist in: as before (half the card), or all the strip leaves. */
export const deckTextH = (card: WitCard, h: number) => (stripFace(card) ? h - deckFigH(card, h) - 1 : Math.round(h * FIG));

export const CardFace = memo(function CardFace({ card, glyphs, subtopic, w, h, hue, index, total, fit, active }: {
  card: WitCard; glyphs: Record<string, string>; subtopic?: string; w: number; h: number; hue: Hue; index: number; total: number; fit: Fit; active: boolean;
}) {
  const { colors, scheme } = useTheme();
  const fh = deckFigH(card, h);
  const inner = w - PAD * 2;
  const d = card.diagram;
  const on = (id: string) => (active ? id : undefined);
  // Phase 62-UI (REQ-1294): a fine blood-red hairline frame, a glossy blood-red left ribbon and a blood-red title
  const frame = scheme === "light" ? "rgba(138,11,18,0.45)" : "rgba(224,48,59,0.55)";
  return <View testID={active ? "witcard-face" : "witcard-face-behind"} accessible={false} style={[styles.card, { width: w, height: h, backgroundColor: colors.surface, borderColor: frame }]}>
    <View testID={on(card.figure?.url || d || card.formula_svg ? "witcard-figure" : "witcard-figure-placeholder")} style={[styles.fig, { height: fh }]}>
      <FigureArt card={card} glyphs={glyphs} fh={fh} inner={inner} hue={hue} faceId={card.figure?.family === "cardface" ? on("keyfact-face") : undefined} active={active} />
    </View>
    <View style={[styles.seam, { backgroundColor: hue.stroke }]} />
    <View style={styles.body}>
      <View style={styles.meta}>
        <T variant="eyebrow" numberOfLines={1} style={[styles.flex, { color: hue.ink }]}>{(subtopic ?? "").toUpperCase()}</T>
        {card.ncert ? <T testID={on("witcard-ncert")} variant="caption" numberOfLines={1} accessibilityLabel={card.ncert} style={{ color: colors.textTertiary }}>{card.ncert.replace(/^NCERT Physics XI, /, "NCERT ")}</T> : null}
        {card.not_in_neet ? <View testID={on("witcard-not-in-neet")} style={[styles.beyond, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
          <T variant="caption" numberOfLines={1} style={{ color: colors.muted }}>Not in NEET 2026 syllabus</T>
        </View> : null}
        {card.beyond_ncert ? <View testID={on("witcard-beyond-ncert")} style={[styles.beyond, { borderColor: colors.borderStrong, backgroundColor: colors.brandTertiary }]}>
          <T variant="caption" numberOfLines={1} style={{ color: colors.onBrandTertiary }}>Beyond NCERT</T>
        </View> : null}
        <T testID={on("witcard-count")} variant="caption" style={{ color: colors.textTertiary }}>{`${index + 1}/${total}`}</T>
      </View>
      <View style={styles.words}>
      <T testID={on("witcard-title")} accessibilityRole="header" numberOfLines={fit.titleLines ?? 2}
        style={{ fontFamily: fonts.semibold, fontSize: fit.title.size, lineHeight: fit.title.line, letterSpacing: -0.4, color: bloodInk(scheme) }}>{card.title}</T>
      <T testID={on("witcard-core")} numberOfLines={fit.lines ?? 4} style={{ fontFamily: fonts.regular, fontSize: fit.core.size, lineHeight: fit.core.line, color: colors.textSecondary }}>{fit.shown}</T>
      </View>
    </View>
    <BloodGloss style={styles.ribbon} testID={on("important-card-border")} />
  </View>;
});

/** The figure's drawing, kept apart so a card turning into the top card does not redraw its SVGs (Q-560). */
const FigureArt = memo(function FigureArt({ card, glyphs, fh, inner, hue, faceId, active }: { card: WitCard; glyphs: Record<string, string>; fh: number; inner: number; hue: Hue; faceId?: string; active?: boolean }) {
  const { colors } = useTheme();
  const d = card.diagram;
  const face = useMemo(() => faceSpec(card.figure), [card.figure]);
  const strip = useMemo(() => stripFace(card), [card]);
  const withFormula = !!((d || card.figure?.url) && card.formula_svg); // Phase 60: a formula sits under a stored figure too
  const room = fh - 32 - (withFormula ? FORMULA_H + 8 : 0);
  const dw = d ? Math.min(inner, (room * (d.w + 2 * DPAD)) / (d.h + (2 * DPAD) / 3)) : 0;
  return <>
    <LinearGradient colors={[hue.wash, colors.surfaceSecondary]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    {card.figure?.url ? (strip ? <KeyFactStrip spec={strip} w={inner} testID={faceId ? "keyfact-strip" : undefined} />
      : face ? <DeckFace spec={face} fig={card.figure} title={card.title} h={fh - 24 - (card.formula_svg ? FORMULA_H + 8 : 0)} inner={inner} testID={faceId} sheen={!!active} />
      : <FigureImage fig={card.figure} title={card.title} h={fh - 24 - (card.formula_svg ? FORMULA_H + 8 : 0)} inner={inner} />)
      : d ? <Diagram spec={d} width={dw} pad={DPAD} />
        : card.formula_svg ? <Formula svg={card.formula_svg} glyphs={glyphs} maxWidth={inner} maxHeight={fh - 48} />
          : <Placeholder hue={hue} />}
    {withFormula ? <View style={styles.formula}><Formula svg={card.formula_svg!} glyphs={glyphs} maxWidth={inner} maxHeight={FORMULA_H} /></View> : null}
  </>;
});

/** Phase 76 (REQ-7601, REQ-7612): a key-fact face drawn live as glass, in the exact box the contained 3:2 image took
 *  inside the plate (so nothing moves); past the fit floors, the plate with the image as before. The sheen waits until
 *  the card is the top card (`sheen` turns on once). */
function DeckFace({ spec, fig, title, h, inner, testID, sheen }: { spec: FaceSpec; fig: NonNullable<WitCard["figure"]>; title: string; h: number; inner: number; testID?: string; sheen: boolean }) {
  const ar = fig.w && fig.h ? fig.w / fig.h : 1.5;
  const fw = Math.min(inner, Math.floor(h * ar));
  const [shown, setShown] = useState(sheen);
  useEffect(() => { if (sheen) setShown(true); }, [sheen]);
  return <KeyFactFace spec={spec} w={fw} h={Math.floor(fw / ar)} testID={testID} sheen={shown} fallback={<FigureImage fig={fig} title={title} h={h} inner={inner} />} />;
}

/** Phase 60: a stored figure on a white plate (figures are drawn for white), its credit line, and, on AI figures, the
 *  labels drawn by the app (AI images carry no text, REQ-1258). */
function FigureImage({ fig, title, h, inner }: { fig: NonNullable<WitCard["figure"]>; title: string; h: number; inner: number }) {
  const { colors } = useTheme();
  const credit = fig.kind === "ai" ? "Illustration: AI-generated for Wit Cards" : fig.kind === "owned" ? String(fig.credit ?? "") : [fig.source, fig.licence].filter(Boolean).join(" · ");
  return <View testID="witcard-figure-image" style={[styles.plate, { width: inner, height: h }]}>
    <Image source={{ uri: fig.url }} style={StyleSheet.absoluteFill} contentFit="contain" transition={0} cachePolicy="memory-disk" accessibilityLabel={`Figure: ${title}`} />
    {fig.kind === "ai" && fig.labels?.length ? <View testID="witcard-figure-labels" style={styles.labels}>
      {fig.labels.map((l) => <View key={l} style={[styles.label, { backgroundColor: colors.surface, borderColor: colors.borderStrong }]}><T variant="caption" style={{ color: colors.text, fontFamily: fonts.semibold }}>{l}</T></View>)}
    </View> : null}
    {credit ? <View style={styles.creditBox}><T testID="witcard-figure-credit" variant="caption" numberOfLines={1} style={styles.creditText}>{credit}</T></View> : null}
  </View>;
}

/** REQ-1248: no figure and no formula: a soft subject-hue plate with rings and the subject spark, never empty. */
function Placeholder({ hue }: { hue: Hue }) {
  return <View style={styles.ph}>
    <View style={[styles.ring, { width: 168, height: 168, borderRadius: 84, borderColor: hue.stroke, opacity: 0.35 }]} />
    <View style={[styles.ring, { width: 120, height: 120, borderRadius: 60, borderColor: hue.stroke, opacity: 0.6 }]} />
    <View style={[styles.ring, { width: 72, height: 72, borderRadius: 36, borderColor: hue.stroke, backgroundColor: hue.wash }]}><Icon name="sparkle" size={30} color={hue.ink} /></View>
  </View>;
}

const styles = StyleSheet.create({
  card: { borderRadius: radius.xl, borderWidth: 1, overflow: "hidden" },
  // the left ribbon: ~5 px, rounded, clear of the 26 pt corners so its ends keep their round
  ribbon: { position: "absolute", left: 0, top: 22, bottom: 22, width: 5, borderTopRightRadius: 3, borderBottomRightRadius: 3, overflow: "hidden" },
  fig: { alignItems: "center", justifyContent: "center", overflow: "hidden", paddingHorizontal: PAD, gap: 8 },
  formula: { alignItems: "center", height: FORMULA_H, justifyContent: "center" },
  ph: { width: 168, height: 168, alignItems: "center", justifyContent: "center" },
  ring: { position: "absolute", borderWidth: 1, alignItems: "center", justifyContent: "center" },
  plate: { borderRadius: 16, overflow: "hidden", backgroundColor: "#FFFFFF" }, // figures are drawn for white: the same in both looks
  labels: { position: "absolute", left: 8, top: 8, flexDirection: "row", gap: 6 },
  label: { minWidth: 28, height: 24, paddingHorizontal: 8, borderRadius: 12, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  creditBox: { position: "absolute", right: 6, bottom: 6, maxWidth: "80%", paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, backgroundColor: "rgba(0,0,0,0.55)" },
  creditText: { color: "#FFFFFF", fontSize: 10, lineHeight: 14 }, // white on the dark pill, the same in both looks
  seam: { height: StyleSheet.hairlineWidth, opacity: 0.6 },
  body: { flex: 1, paddingHorizontal: PAD, paddingTop: 14, paddingBottom: 14, gap: 8, overflow: "hidden" },
  words: { flex: 1, justifyContent: "center", gap: 8, paddingBottom: 6 }, // title + core sit in the middle of the space left
  meta: { flexDirection: "row", alignItems: "center", gap: 8 },
  beyond: { flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 },
  flex: { flex: 1 },
});
