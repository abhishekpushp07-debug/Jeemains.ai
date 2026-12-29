// Phase 63d (REQ-6314..6318): the living liquid orb. A clear glass sphere holding a glowing liquid about half full:
// two layered sine waves (back darker, front brighter; different phase and speed) slosh and gently rise and fall,
// tiny luminous bubbles rise and fade, and now and then a small splash droplet leaps above the surface. `surge`
// (a counter: bump it) makes the liquid splash up and settle (about 600 ms).
// Cost: 2 animated wave layers per orb (static 16-point-per-period SVG paths moved by transforms; path `d` animation
// does not reach the DOM on web), a few transform-only views; everything on the UI thread, no JS per frame. Paused (prop, app in background, Reduce Motion) = static, half full and glossy.
// Reduce Transparency: the glass turns solid, the liquid keeps its colour. Ruby (the Quiz portal) also gets a soft aura.
import { type ComponentRef, memo, useEffect, useId, useRef, useState, useSyncExternalStore } from "react";
import { AppState, Platform, StyleSheet, View, type ViewStyle, useWindowDimensions } from "react-native";
import Animated, {
  cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withSequence, withSpring, withTiming,
} from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGradient, Path, Stop } from "react-native-svg";

import { LOOPS, useMotion } from "@/src/motion/MotionProvider";
import { liquidOf, useTheme } from "@/src/theme";
import { useLiquidFlags } from "./flags";


export type OrbTone = "ruby" | "cyan" | "emerald" | "violet" | "gold";
// [surface (bright), depth (deep)] per look: light gets slightly deeper liquid and a softer glow
const TONES: Record<OrbTone, { dark: [string, string]; light: [string, string]; glow: string }> = {
  ruby: { dark: ["#FF3B4E", "#7A0614"], light: ["#E3192E", "#6A0410"], glow: "255,45,70" },
  cyan: { dark: ["#38E8FF", "#1546D6"], light: ["#10B8E0", "#1238B8"], glow: "56,200,255" },
  emerald: { dark: ["#4DFFB0", "#037A4A"], light: ["#10C47E", "#04633C"], glow: "60,240,160" },
  violet: { dark: ["#B78CFF", "#3A1FB0"], light: ["#8E5CF0", "#2E1898"], glow: "160,120,255" },
  gold: { dark: ["#FFD45C", "#B8560A"], light: ["#F2B21C", "#9A4806"], glow: "255,190,60" },
};

// app foreground state, shared by every orb
const appSubs = new Set<() => void>();
let active = AppState.currentState !== "background";
let wired = false;
const subscribe = (f: () => void) => {
  if (!wired) { wired = true; AppState.addEventListener("change", (s) => { const a = s === "active" || (Platform.OS === "web" && s !== "background"); if (a !== active) { active = a; appSubs.forEach((g) => g()); } }); }
  appSubs.add(f);
  return () => { appSubs.delete(f); };
};
const useAppActive = () => useSyncExternalStore(subscribe, () => active, () => active);

const N = 16; // points per wavelength
/** One period-S sine surface (crest at y = 0 … 2·amp) over two periods, filled down to 1.3·S. Built once. */
function wavePath(S: number, amp: number, phase: number) {
  let d = "";
  for (let i = 0; i <= N * 2; i++) {
    const x = (S * i) / N;
    const y = amp + amp * Math.sin((x / S) * Math.PI * 2 + phase);
    d += `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
  }
  return `${d}L${S * 2},${S * 1.3}L0,${S * 1.3}Z`;
}
const css = (v: string) => (Platform.OS === "web" ? { backgroundImage: v } : { experimental_backgroundImage: v }) as ViewStyle;

type Props = {
  size: number; tone: OrbTone; color?: [string, string]; level?: number; speed?: number; phase?: number;
  paused?: boolean; surge?: number; bubbles?: number; sparks?: boolean; children?: React.ReactNode; testID?: string;
  /** Phase 63c: pause while scrolled off screen (checks its window position twice a second; no per-frame work) */
  autoPause?: boolean;
};


// Phase 105 (pocket 5): on the web the orb's loops are CSS keyframes (the compositor), not a JS clock that rewrote six
// inline transforms every frame: the tab bar's Quiz orb alone kept ~half of a 6×-throttled main thread busy on an idle
// Home (style recalc + layerize each frame). Same motion: the keyframes sample the very same functions as the worklets
// below (linear clock, the slosh between 0.5 and 1 with an in-out sine, the out-quad splash after its pause, the bubbles
// from their start phase to 1). Native keeps the Reanimated worklets (UI thread).
const WEB = Platform.OS === "web";
const SINE = "cubic-bezier(0.37, 0, 0.63, 1)"; // Easing.inOut(Easing.sin)
const kfCache = new Map<string, ViewStyle>();
const kf = (key: string, make: () => object) => {
  let v = kfCache.get(key);
  if (!v) { v = StyleSheet.create({ k: make() as ViewStyle }).k; kfCache.set(key, v); }
  return v;
};
const frames = (n: number, at: (u: number) => object) => Object.fromEntries(Array.from({ length: n + 1 }, (_, j) => [`${((j / n) * 100).toFixed(2)}%`, at(j / n)]));

function useOnScreen(enabled: boolean) {
  const ref = useRef<ComponentRef<typeof View>>(null);
  const { height } = useWindowDimensions();
  const [on, setOn] = useState(true);
  useEffect(() => {
    if (!enabled) { setOn(true); return; }
    const id = setInterval(() => {
      ref.current?.measureInWindow?.((_x: number, y: number, _w: number, h: number) => { const v = y + h > 0 && y < height; setOn((o) => (o === v ? o : v)); });
    }, 500);
    return () => clearInterval(id);
  }, [enabled, height]);
  return [ref, on] as const;
}

export const LiquidOrb = memo(function LiquidOrb({ size: S, tone, color, level = 0.5, speed = 1, phase = 0, paused, surge = 0, bubbles = 3, sparks, children, testID, autoPause }: Props) {
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const appOn = useAppActive();
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  const light = scheme === "light";
  const toneSet = TONES[tone];
  const [top, deep] = color ?? (light ? toneSet.light : toneSet.dark);
  const [box, onScreen] = useOnScreen(!!autoPause && animate && LOOPS && appOn && !paused);
  const run = animate && LOOPS && appOn && !paused && onScreen; // P133b: the orb rests at its still picture
  const gid = `orb${useId().replace(/[^a-zA-Z0-9]/g, "")}`;

  const t = useSharedValue(0); // wave clock, 0..1 (loops seamlessly: integer wave multiples)
  const slosh = useSharedValue(0.5); // the slow rise and fall
  const kick = useSharedValue(0); // the press surge
  const splash = useSharedValue(0);
  useEffect(() => {
    if (!run || WEB) { cancelAnimation(t); cancelAnimation(slosh); cancelAnimation(splash); return; } // web: CSS keyframes
    t.set(0);
    t.set(withRepeat(withTiming(1, { duration: 4200 / speed, easing: Easing.linear }), -1, false));
    slosh.set(withRepeat(withTiming(1, { duration: 5200 / speed, easing: Easing.inOut(Easing.sin) }), -1, true));
    const gap = 6000 + ((phase * 997) % 3000); // every 6–9 s, different per orb
    splash.set(withRepeat(withSequence(withDelay(gap, withTiming(1, { duration: 520, easing: Easing.out(Easing.quad) })), withTiming(0, { duration: 0 })), -1, false));
    return () => { cancelAnimation(t); cancelAnimation(slosh); cancelAnimation(splash); };
  }, [run, speed, phase, t, slosh, splash]);
  useEffect(() => {
    if (!surge || !animate) return;
    kick.set(withSequence(withTiming(1, { duration: 150, easing: Easing.out(Easing.quad) }), withSpring(0, { damping: 7, stiffness: 120, mass: 0.6 })));
  }, [surge, animate, kick]);

  // Each wave is a static periodic path (period = the orb's width) drawn twice as wide; it scrolls by one period per
  // loop (transform only, so it runs on the UI thread on every platform, web included) while the level sloshes.
  const ampF = S * 0.036, ampB = S * 0.028;
  const layer = (front: boolean) => {
    "worklet";
    const k = kick.get();
    const sl = front ? slosh.get() : 1 - slosh.get(); // the two surfaces bob against each other: a slosh
    const surf = S * (1 - level - (sl - 0.5) * 0.08 - k * 0.16) - (front ? ampF : ampB + S * 0.022);
    const x = front ? -S * t.get() : -S + ((S * t.get() * 2) % S); // back runs the other way, twice as fast
    return { transform: [{ translateX: x }, { translateY: surf }, { scaleY: 1 + k * 0.7 }] };
  };
  const backStyle = useAnimatedStyle(() => layer(false), [S, level]);
  const frontStyle = useAnimatedStyle(() => layer(true), [S, level]);
  const drop = useAnimatedStyle(() => {
    const p = splash.get();
    const surf = S * (1 - level);
    return { opacity: p > 0 && p < 1 ? Math.sin(p * Math.PI) : 0, transform: [{ translateY: surf - Math.sin(p * Math.PI) * S * 0.22 }] };
  });

  const glass = solid ? liquidOf(colors).solid : light
    ? `radial-gradient(circle at 35% 30%, rgba(255,255,255,0.92) 0%, rgba(${toneSet.glow},0.16) 50%, rgba(${toneSet.glow},0.34) 100%)`
    : "radial-gradient(circle at 35% 30%, rgba(120,135,210,0.45) 0%, rgba(30,36,80,0.55) 55%, rgba(10,12,34,0.75) 100%)";
  return (
    <View ref={box} testID={testID} pointerEvents="none" style={{ width: S, height: S }}>
      {/* the light spill under the orb */}
      <View style={[styles.spill, { left: -S * 0.15, right: -S * 0.15, bottom: -S * 0.2, height: S * 0.5 }, css(`radial-gradient(closest-side, rgba(${toneSet.glow},${light ? 0.28 : 0.5}) 0%, rgba(${toneSet.glow},0) 100%)`)]} />
      <View style={[styles.clip, { width: S, height: S, borderRadius: S / 2 }, solid ? { backgroundColor: glass } : css(glass)]}>
        {WEB ? <WebWave S={S} level={level} speed={speed} run={run} front={false} amp={ampB} kick={kick}>
          <Svg width={S * 2} height={S * 1.3}><Path d={wavePath(S, ampB, phase + 1.7)} fill={deep} fillOpacity={0.8} /></Svg>
        </WebWave> : <Animated.View style={[styles.wave, { width: S * 2, height: S * 1.3 }, backStyle]}>
          <Svg width={S * 2} height={S * 1.3}><Path d={wavePath(S, ampB, phase + 1.7)} fill={deep} fillOpacity={0.8} /></Svg>
        </Animated.View>}
        {WEB ? <WebWave S={S} level={level} speed={speed} run={run} front amp={ampF} kick={kick}>
          <Svg width={S * 2} height={S * 1.3}>
            <Defs>
              <SvgGradient id={gid} x1="0" y1="0" x2="0" y2="1">
                <Stop offset="0" stopColor={top} stopOpacity="1" />
                <Stop offset="0.75" stopColor={deep} stopOpacity="1" />
              </SvgGradient>
            </Defs>
            <Path d={wavePath(S, ampF, phase)} fill={`url(#${gid})`} />
          </Svg>
        </WebWave> : <Animated.View style={[styles.wave, { width: S * 2, height: S * 1.3 }, frontStyle]}>
          <Svg width={S * 2} height={S * 1.3}>
            <Defs>
              <SvgGradient id={gid} x1="0" y1="0" x2="0" y2="1">
                <Stop offset="0" stopColor={top} stopOpacity="1" />
                <Stop offset="0.75" stopColor={deep} stopOpacity="1" />
              </SvgGradient>
            </Defs>
            <Path d={wavePath(S, ampF, phase)} fill={`url(#${gid})`} />
          </Svg>
        </Animated.View>}
        {/* the liquid lighting the glass from inside */}
        <View style={[StyleSheet.absoluteFill, css(`radial-gradient(circle at 50% 78%, rgba(${toneSet.glow},${light ? 0.3 : 0.55}) 0%, rgba(${toneSet.glow},0) 62%)`)]} />
        {Array.from({ length: bubbles }, (_, i) => <Bubble key={i} i={i} S={S} level={level} run={run} speed={speed} spark={sparks} phase={phase} />)}
        {/* web: a plain View, since Reanimated's Animated.View takes animation* props for its own CSS system and drops RNW keyframes */}
        {WEB ? <View style={[styles.drop, { left: S * 0.56, width: S * 0.07, height: S * 0.09, borderRadius: S * 0.05, backgroundColor: top }, webDrop(S, level, phase, run)]} />
          : <Animated.View style={[styles.drop, { left: S * 0.56, width: S * 0.07, height: S * 0.09, borderRadius: S * 0.05, backgroundColor: top }, drop]} />}
        {/* glass: the inner shadow at the bottom, the specular arc top-left and a glint */}
        <View style={[StyleSheet.absoluteFill, { borderRadius: S / 2, boxShadow: `inset 0 ${-S * 0.08}px ${S * 0.16}px rgba(0,0,0,${light ? 0.22 : 0.45}), inset 0 ${S * 0.04}px ${S * 0.1}px rgba(255,255,255,${light ? 0.55 : 0.25})` }]} />
        <View style={[styles.arc, { top: S * 0.08, left: S * 0.12, width: S * 0.56, height: S * 0.5, borderTopLeftRadius: S * 0.5, borderTopWidth: Math.max(1.5, S * 0.045), borderLeftWidth: Math.max(1, S * 0.025) }]} />
        <View style={[styles.glint, { top: S * 0.17, left: S * 0.26, width: S * 0.12, height: S * 0.07, borderRadius: S * 0.05 }]} />
        {/* P133b (root nit): the still orb's top-left specular bloom, so the static liquid keeps its wet depth in dark */}
        <View style={[StyleSheet.absoluteFill, { borderRadius: S / 2 }, css(`radial-gradient(circle at 30% 24%, rgba(255,255,255,${light ? 0.32 : 0.26}) 0%, rgba(255,255,255,0) 34%)`)]} />
      </View>
      <View style={[StyleSheet.absoluteFill, { borderRadius: S / 2, borderWidth: 1, borderColor: light ? "rgba(255,255,255,0.9)" : "rgba(220,230,255,0.45)", boxShadow: `${light ? "0 0 0 0.5px rgba(28,44,96,0.18)" : "0 0 0 0.5px rgba(0,0,0,0.5)"}${tone === "ruby" ? `, 0 0 ${S * 0.2}px rgba(${toneSet.glow},${light ? 0.45 : 0.75}), 0 0 ${S * 0.55}px rgba(${toneSet.glow},${light ? 0.22 : 0.4})` : ""}` }]} />
      {/* the icon floats a little low, in the liquid, so a white line icon stays crisp in the light look too */}
      {children ? <View style={[styles.centre, { transform: [{ translateY: S * 0.07 }] }]}>{children}</View> : null}
    </View>
  );
});

/** One tiny luminous bubble (or spark) rising from the depth to the surface and fading, on its own long loop. */
function Bubble({ i, S, level, run, speed, spark, phase }: { i: number; S: number; level: number; run: boolean; speed: number; spark?: boolean; phase: number }) {
  const p = useSharedValue(((i * 0.37 + phase) % 1));
  useEffect(() => {
    if (!run || WEB) { cancelAnimation(p); return; } // web: CSS keyframes (webBubble)
    const dur = (spark ? 1800 : 3200 + i * 700) / speed;
    p.set(withDelay(i * 450, withRepeat(withTiming(1, { duration: dur, easing: Easing.linear }), -1, false)));
    return () => cancelAnimation(p);
  }, [run, i, speed, spark, p]);
  const x = S * (0.3 + ((i * 0.23 + phase * 0.1) % 0.4));
  const r = Math.max(1.6, S * (spark ? 0.028 : 0.035 + (i % 2) * 0.015));
  const st = useAnimatedStyle(() => {
    const v = p.get();
    const y = S * 0.92 - v * S * (level + 0.02);
    // P133b: at rest each bubble keeps its best frame (part-way up, lit), so the still orb reads as liquid, not a flat fill
    return { opacity: Math.sin(v * Math.PI) * (spark ? 0.95 : 0.75), transform: [{ translateY: y }, { translateX: Math.sin(v * 6 + i) * S * 0.02 }] };
  }, [run]);
  const look = { left: x, width: r * 2, height: r * 2, borderRadius: r, backgroundColor: spark ? "rgba(255,255,255,0.95)" : "rgba(255,255,255,0.7)", boxShadow: spark ? "0 0 4px rgba(200,240,255,0.9)" : undefined };
  if (WEB) return <View style={[styles.bubble, look, webBubble(S, level, i, phase, run, speed, spark)]} />;
  return <Animated.View style={[styles.bubble, look, st]} />;
}

const styles = StyleSheet.create({
  spill: { position: "absolute" },
  clip: { overflow: "hidden" },
  drop: { position: "absolute", top: 0 },
  wave: { position: "absolute", left: 0, top: 0 },
  bubble: { position: "absolute", top: 0 },
  arc: { position: "absolute", borderColor: "transparent", borderTopColor: "rgba(255,255,255,0.85)", borderLeftColor: "rgba(255,255,255,0.5)", transform: [{ rotate: "-18deg" }] },
  glint: { position: "absolute", backgroundColor: "rgba(255,255,255,0.92)", transform: [{ rotate: "-30deg" }] },
  centre: { position: "absolute", left: 0, top: 0, right: 0, bottom: 0, alignItems: "center", justifyContent: "center" },
});

/** Web: one wave as three nested boxes: the slosh (translateY keyframes), the scroll (translateX keyframes) and the press
 *  surge (a short Reanimated style, idle otherwise), composed exactly like the worklet's [translateX, translateY, scaleY]. */
function WebWave({ S, level, speed, run, front, amp, kick, children }: { S: number; level: number; speed: number; run: boolean; front: boolean; amp: number; kick: { get: () => number }; children: React.ReactNode }) {
  const y = (sl: number) => S * (1 - level - (sl - 0.5) * 0.08) - (front ? amp : amp + S * 0.022);
  const from = front ? 0.5 : 0.5, to = front ? 1 : 0; // slosh 0.5 → 1; the back surface bobs against it (1 − slosh)
  const slosh = kf(`ws${S}|${level}|${front}|${amp}`, () => ({ animationKeyframes: [{ "0%": { transform: `translateY(${y(from)}px)` }, "100%": { transform: `translateY(${y(to)}px)` } }], animationTimingFunction: SINE, animationIterationCount: "infinite", animationDirection: "alternate" }));
  const scroll = kf(`wx${S}|${front}`, () => ({ animationKeyframes: [{ "0%": { transform: "translateX(" + (front ? 0 : -S) + "px)" }, "100%": { transform: "translateX(" + (front ? -S : 0) + "px)" } }], animationTimingFunction: "linear", animationIterationCount: "infinite" }));
  const surge = useAnimatedStyle(() => { const k = kick.get(); return { transform: [{ translateY: -S * k * 0.16 }, { scaleY: 1 + k * 0.7 }] }; });
  const box = { position: "absolute" as const, left: 0, top: 0, width: S * 2, height: S * 1.3 };
  const still = { transform: [{ translateY: y(from) }] };
  return (
    <View style={[box, run ? [slosh, { animationDuration: `${5200 / speed}ms` } as ViewStyle] : still]}>
      <View style={[box, run ? [scroll, { animationDuration: `${(front ? 4200 : 2100) / speed}ms` } as ViewStyle] : front ? null : { transform: [{ translateX: -S }] }]}>
        <Animated.View style={[box, surge]}>{children}</Animated.View>
      </View>
    </View>
  );
}

/** Web: the splash drop every 6–9 s (the worklet's pause, then 520 ms out-quad), sampled into keyframes. */
function webDrop(S: number, level: number, phase: number, run: boolean): ViewStyle {
  const surf = S * (1 - level);
  if (!run) return { opacity: 0, transform: [{ translateY: surf }] };
  const gap = 6000 + ((phase * 997) % 3000), cycle = gap + 520, rest = gap / cycle;
  return [kf(`wd${S}|${level}|${phase}`, () => ({
    animationKeyframes: [{ "0%": { opacity: 0, transform: `translateY(${surf}px)` }, ...Object.fromEntries(Array.from({ length: 13 }, (_, j) => {
      const v = j / 12, p = 1 - (1 - v) * (1 - v), s2 = Math.sin(p * Math.PI);
      return [`${((rest + (1 - rest) * v) * 100).toFixed(3)}%`, { opacity: p > 0 && p < 1 ? s2 : 0, transform: `translateY(${surf - s2 * S * 0.22}px)` }];
    })) }], animationTimingFunction: "linear", animationIterationCount: "infinite",
  })), { animationDuration: `${cycle}ms` } as ViewStyle] as unknown as ViewStyle;
}

/** Web: one bubble from its start phase to the surface, on its own loop (the worklet's clock, sampled). */
function webBubble(S: number, level: number, i: number, phase: number, run: boolean, speed: number, spark?: boolean): ViewStyle {
  const p0 = (i * 0.37 + phase) % 1;
  const at = (v: number) => ({ opacity: run ? Math.sin(v * Math.PI) * (spark ? 0.95 : 0.75) : 0, transform: `translateY(${S * 0.92 - v * S * (level + 0.02)}px) translateX(${Math.sin(v * 6 + i) * S * 0.02}px)` });
  const still = at(p0);
  if (!run) return { opacity: Math.sin(p0 * Math.PI) * (spark ? 0.95 : 0.75), transform: [{ translateY: S * 0.92 - p0 * S * (level + 0.02) }, { translateX: Math.sin(p0 * 6 + i) * S * 0.02 }] }; // P133b: the still orb keeps its lit bubbles
  const dur = (spark ? 1800 : 3200 + i * 700) / speed;
  return [{ opacity: still.opacity, transform: [{ translateY: S * 0.92 - p0 * S * (level + 0.02) }, { translateX: Math.sin(p0 * 6 + i) * S * 0.02 }] },
    kf(`wb${S}|${level}|${i}|${phase}|${!!spark}`, () => ({ animationKeyframes: [frames(16, (u) => at(p0 + (1 - p0) * u))], animationTimingFunction: "linear", animationIterationCount: "infinite" })),
    { animationDuration: `${dur}ms`, animationDelay: `${i * 450}ms` } as ViewStyle] as unknown as ViewStyle;
}

