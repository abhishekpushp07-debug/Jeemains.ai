// Phase 105 part 2: Rapid Fire's endless loops on the web as compositor CSS. Reanimated's CSS animations
// (`animationName` = a `css.keyframes` object on an Animated.View, as Glitter already does) run off the JS thread. The
// worklet loops they replace ran on the JS thread on the web, rewriting styles every frame. Each loop is sampled from the
// same curve and timing as its worklet, so it moves the same. Native keeps its worklets (the callers branch on WEB_LOOP).
import { Platform } from "react-native";
import { css } from "react-native-reanimated";

export const WEB_LOOP = Platform.OS === "web";

export const ease = {
  outQuad: (x: number) => 1 - (1 - x) * (1 - x),
  inOutQuad: (x: number) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2),
  inOutSine: (x: number) => -(Math.cos(Math.PI * x) - 1) / 2,
  linear: (x: number) => x,
  bounce: (t: number) => {
    if (t < 1 / 2.75) return 7.5625 * t * t;
    if (t < 2 / 2.75) { const u = t - 1.5 / 2.75; return 7.5625 * u * u + 0.75; }
    if (t < 2.5 / 2.75) { const u = t - 2.25 / 2.75; return 7.5625 * u * u + 0.9375; }
    const u = t - 2.625 / 2.75; return 7.5625 * u * u + 0.984375;
  },
};

const cache = new Map<string, unknown>();
/** Keyframes sampled from `frame(u)`, u = 0..1 over one cycle (linear timing between samples). Cached by `key`. */
export function sampled(key: string, frame: (u: number) => object, steps = 32): unknown {
  let k = cache.get(key);
  if (!k) {
    const f: Record<string, object> = {};
    for (let j = 0; j <= steps; j++) f[`${((j / steps) * 100).toFixed(2)}%`] = frame(j / steps);
    k = css.keyframes(f as never);
    cache.set(key, k);
  }
  return k;
}

/** A piecewise curve: segments of [duration ms, from, to, easing]; returns the cycle length and t(u). */
export function track(segs: [number, number, number, (x: number) => number][]): [number, (u: number) => number] {
  const total = segs.reduce((n, s) => n + s[0], 0);
  return [total, (u: number) => {
    let at = u * total;
    for (let i = 0; i < segs.length; i++) {
      const [d, a, b, e] = segs[i];
      if (at <= d || i === segs.length - 1) { const x = d ? Math.min(1, at / d) : 1; return a + (b - a) * e(x); }
      at -= d;
    }
    return 0;
  }];
}

/** The style that plays `name` forever (CSS timing linear: the curve is in the samples). */
export const loop = (name: unknown, duration: number, delay = 0) =>
  ({ animationName: name, animationDuration: duration, animationDelay: delay, animationIterationCount: "infinite", animationTimingFunction: "linear" }) as object;
