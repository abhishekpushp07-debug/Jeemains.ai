// Wit Card drawing (pockets h–j): the vector diagram on a glass plate, the pre-rendered formula (tinted at draw
// time) and the card itself. Light, crisp, theme-aware; no raster pictures.
import { memo } from "react";
import { Platform, StyleSheet, View } from "react-native";
import Svg, { Circle, Defs, G, Line, Marker, Path, Rect, SvgXml, Text as SvgText } from "react-native-svg";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { BounceIcon } from "@/src/kit/feedback";
import { useTheme } from "@/src/theme";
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

export const Diagram = memo(function Diagram({ spec, width }: { spec: NonNullable<WitCard["diagram"]>; width: number }) {
  const { colors } = useTheme();
  const tone = (it: DiagramItem) => (it.tone === "accent" ? colors.text : it.tone === "muted" ? colors.iconMuted : colors.onSurface);
  const h = (width * spec.h) / spec.w;
  const font = "Geist-500";
  return (
    <Svg width={width} height={h} viewBox={`0 0 ${spec.w} ${spec.h}`}>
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
export function Formula({ svg, glyphs, maxWidth }: { svg: string; glyphs: Glyphs; maxWidth: number }) {
  const { colors, scheme } = useTheme();
  const w = parseFloat(/width="([\d.]+)ex"/.exec(svg)?.[1] ?? "10") * EX;
  const h = parseFloat(/height="([\d.]+)ex"/.exec(svg)?.[1] ?? "3") * EX;
  const k = Math.min(1, maxWidth / w); // wide formulas shrink to fit (the importer refuses ones that would get too small)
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

function Labelled({ testID, icon, label, text }: { testID: string; icon: "sparkle" | "info" | "target"; label: string; text: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={styles.block}>
      <View style={styles.tag}>
        <Icon name={icon} size={13} color={colors.text} />
        <T variant="eyebrow" style={{ color: colors.text }}>{label}</T>
      </View>
      <T variant="callout" style={{ color: colors.textSecondary }}>{text}</T>
    </View>
  );
}

export function WitCardView({ card, glyphs, subtopic, width, starred, onStar, index, total }: {
  card: WitCard; glyphs: Glyphs; subtopic?: string; width: number; starred: boolean; onStar: () => void; index: number; total: number;
}) {
  const { colors } = useTheme();
  const inner = width - 40;
  return (
    <GlassCard testID={`witcard-${card.id}`} style={[styles.card, { width }]}>
      <View style={styles.head}>
        <View style={styles.meta}>
          <T testID="witcard-count" variant="caption" tone="tertiary" numberOfLines={1} style={styles.count}>{index} / {total}</T>
          {subtopic ? <View style={[styles.dot, { backgroundColor: colors.hairline }]} /> : null}
          {subtopic ? <T testID="witcard-subtopic" variant="eyebrow" numberOfLines={2} style={[styles.subtopic, { color: colors.textSecondary }]}>{subtopic.toUpperCase()}</T> : null}
        </View>
        <PressScale testID="witcard-star" accessibilityRole="button" accessibilityLabel={starred ? "Remove from favourites" : "Add to favourites"} onPress={onStar} style={styles.star}>
          <BounceIcon on={starred}><Icon name="star" size={20} color={starred ? colors.text : colors.iconMuted} strokeWidth={starred ? 2 : 1.6} filled={starred} /></BounceIcon>
        </PressScale>
      </View>
      <T testID="witcard-title" variant="title" style={styles.title}>{card.title}</T>
      {card.formula_svg ? <Formula svg={card.formula_svg} glyphs={glyphs} maxWidth={inner} /> : null}
      {card.diagram ? (
        <View testID="witcard-diagram" style={[styles.plate, { borderColor: colors.hairline, backgroundColor: colors.glassBottom }]}>
          <Diagram spec={card.diagram} width={inner - 20} />
        </View>
      ) : null}
      <T testID="witcard-core" variant="body" style={{ color: colors.textSecondary }}>{card.core}</T>
      <Labelled testID="witcard-shortcut" icon="sparkle" label="EXAM SHORTCUT" text={card.shortcut} />
      <Labelled testID="witcard-insight" icon="target" label="EXAM INSIGHT" text={card.insight} />
      {card.trap ? <Labelled testID="witcard-trap" icon="info" label="COMMON TRAP" text={card.trap} /> : null}
      <T testID="witcard-ncert" variant="caption" tone="tertiary">{card.ncert}</T>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 20, gap: 12 },
  head: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: -4 },
  meta: { flex: 1, flexDirection: "row", alignItems: "center", gap: 8, paddingRight: 8 },
  count: { flexShrink: 0 },
  dot: { width: 3, height: 3, borderRadius: 1.5 },
  subtopic: { flexShrink: 1, letterSpacing: 1.1 },
  star: { width: 44, height: 44, alignItems: "flex-end", justifyContent: "center" },
  title: { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" },
  formula: { alignItems: "center", paddingVertical: 4, minWidth: "100%" },
  plate: { borderRadius: 18, borderWidth: 1, padding: 10, alignItems: "center" },
  block: { gap: 4 },
  tag: { flexDirection: "row", alignItems: "center", gap: 6 },
});
