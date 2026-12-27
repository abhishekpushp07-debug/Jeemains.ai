// Phase 90 (REQ-9028..9034): a Match droplet tile. v4.2: cells are 1:1, anchors are PERFECT CIRCLES (or, when a circle
// can't hold the text at 12 px, a rounded square with the symbol in a ring badge). v5.1 "jelly candy" (owner reference):
// facts are puffy squircles (r 0.32 side, stepping to 0.26 / 0.2 only when a long text would go under 12 px); the body is
// a diagonal gradient (pastel light top-left -> saturated -> deeper bottom-right), lit from inside (a light inner edge,
// light bouncing up the bottom), a big soft specular cap top-left + a sparkle dash and dot top-right, a halo in its own
// colour (anchors: a stronger glow and a crisp white ring), white bold text in a dark outline of the hue's shade. Gradients
// and highlights only - no blur views. Motion on the UI thread: slide <= 240 ms, merge flow <= 220 ms, bump <= 150 ms,
// re-tint <= 250 ms. Reduce Motion: instant + fades.
import { LinearGradient } from "@/src/kit/Gradient";
import { memo, useEffect, useRef, type ReactNode } from "react";
import { Platform, Pressable, StyleSheet, Text, View, type TextStyle } from "react-native";
import Animated, { cancelAnimation, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { fonts } from "@/src/theme";
import { hueOf, type Hue } from "./colours";
import { FROST, ICE } from "./palette";
import { SymbolMark } from "./Symbol";
import { anchorFit, BOLD, COUNT, factFit, FROST_D, LINE, marks, ring, textWidth, type TileText } from "./tileText";
import { VecText } from "./Vec";

export type TileView = {
  key: string; kind: "anchor" | "fact" | "ice"; text: string; thaw?: number; thawMax?: number; x: number; y: number; w: number; h: number; tint: string; deep: string;
  k?: number; n?: number; frost?: number; ghost?: { x: number; y: number }; gone?: boolean; bump?: number; born?: boolean;
  debug?: string; reduce: boolean; onPeek: () => void; testID: string; dark?: boolean;
  lite?: boolean; // Phase 113: the low-end tier - no decorative layers (motion unchanged)
  onRelease?: () => void; label?: string; // Phase 94b: long-press release (closes the full text), a fuller screen-reader label
  hue?: number; sym?: boolean; // v4: palette index and whether the symbol shows
  glow?: boolean; // 94c: the hint's glow
  delay?: number; // 94c: the pop-in's stagger (ms) in a big deal
};

const W = "#FFFFFF";

/** 94c "butter": slides are critically damped UI-thread springs (no overshoot), 180-240 ms for 1-4 cells. */
const slide = (cells: number) => ({ dampingRatio: 1, duration: 170 + 17 * Math.min(4, Math.max(1, cells)) });

export const DropTile = memo(function DropTile(p: TileView) {
  const x = useSharedValue(p.x), y = useSharedValue(p.y), o = useSharedValue(p.born ? 0 : 1), sc = useSharedValue(p.born && !p.reduce ? 0.85 : 1);
  const sx = useSharedValue(1), sy = useSharedValue(1), gl = useSharedValue(0);
  const wob = useSharedValue(0), lvl = useSharedValue(p.n ? (p.k ?? 0) / p.n : 0), fr = useSharedValue(p.frost ? 1 : 0), pill = useSharedValue(1);
  const hue = hueOf(p.hue ?? p.text.length); // the lab passes no hue: a stable one from the text
  const prev = useRef(hue);
  useEffect(() => { // v4: a re-tint (L21+: an anchor arrived in this fact's decor hue) is a soft 250 ms fade
    if (prev.current === hue) return;
    prev.current = hue; o.set(withSequence(withTiming(0.35, { duration: 100 }), withTiming(1, { duration: 150 })));
  }, [hue, o]);
  useEffect(() => { fr.set(withTiming(p.frost ? 1 : 0, { duration: p.reduce ? 120 : 200 })); }, [p.frost, p.reduce, fr]); // Phase 94b: frost and thaw fade (<= 200 ms)
  useEffect(() => {
    const tx = p.ghost ? p.ghost.x : p.x, ty = p.ghost ? p.ghost.y : p.y;
    if (p.reduce) { x.set(tx); y.set(ty); } // Reduce Motion: fades only
    else {
      const dx = Math.abs(tx - x.get()), dy = Math.abs(ty - y.get()), cfg = slide(Math.round(Math.max(dx, dy) / (p.w + 4)));
      x.set(withSpring(tx, cfg)); y.set(withSpring(ty, cfg));
      if (p.ghost) { // absorb: the fact stretches along its glide, then squashes as it pours into the anchor
        const h = dx >= dy, a = h ? sx : sy, b = h ? sy : sx;
        a.set(withSequence(withTiming(1.14, { duration: 90 }), withTiming(0.5, { duration: 140 })));
        b.set(withSequence(withTiming(0.88, { duration: 90 }), withTiming(0.42, { duration: 140 })));
      }
    }
    if (p.ghost || p.gone) { o.set(withDelay(p.reduce ? 0 : 130, withTiming(0, { duration: p.reduce ? 150 : 110 }))); if (!p.ghost && !p.reduce) sc.set(withTiming(0.6, { duration: 230 })); }
    else if (p.born) { const dl = (p.reduce ? 0 : 80) + (p.delay ?? 0); o.set(withDelay(dl, withTiming(1, { duration: 150 }))); sc.set(p.reduce ? 1 : withDelay(dl, withSpring(1, { dampingRatio: 0.62, duration: 300 }))); } // a gentle pop-in
  }, [p.x, p.y, p.ghost, p.gone, p.born, p.reduce, p.w, p.delay, x, y, o, sc, sx, sy]);
  useEffect(() => { // a bump: a tiny soft nudge
    if (!p.bump || p.reduce) return;
    wob.set(withSequence(withTiming(1.6, { duration: 60 }), withSpring(0, { dampingRatio: 1, duration: 160 })));
  }, [p.bump, p.reduce, wob]);
  const k0 = useRef(p.k ?? 0);
  useEffect(() => { // the anchor fills; its gold pill ticks up
    lvl.set(withTiming(p.n ? (p.k ?? 0) / p.n : 0, { duration: p.reduce ? 0 : 260 }));
    if ((p.k ?? 0) > k0.current && !p.reduce) { pill.set(withSequence(withTiming(1.35, { duration: 110 }), withSpring(1, { dampingRatio: 0.7, duration: 260 }))); sc.set(withSequence(withTiming(1.05, { duration: 100 }), withSpring(1, { dampingRatio: 1, duration: 220 }))); }
    k0.current = p.k ?? 0;
  }, [p.k, p.n, p.reduce, lvl, pill, sc]);
  useEffect(() => { cancelAnimation(gl); gl.set(p.glow ? (p.reduce ? 1 : withRepeat(withSequence(withTiming(1, { duration: 520 }), withTiming(0.35, { duration: 520 })), -1)) : withTiming(0, { duration: 200 })); }, [p.glow, p.reduce, gl]);
  const st = useAnimatedStyle(() => ({ opacity: o.get(), transform: [{ translateX: x.get() + wob.get() }, { translateY: y.get() }, { scale: sc.get() }, { scaleX: sx.get() }, { scaleY: sy.get() }] }));
  const liquid = useAnimatedStyle(() => ({ height: `${Math.round(lvl.get() * 100)}%` }));
  const frostSt = useAnimatedStyle(() => ({ opacity: fr.get() }));
  const pillSt = useAnimatedStyle(() => ({ transform: [{ scale: pill.get() }] }));
  const glowSt = useAnimatedStyle(() => ({ opacity: gl.get() }));
  if (p.kind === "ice") return <IceDrop p={p} st={st} />;

  const s = p.w, anchor = p.kind === "anchor", ink = W, light = true, count = `×${p.k ?? 0}`; // 94c: white text with a soft dark outline, as the reference
  const af = anchor ? anchorFit(p.text, s) : null, ff = anchor ? null : factFit(p.text, s, !!p.sym, !!p.frost);
  const fit = (af ?? ff)!.fit, circle = !!af?.circle, r = circle ? s / 2 : s * (af ?? ff)!.r, bold = anchor && !af?.semi, wide = bold ? BOLD : 1;
  const m = marks(s, circle ? 0.2 : (af ?? ff)!.r); // v5.1: corner marks sit further in on the puffier squircle (the fit used the same)
  const sym = <SymbolMark testID={`${p.testID}-sym-${hue.name}`} sym={hue.sym} color={ink} size={m.sz} />;
  const ph = Math.max(14, Math.round(s * 0.24));
  const pillV = anchor && (p.k ?? 0) > 0 ? <Animated.View pointerEvents="none" style={[styles.pill, { height: ph, minWidth: ph * 1.45, borderRadius: ph / 2, right: circle ? s * 0.02 : -s * 0.05, top: circle ? s * 0.0 : -s * 0.06 }, pillSt]}>
    <LinearGradient colors={GOLD} start={{ x: 0.5, y: 0 }} end={{ x: 0.5, y: 1 }} style={[StyleSheet.absoluteFill, { borderRadius: ph / 2 }]} />
    <Text testID={`${p.testID}-count`} accessibilityLabel={`${p.k} of ${p.n}`} allowFontScaling={false} style={[styles.pillT, { fontSize: ph * 0.62, lineHeight: ph * 0.9 }]}>{count}</Text>
  </Animated.View> : null;
  const frostDot = p.frost ? <View testID={`${p.testID}-frost-n`} style={styles.frostDot}><Text allowFontScaling={false} style={styles.frostN}>{p.frost}</Text></View> : null;
  // the inline badge (square anchors: the ring; facts whose corner marks would cost 12 px: symbol / frost dot)
  const inline = af && !af.cap ? <RingBadge s={s} hue={hue} sym={sym} testID={`${p.testID}-ring-badge`} /> : ff?.marks === "inline" ? <>{p.sym ? <View style={styles.gap}>{sym}</View> : null}{frostDot}</> : null;
  const edge = Math.max(2, s * 0.045); // the inner glow's width: the jelly is lit from inside, brightest at its edge
  return (
    <Animated.View style={[styles.abs, { width: s, height: s, borderRadius: r, shadowColor: hue.mid, ...(p.lite ? null : anchor ? GLOW : DROP) }, st]} pointerEvents={p.ghost || p.gone ? "none" : "auto"}>
      {p.glow !== undefined ? <Animated.View testID={`${p.testID}-hint`} pointerEvents="none" style={[styles.hint, { borderRadius: r + 5 }, glowSt]} /> : null}
      <Pressable testID={p.testID} onLongPress={p.onPeek} onPressOut={p.onRelease} delayLongPress={350} accessibilityLabel={p.label ?? p.text} style={[styles.fill, { borderRadius: r, borderColor: `${hue.lo}99`, borderWidth: 1, overflow: "hidden" }]}>
        <LinearGradient testID={`${p.testID}-hue-${hue.name}`} colors={[hue.hi, hue.mid, hue.mid, hue.lo]} locations={BODY} start={{ x: 0.08, y: 0 }} end={{ x: 0.92, y: 1 }} style={StyleSheet.absoluteFill} />
        {anchor ? <Animated.View testID={`${p.testID}-liquid`} style={[styles.liquid, liquid]} /> : null}
        {p.lite ? null : <LinearGradient colors={GLOW_LO} locations={[0.5, 0.86, 1]} style={StyleSheet.absoluteFill} />}
        <View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.inner, { borderRadius: r, borderWidth: edge }]} />
        {p.lite ? <View testID={`${p.testID}-shape-${circle ? "circle" : "square"}`} pointerEvents="none" /> : <>
        <LinearGradient testID={`${p.testID}-shape-${circle ? "circle" : "square"}`} colors={CAP} style={[styles.cap5, { borderTopLeftRadius: r * 0.9, borderTopRightRadius: r * 0.9, borderBottomLeftRadius: s * 0.42, borderBottomRightRadius: s * 0.42 }]} />
        <View pointerEvents="none" style={[styles.glint, styles.speck]} /><View pointerEvents="none" style={[styles.glint, styles.dot]} />
        </>}
        <View testID={anchor ? `${p.testID}-ring` : undefined} pointerEvents="none" style={[styles.rim, anchor ? styles.rimA : null, { borderRadius: r - 1 }]} />
        {p.frost ? <Animated.View testID={`${p.testID}-frost`} pointerEvents="none" style={[StyleSheet.absoluteFill, styles.frost, { borderRadius: r }, frostSt]}><LinearGradient colors={FROSTY} style={[styles.frostBand, { height: Math.max(4, fit.top + 1) }]} /></Animated.View> : null}
        {circle || af?.cap ? <View style={[styles.cap, { top: m.cap, height: circle ? m.row : ring(s) }]}>{circle ? <View style={{ marginLeft: -s * 0.14 }}>{sym}</View> : <RingBadge s={s} hue={hue} sym={sym} testID={`${p.testID}-ring-badge`} />}</View> : null}
        {ff?.marks === "corner" && p.sym ? <View style={[styles.mark, { left: m.o, top: m.o }]}>{sym}</View> : null}
        {ff?.marks === "corner" && frostDot ? <View style={[styles.mark, { right: m.o, top: m.o }]}>{frostDot}</View> : null}
        {p.debug ? <Text testID={`${p.testID}-debug`} allowFontScaling={false} style={[styles.badge, styles.dbg]}>{p.debug}</Text> : null}
        <Lines fit={fit} wide={wide} inline={inline} ink={ink} light={light} bold={bold} shade={hue.shade} testID={p.testID} />
      </Pressable>
      {pillV}
    </Animated.View>
  );
});

/** The square anchor's "magnet" badge: its symbol inside a ring. */
function RingBadge({ s, hue, sym, testID }: { s: number; hue: Hue; sym: ReactNode; testID: string }) {
  const d = ring(s);
  return <View testID={testID} style={[styles.ringBadge, { width: d, height: d, borderRadius: d / 2, borderColor: "rgba(255,255,255,0.92)" }]}><View style={{ transform: [{ scale: 0.72 }] }}>{sym}</View></View>;
}

/** One Text per laid-out line at the fit's top: never a native re-wrap or an automatic hyphen. A line wider than its
 *  shape width (a word wider than the tile) is laid out at full width, then condensed - never clipped, never split. */
function Lines({ fit, wide, inline, ink, light, bold, shade, testID }: { fit: TileText; wide: number; inline: ReactNode; ink: string; light: boolean; bold: boolean; shade: string; testID: string }) {
  const lh = fit.size * LINE;
  const style = [NO_HYPHENS, { fontFamily: bold ? fonts.bold : fonts.semibold, fontSize: fit.size, lineHeight: lh, letterSpacing: fit.ls, color: ink, textAlign: "center" as const }, light ? outline(shade) : null];
  return (
    <View pointerEvents="none" style={[styles.lines, { top: fit.top - 1, height: fit.lines.length * lh }]}>
      {fit.lines.map((ln, i) => {
        const lw = textWidth(ln, fit.size, fit.ls) * wide, k = Math.min(1, (fit.widths[i] - 1) / lw);
        const line = <VecText key={i} text={ln} size={fit.size} style={style} />;
        const body = k < 1 ? <View key={i} testID={`${testID}-condensed`} style={{ width: lw + 4, marginHorizontal: -(lw + 4) * (1 - k) / 2, alignItems: "center", transform: [{ scaleX: k }] }}>{line}</View> : line;
        return inline && i === fit.at ? <View key={i} style={styles.inlineRow}>{inline}{body}</View> : body;
      })}
    </View>
  );
}

// v5.1: the halo under each tile in its own colour (facts) and the anchors' stronger glow. All shadow props sit in ONE
// style object with the colour: react-native-web builds box-shadow per object, so split props lose radius or colour.
const DROP = { shadowOffset: { width: 0, height: 4 }, shadowRadius: 7, shadowOpacity: 0.5 } as const;
const GLOW = { shadowOffset: { width: 0, height: 2 }, shadowRadius: 14, shadowOpacity: 0.95 } as const;
const BODY = [0, 0.45, 0.7, 1] as const; // v5.1: pastel light top-left -> the saturated body (where the text sits) -> a deeper bottom-right
const GLOW_LO = ["rgba(40,0,30,0)", "rgba(40,0,30,0.14)", "rgba(255,255,255,0.3)"] as const; // depth low in the jelly, then the light bouncing up its bottom edge // the light bouncing back up inside the jelly's bottom
const CAP = ["rgba(255,255,255,0.66)", "rgba(255,255,255,0.24)", "rgba(255,255,255,0.07)"] as const; // ends on a soft visible edge (the bubble cap) // the big soft specular cap, top-left
const GOLD = ["#FFE88A", "#F6BF2A", "#E09A0C"] as const;
const FROSTY = ["rgba(228,242,255,0.85)", "rgba(228,242,255,0)"] as const;

/** v4.1 ice: a small frosted crystal (~70 % of the cell, centred) with an icy sheen and a tiny thaw number; the cell
 *  around it shows the board, so ice never reads as an empty grey slot. Melting uses the shared gone animation. */
function IceDrop({ p, st }: { p: TileView; st: ReturnType<typeof useAnimatedStyle> }) {
  const d = Math.min(p.w, p.h) * 0.5, c = p.dark ? ICE.dark : ICE.light; // a crystal turned 45 deg: its diagonal is ~70 % of the cell
  return (
    <Animated.View style={[styles.abs, styles.ringBox, { width: p.w, height: p.h }, st]} pointerEvents="none">
      <View testID={p.testID} accessibilityLabel={`ice, melts in ${p.thaw ?? 0} moves`} style={[styles.ice, { width: d, height: d, borderRadius: d * 0.32, backgroundColor: c.fill, borderColor: c.edge, transform: [{ rotate: "45deg" }] }]}>
        <LinearGradient colors={c.sheen} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      </View>
      <Text testID={`${p.testID}-ring`} allowFontScaling={false} style={[styles.thaw, { color: c.ring }]}>{p.thaw ?? ""}</Text>
    </Animated.View>
  );
}

/** v5.1: the white text's dark soft outline in the hue's shade (as the reference). Native: one tight text shadow; web: a
 *  real 1 px outline ring from stacked shadows + a soft drop (react-native-web passes the CSS through) - what carries the
 *  contrast (report v5.1). */
const OUTLINES = new Map<string, TextStyle>();
function outline(shade: string): TextStyle {
  let o = OUTLINES.get(shade);
  if (!o) {
    const ring = [[1, 0], [-1, 0], [0, 1], [0, -1], [0.7, 0.7], [-0.7, 0.7], [0.7, -0.7], [-0.7, -0.7]].map(([x, y]) => `${x}px ${y}px 0 ${shade}`).join(", ");
    o = Platform.OS === "web" ? ({ textShadow: `${ring}, 0 1px 3px ${shade}B3` } as TextStyle) // a crisp 1 px dark ring + a soft shadow
      : { textShadowColor: shade, textShadowRadius: 2, textShadowOffset: { width: 0, height: 0.5 } };
    OUTLINES.set(shade, o);
  }
  return o;
}

/** Web: no automatic hyphenation or mid-word wrap (Android uses the Text props; iOS never auto-hyphenates). */
const NO_HYPHENS = Platform.select<TextStyle>({ web: { hyphens: "none", overflowWrap: "normal", wordBreak: "normal", whiteSpace: "pre" } as TextStyle, default: {} });

const styles = StyleSheet.create({
  ice: { position: "absolute", borderWidth: 1, overflow: "hidden" },
  thaw: { fontSize: 10, lineHeight: 12, fontFamily: fonts.semibold },
  rim: { position: "absolute", left: 1, top: 1, right: 1, bottom: 1, borderWidth: 1, borderColor: "rgba(255,255,255,0.5)" }, // the crisp inner rim
  rimA: { left: 0, top: 0, right: 0, bottom: 0, borderWidth: 3, borderColor: "#FFFFFF" }, // anchors: a crisp white ring - the "magnet", as the reference
  speck: { right: "15%", top: "10%", width: "13%", height: "4.5%", transform: [{ rotate: "28deg" }] }, // the sparkle dash + dot, top-right
  dot: { right: "10%", top: "19%", width: "5.5%", height: "5.5%" },
  pill: { position: "absolute", paddingHorizontal: 4, alignItems: "center", justifyContent: "center", borderWidth: 1.5, borderColor: "#FFFFFF", shadowColor: "#8A5A00", shadowOpacity: 0.35, shadowRadius: 3, shadowOffset: { width: 0, height: 1 } },
  pillT: { fontFamily: fonts.bold, color: "#5A3300" },
  hint: { position: "absolute", left: -5, top: -5, right: -5, bottom: -5, borderWidth: 3, borderColor: "#FFD54A", shadowColor: "#FFC400", shadowOpacity: 0.9, shadowRadius: 10 },
  cap5: { position: "absolute", left: "7%", top: "4%", width: "72%", height: "42%" },
  inner: { borderColor: "rgba(255,255,255,0.3)" },
  glint: { position: "absolute", borderRadius: 99, backgroundColor: "rgba(255,255,255,0.92)" },
  ringBox: { position: "absolute", left: 0, right: 0, top: 0, bottom: 0, alignItems: "center", justifyContent: "center" },
  abs: { position: "absolute", left: 0, top: 0 },
  fill: { flex: 1 },
  liquid: { position: "absolute", left: 0, right: 0, bottom: 0, backgroundColor: "rgba(255,255,255,0.16)" },
  frost: { borderWidth: 2, borderColor: FROST.line }, // trapped: a frosty rim + a frost band above the text
  frostBand: { position: "absolute", left: 0, right: 0, top: 0 }, // ends where the text starts: never under it (contrast)
  frostDot: { width: FROST_D, height: FROST_D, borderRadius: FROST_D / 2, backgroundColor: FROST.line, alignItems: "center", justifyContent: "center", marginRight: 2 },
  frostN: { fontSize: 8, lineHeight: 10, fontFamily: fonts.bold, color: FROST.label },
  cap: { position: "absolute", left: 0, right: 0, flexDirection: "row", gap: 3, alignItems: "center", justifyContent: "center" },
  mark: { position: "absolute" },
  gap: { marginRight: 2 },
  ringBadge: { borderWidth: 1.4, alignItems: "center", justifyContent: "center", marginRight: 2 },
  inlineRow: { flexDirection: "row", alignItems: "center", justifyContent: "center" },
  badge: { fontSize: COUNT, lineHeight: 10, fontFamily: fonts.semibold },
  dbg: { position: "absolute", left: 3, bottom: 2, color: "#FFE27A", backgroundColor: "rgba(0,0,0,0.55)", borderRadius: 4, paddingHorizontal: 3, overflow: "hidden" },
  lines: { position: "absolute", left: 0, right: 0, alignItems: "center", justifyContent: "center" },
});
