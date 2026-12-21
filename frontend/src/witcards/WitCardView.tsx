// Wit Card drawing (pockets h–j): the vector diagram on a glass plate, the pre-rendered formula (tinted at draw
// time) and the card itself. Light, crisp, theme-aware; no raster pictures.
import { Image } from "expo-image";
import { type ComponentProps, memo, useMemo } from "react";
import { Platform, StyleSheet, View, type ViewStyle } from "react-native";
import Svg, { Circle, Defs, G, Line, Marker, Path, Rect, SvgXml, Text as SvgText } from "react-native-svg";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { faceSpec, repeatsFormula } from "@/src/keyfact/fit";
import { KeyFactFace, KeyFactStrip } from "@/src/keyfact/KeyFactFace";
import { Icon } from "@/src/icons/Icon";
import { BounceIcon } from "@/src/kit/feedback";
import { type Hue, palettes, radius, story, ThemeContext, useTheme, water } from "@/src/theme";
import { useHues } from "@/src/tint/tint";
import { WaterCardSkin } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import type { DiagramItem, WitCard } from "@/src/witcards/data";

const n = (v: unknown, d = 0) => (typeof v === "number" ? v : d);

/** A smooth curve through the points (Catmull-Rom as cubic Béziers), so sampled plots never look jagged. */
function smooth(pts: number[][]): string {
  if (pts.length < 3) return pts.map((p, k) => `${k ? "L" : "M"} ${p[0]} ${p[1]}`).join(" ");
  const r = (v: number) => Math.round(v * 10) / 10;
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    d += ` C ${r(p1[0] + (p2[0] - p0[0]) / 6)} ${r(p1[1] + (p2[1] - p0[1]) / 6)} ${r(p2[0] - (p3[0] - p1[0]) / 6)} ${r(p2[1] - (p3[1] - p1[1]) / 6)} ${p2[0]} ${p2[1]}`;
  }
  return d;
}

export const Diagram = memo(function Diagram({ spec, width, pad = 0 }: { spec: NonNullable<WitCard["diagram"]>; width: number; pad?: number }) {
  const { colors } = useTheme();
  const tone = (it: DiagramItem) => (it.tone === "accent" ? colors.text : it.tone === "muted" ? colors.iconMuted : colors.onSurface);
  const vp = pad / 3; // Phase 59: `pad` widens (and a little heightens) the view so labels near the edge are not cut
  const h = (width * (spec.h + 2 * vp)) / (spec.w + 2 * pad);
  const font = "Geist-500";
  return (
    <Svg width={width} height={h} viewBox={`${-pad} ${-vp} ${spec.w + 2 * pad} ${spec.h + 2 * vp}`}>
      <Defs>
        <Marker id="head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
          <Path d="M0 0 L10 5 L0 10 z" fill={colors.text} />
        </Marker>
        <Marker id="headInk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
          <Path d="M0 0 L10 5 L0 10 z" fill={colors.onSurface} />
        </Marker>
      </Defs>
      {spec.items.map((it, i) => {
        const c = tone(it);
        const fill = it.fill ? c : "none";
        const fillOpacity = it.fill && (it.t === "path" || it.t === "rect") ? 0.22 : 1;
        switch (it.t) {
          case "line":
            return <Line key={i} x1={n(it.x1)} y1={n(it.y1)} x2={n(it.x2)} y2={n(it.y2)} stroke={c} strokeWidth={1.4} strokeDasharray={it.dash ? "4 3" : undefined} />;
          case "vector":
            return <Line key={i} x1={n(it.x1)} y1={n(it.y1)} x2={n(it.x2)} y2={n(it.y2)} stroke={c} strokeWidth={1.8} markerEnd={it.tone === "accent" ? "url(#head)" : "url(#headInk)"} />;
          case "circle":
            return <Circle key={i} cx={n(it.cx)} cy={n(it.cy)} r={n(it.r, 4)} stroke={c} strokeWidth={1.4} fill={fill} />;
          case "rect":
            return <Rect key={i} x={n(it.x)} y={n(it.y)} width={n(it.w)} height={n(it.h)} rx={n(it.rx)} stroke={c} strokeWidth={1.4} fill={it.fill ? c : "none"} fillOpacity={fillOpacity} />;
          case "path":
            return <Path key={i} d={String(it.d ?? "")} stroke={c} strokeWidth={1.4} fill={fill} fillOpacity={fillOpacity} strokeLinejoin="round" />;
          case "angle":
          case "arc": {
            const r = n(it.r, 20), a1 = (n(it.a1) * Math.PI) / 180, a2 = (n(it.a2) * Math.PI) / 180, cx = n(it.cx), cy = n(it.cy);
            const d = `M ${cx + r * Math.cos(a1)} ${cy - r * Math.sin(a1)} A ${r} ${r} 0 0 0 ${cx + r * Math.cos(a2)} ${cy - r * Math.sin(a2)}`;
            return <Path key={i} d={d} stroke={colors.text} strokeWidth={1.2} fill="none" />;
          }
          case "axes": {
            const x = n(it.x), y = n(it.y), w = n(it.w), hh = n(it.h);
            return (
              <G key={i}>
                <Line x1={x} y1={y} x2={x + w} y2={y} stroke={colors.iconMuted} strokeWidth={1} markerEnd="url(#headInk)" />
                <Line x1={x} y1={y} x2={x} y2={y - hh} stroke={colors.iconMuted} strokeWidth={1} markerEnd="url(#headInk)" />
                {it.xl ? <SvgText x={x + w} y={y + 12} fontSize={10} fontFamily={font} fill={colors.textSecondary} textAnchor="end">{String(it.xl)}</SvgText> : null}
                {it.yl ? <SvgText x={x + 6} y={y - hh + 4} fontSize={10} fontFamily={font} fill={colors.textSecondary}>{String(it.yl)}</SvgText> : null}
              </G>
            );
          }
          case "plot": {
            const pts = (it.pts as number[][]) ?? [];
            const d = smooth(pts);
            return <Path key={i} d={d} stroke={c} strokeWidth={1.8} fill="none" strokeLinejoin="round" strokeLinecap="round" />;
          }
          case "label":
            return <SvgText key={i} x={n(it.x)} y={n(it.y)} fontSize={n(it.size, 10.5)} fontFamily={font} fill={colors.textSecondary} textAnchor={(it.anchor as "start" | "middle" | "end") ?? "middle"}>{String(it.text ?? "")}</SvgText>;
          default:
            return null;
        }
      })}
    </Svg>
  );
});

export type Glyphs = Record<string, string>;
const EX = 10.5; // px per ex at hero size: TeX's ex is 0.431 em, so the formula sets at about 24 px
const EM_PER_EX = 0.431;

/** The formula as the hero: MathJax SVG (currentColor) whose glyphs come from the chapter's shared glyph table.
 *  At ≥ 24 px it is large text: the true royal red / royal blue with the titles' faint glow; shrunk wide ones use
 *  the small-text tone (≥ 4.5:1). */
export function Formula({ svg, glyphs, maxWidth, maxHeight }: { svg: string; glyphs: Glyphs; maxWidth: number; maxHeight?: number }) {
  const { colors, scheme } = useTheme();
  const w = parseFloat(/width="([\d.]+)ex"/.exec(svg)?.[1] ?? "10") * EX;
  const h = parseFloat(/height="([\d.]+)ex"/.exec(svg)?.[1] ?? "3") * EX;
  const k = Math.min(1, maxWidth / w, maxHeight ? maxHeight / h : 1); // wide formulas shrink to fit (Phase 59: tall ones too) (the importer refuses ones that would get too small)
  const large = (EX * k) / EM_PER_EX >= 24;
  const ink = large ? colors.textLarge : colors.text;
  const ids = [...new Set([...svg.matchAll(/href="#([^"]+)"/g)].map((m) => m[1]))];
  const defs = `<defs>${ids.map((id) => `<path id="${id}" d="${glyphs[id] ?? ""}"/>`).join("")}</defs>`;
  const xml = svg.replace(/^<svg([^>]*)>/, `<svg$1>${defs}`).replace(/currentColor/g, ink);
  return (
    <View testID="witcard-formula" style={[styles.formula, large && scheme === "dark" && glow(colors.textHalo)]}>
      <SvgXml xml={xml} width={w * k} height={h * k} />
    </View>
  );
}

// The same faint halo the large titles carry (text-shadow radius 12), drawn around the glyphs, not a box.
const glow = (c: string) =>
  Platform.select({
    web: { filter: `drop-shadow(0 0 6px ${c})` } as object,
    ios: { shadowColor: c, shadowOpacity: 1, shadowRadius: 6, shadowOffset: { width: 0, height: 0 } },
    default: {},
  });

/** Phase 34c: each section is a barely tinted glass band of its own hue with a fine marker and icon (the band reaches
 *  into the card's padding and gaps by negative margins, so no text moves). Light: the label in the hue's deep ink;
 *  Royal Navy: white text, colour on the marker, icon and rim only. */
export function Labelled({ testID, icon, label, text, hue, water: onWater }: { testID: string; icon: "bolt" | "info" | "target" | "formula" | "book"; label: string; text: string; hue: Hue; water?: boolean }) {
  const { colors, scheme } = useTheme();
  const light = scheme === "light";
  // Phase 34e: on the water card the band's hue sits over a pearl underlay, so green / amber / coral read calm on the tint
  const under = onWater && light ? ({ ...(Platform.OS === "web" ? { backgroundImage: `linear-gradient(${hue.wash}, ${hue.wash})` } : { experimental_backgroundImage: `linear-gradient(${hue.wash}, ${hue.wash})` }), backgroundColor: water.bandUnder.light } as ViewStyle) : null;
  return (
    <View testID={testID} style={[styles.block, styles.band, { backgroundColor: hue.wash, borderColor: hue.wash.replace(/[\d.]+\)$/, light ? "0.22)" : "0.2)"), borderLeftColor: hue.stroke }, under]}>
      <View style={styles.tag}>
        <Icon name={icon} size={13} color={hue.stroke} strokeWidth={icon === "bolt" ? 1.9 : 1.5} filled={icon === "bolt"} />
        <T variant="eyebrow" style={{ color: light ? hue.ink : colors.text }}>{label}</T>
      </View>
      <T variant="callout" style={{ color: colors.textSecondary }}>{text}</T>
    </View>
  );
}

/** `water` (Phase 34e): the water-card glass in the exam's lightest tint (JEE peach-apricot, NEET blush-rose).
 *  `bare` (Phase 34f stories, drawn on black inside the story palette): no glass card, and the diagram on a soft pearl
 *  plate in the light palette (diagrams are drawn for light backgrounds). */
export function WitCardView({ card, glyphs, subtopic, width, starred, onStar, index, total, hue, water: onWater, bare }: {
  card: WitCard; glyphs: Glyphs; subtopic?: string; width: number; starred: boolean; onStar: () => void; index: number; total: number; hue?: Hue; water?: boolean; bare?: boolean;
}) {
  const { colors } = useTheme();
  const h = useHues();
  const inner = width - 40;
  return (
    <Shell bare={bare} testID={`witcard-${card.id}`} style={[styles.card, { width }]} tint={onWater ? undefined : hue}>
      {onWater ? <WaterCardSkin radius={radius.xl} /> : null}
      <View style={styles.head}>
        <View style={styles.meta}>
          <T testID="witcard-count" variant="caption" tone="tertiary" numberOfLines={1} style={styles.count}>{index} / {total}</T>
          {subtopic ? <View style={[styles.dot, { backgroundColor: colors.hairline }]} /> : null}
          {subtopic ? <T testID="witcard-subtopic" variant="eyebrow" numberOfLines={2} style={[styles.subtopic, { color: colors.textSecondary }]}>{subtopic.toUpperCase()}</T> : null}
        </View>
        {card.beyond_ncert || card.not_in_neet ? <View style={styles.flags}>
          {card.beyond_ncert ? <View testID="witcard-view-beyond-ncert" style={[styles.flag, { borderColor: colors.borderStrong, backgroundColor: colors.brandTertiary }]}>
            <T variant="caption" numberOfLines={1} style={{ color: colors.onBrandTertiary }}>Beyond NCERT</T>
          </View> : null}
          {card.not_in_neet ? <View testID="witcard-view-not-in-neet" style={[styles.flag, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
            <T variant="caption" numberOfLines={1} style={{ color: colors.muted }}>Not in NEET 2026 syllabus</T>
          </View> : null}
        </View> : null}
        <PressScale testID="witcard-star" accessibilityRole="button" accessibilityLabel={starred ? "Remove from favourites" : "Add to favourites"} onPress={onStar} style={styles.star}>
          <BounceIcon on={starred}><Icon name="star" size={20} color={starred ? colors.text : colors.iconMuted} strokeWidth={starred ? 2 : 1.6} filled={starred} /></BounceIcon>
        </PressScale>
      </View>
      <T testID="witcard-title" variant="title" style={styles.title}>{card.title}</T>
      {card.formula_svg ? <Formula svg={card.formula_svg} glyphs={glyphs} maxWidth={inner} /> : null}
      {card.figure?.url && bare ? ( // Phase 61 (REQ-1269): the card's own figure in the same pearl plate
        <FigurePlate key={`${card.id}:${card.figure.url}`} fig={card.figure} title={card.title} inner={inner} formula={card.formula_svg} />
      ) : card.diagram && bare ? (
        <ThemeContext.Provider value={LIGHT}>
          <View testID="witcard-diagram" style={[styles.plate, { borderColor: story.plateRim, backgroundColor: story.plate }]}><Diagram spec={card.diagram} width={inner - 20} /></View>
        </ThemeContext.Provider>
      ) : card.diagram ? (
        <View testID="witcard-diagram" style={[styles.plate, { borderColor: h.cyan.wash.replace(/[\d.]+\)$/, "0.3)"), backgroundColor: colors.glassBottom },
          (Platform.OS === "web" ? { backgroundImage: `linear-gradient(${h.cyan.wash}, ${h.cyan.wash})` } : { experimental_backgroundImage: `linear-gradient(${h.cyan.wash}, ${h.cyan.wash})` }) as ViewStyle]}>
          <Diagram spec={card.diagram} width={inner - 20} />
        </View>
      ) : null}
      <T testID="witcard-core" variant="body" style={{ color: colors.textSecondary }}>{card.core}</T>
      {card.example ? (/^Illustrative( example| only)?\s*:\s*/i.test(card.example)
        ? <Labelled testID="witcard-example" icon="formula" label="ILLUSTRATIVE EXAMPLE" text={card.example.replace(/^Illustrative( example| only)?\s*:\s*/i, "")} hue={h.sky} water={onWater} />
        : <Labelled testID="witcard-example" icon="formula" label="WORKED EXAMPLE" text={card.example} hue={h.sky} water={onWater} />) : null}
      <Labelled testID="witcard-shortcut" icon="bolt" label="EXAM SHORTCUT" text={card.shortcut} hue={h.green} water={onWater} />
      <Labelled testID="witcard-insight" icon="target" label="EXAM INSIGHT" text={card.insight} hue={h.amber} water={onWater} />
      {card.trap ? <Labelled testID="witcard-trap" icon="info" label="COMMON TRAP" text={card.trap} hue={h.coral} water={onWater} /> : null}
      {card.asked_in?.length ? <T testID="witcard-asked-in" variant="caption" tone="secondary">Asked in {[...new Set(card.asked_in.map((q) => q.label))].join(" · ")}</T> : null}
      <T testID="witcard-ncert" variant="caption" tone="tertiary">{card.ncert}</T>
    </Shell>
  );
}

/** Phase 76 (REQ-7601): a key-fact face is drawn live as glass in the plate's own box (so nothing moves); any other
 *  figure, or a face that cannot fit, keeps the pearl plate with the image. Phase 76 v2: the title is shown above, so
 *  the panel never repeats the term; a chip that repeats the card's typeset formula (shown above too) is only the slim
 *  glass subject strip. */
function FigurePlate({ fig, title, inner, formula }: { fig: NonNullable<WitCard["figure"]>; title: string; inner: number; formula?: string | null }) {
  const face = useMemo(() => faceSpec(fig), [fig]);
  const strip = useMemo(() => !!face && repeatsFormula(face, formula), [face, formula]);
  const plate = (testID?: string) => <View testID={testID} style={[styles.plate, { borderColor: story.plateRim, backgroundColor: story.plate }]}><StoryFigure fig={fig} title={title} width={inner - 20} /></View>;
  if (!face) return plate("witcard-figure");
  if (strip) return <View testID="witcard-figure" pointerEvents="none"><KeyFactStrip spec={face} w={inner} testID="keyfact-strip" /></View>;
  const ar = fig.w && fig.h ? fig.h / fig.w : 0.75;
  return <View testID="witcard-figure" pointerEvents="none"><KeyFactFace spec={face} w={inner} h={Math.round((inner - 20) * ar) + 22} fallback={plate()} testID="keyfact-face" /></View>;
}

/** Phase 61: a stored figure (Figure Kit / Commons / AI) at its own aspect, with its credit; AI figures get the code-drawn labels. */
function StoryFigure({ fig, title, width }: { fig: NonNullable<WitCard["figure"]>; title: string; width: number }) {
  const ar = fig.w && fig.h ? fig.h / fig.w : 0.75;
  const credit = fig.kind === "kit" ? "" : fig.kind === "ai" ? "Illustration: AI-generated for Wit Cards" : fig.kind === "owned" ? String(fig.credit ?? "") : [fig.source, fig.licence].filter(Boolean).join(" · ");
  return <View style={{ width, gap: 6 }}>
    {/* keyed by the figure itself: a new card never shows the previous card's figure while its own loads (no recycled view) */}
    <Image key={fig.url} recyclingKey={fig.url} source={{ uri: fig.url }} placeholder={null} style={{ width, height: Math.round(width * ar), borderRadius: 12 }} contentFit="contain" transition={0} cachePolicy="memory-disk" accessibilityLabel={`Figure: ${title}`} />
    {fig.kind === "ai" && fig.labels?.length ? <T testID="witcard-figure-labels" variant="caption" style={{ color: palettes.light.textSecondary }}>{fig.labels.join("   ")}</T> : null}
    {credit ? <T testID="witcard-figure-credit" variant="caption" numberOfLines={1} style={{ color: palettes.light.textTertiary }}>{credit}</T> : null}
  </View>;
}

const LIGHT = { scheme: "light" as const, colors: palettes.light };
function Shell({ bare, children, ...rest }: ComponentProps<typeof GlassCard> & { bare?: boolean }) {
  return bare ? <View testID={rest.testID} style={rest.style}>{children}</View> : <GlassCard {...rest}>{children}</GlassCard>;
}

const styles = StyleSheet.create({
  card: { padding: 20, gap: 12 },
  head: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: -4 },
  meta: { flex: 1, flexDirection: "row", alignItems: "center", gap: 8, paddingRight: 8 },
  count: { flexShrink: 0 },
  flags: { flexDirection: "row", gap: 8, marginTop: 8 },
  flag: { flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3 },
  dot: { width: 3, height: 3, borderRadius: 1.5 },
  subtopic: { flexShrink: 1, letterSpacing: 1.1 },
  star: { width: 44, height: 44, alignItems: "flex-end", justifyContent: "center" },
  title: { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" },
  formula: { alignItems: "center", paddingVertical: 4, minWidth: "100%" },
  plate: { borderRadius: 18, borderWidth: 1, padding: 10, alignItems: "center" },
  block: { gap: 4 },
  // the band's padding and hairline are taken back by negative margins: the text stays exactly where it was
  // the fine marker is the band's own left edge (no extra view); the left margin takes back edge + padding
  band: {
    marginLeft: -10.5, paddingLeft: 8, borderLeftWidth: 2.5, marginRight: -10 - StyleSheet.hairlineWidth, paddingRight: 10,
    marginVertical: -5 - StyleSheet.hairlineWidth, paddingVertical: 5, borderRadius: 14, borderWidth: StyleSheet.hairlineWidth,
  },
  tag: { flexDirection: "row", alignItems: "center", gap: 6 },
});
