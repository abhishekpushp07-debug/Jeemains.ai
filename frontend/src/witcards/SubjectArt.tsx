// Pocket L1: one owner logo, cropped to its glass tile (src/witcards/subjectArt.ts). Smooth first:
// - pure layout (percentages + aspectRatio), no measuring pass and no extra render: the crop window (the whole glass tile
//   plus an even margin) is fitted to the box's height (or width when narrower), centred, and the spare width is filled by
//   more of the same image's own glow (L2: the full-width tile is gone, and the mirrored glow bands with it);
// - the caller's placeholder (the old orb tile) sits under the image until it has loaded, so nothing shifts; offline or a
//   failed load simply keeps the placeholder (no broken image, ever);
// - expo-image, memory-disk cache, recyclingKey, a ≤150 ms fade; it decodes at the view's size (Android downsamples, the web
//   asks the browser for the element size), never at 2000×2000;
// - useAfterFirstPaint(): Home's art (tiles, ring bubbles, background) starts only once Home has painted and gone idle;
//   prefetchHome(exam) then warms that exam's set into the memory-disk cache (L2: only what that exam shows).
import { Image } from "expo-image";
import { startTransition, useEffect, useState } from "react";
import { StyleSheet, View, type LayoutChangeEvent, type StyleProp, type ViewStyle } from "react-native";

import { BUBBLE_ART, artFor, homeArt, small, type BubbleId } from "@/src/witcards/subjectArt";

export function prefetchHome(exam: "JEE" | "NEET"): void {
  void Image.prefetch(homeArt(exam), "memory-disk").catch(() => undefined);
}

// one shared "Home has painted and gone idle" moment for every piece of Home art; once passed it stays passed (a return
// to Home shows the cached art straight away)
let painted = false;
let waiting: ReturnType<typeof setTimeout> | null = null;
const painters = new Set<() => void>();
export function useAfterFirstPaint(): boolean {
  const [ok, setOk] = useState(painted);
  useEffect(() => {
    if (painted) { setOk(true); return; }
    const f = () => setOk(true);
    painters.add(f);
    if (!waiting) {
      const idle = (globalThis as { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number }).requestIdleCallback;
      const go = () => { painted = true; startTransition(() => painters.forEach((p) => p())); painters.clear(); }; // Phase 106 part 2: in time slices
      waiting = setTimeout(() => (idle ? idle(go, { timeout: 2000 }) : go()), 300);
    }
    return () => { painters.delete(f); };
  }, []);
  return ok;
}

// L2 (measured): a dozen full-size owner images arriving in the same moment made the first seconds of scrolling stutter
// on a slow phone (their loads and fades landing together). useArtTurn() hands out turns in mount order (the background
// first, then the rings, then the tiles), one every 70 ms after first paint, so they arrive one by one. A return to
// Home finds them cached and shows them at once.
let turnsGiven = 0, turnsOpen = 0, ticker: ReturnType<typeof setInterval> | null = null;
const turnLs = new Set<() => void>();
function openTurns() {
  if (ticker) return;
  ticker = setInterval(() => {
    turnsOpen++; turnLs.forEach((f) => f());
    if (turnsOpen >= turnsGiven && ticker) { clearInterval(ticker); ticker = null; }
  }, 70);
}
export function useArtTurn(): boolean {
  const painted = useAfterFirstPaint();
  const [slot] = useState(() => turnsGiven++);
  const [ok, setOk] = useState(false);
  useEffect(() => {
    if (!painted) return;
    if (slot < turnsOpen) { setOk(true); return; }
    const f = () => { if (slot < turnsOpen) setOk(true); };
    turnLs.add(f); openTurns();
    return () => { turnLs.delete(f); };
  }, [painted, slot]);
  return ok;
}

/** L2: a round ring face as the owner's bubble, cropped square around the bubble (pill included), filling the ring's
 *  inner circle. The current face is the placeholder until the image is in; offline it simply stays. */
// Phase 141 revision 2 (REQ-14113): the owner's colourful bubble art is back inside the clean thin ring (static).
export function BubbleFace({ id, placeholder, testID, onLoad }: { id: BubbleId; placeholder: React.ReactNode; testID?: string; onLoad?: () => void }) {
  const ready = useArtTurn();
  const [loaded, setLoaded] = useState(false);
  const { uri, crop: c } = BUBBLE_ART[id];
  const [orig, setOrig] = useState(false); // phase 102: the small copy failed - use the original
  return (
    <>
      {!loaded ? placeholder : null}
      {ready ? <View testID={testID} pointerEvents="none" style={styles.fill}>
        <Image testID={testID ? `${testID}-image` : undefined} source={{ uri: orig ? uri : small(uri, 384) }} cachePolicy="memory-disk" recyclingKey={`bubble-${id}`} transition={120}
          contentFit="fill" allowDownscaling onLoad={() => { setLoaded(true); onLoad?.(); }} onError={() => setOrig(true)}
          style={{ position: "absolute", width: `${100 / c.s}%`, height: `${100 / c.s}%`, left: `${(-100 * c.x) / c.s}%`, top: `${(-100 * c.y) / c.s}%` }} />
      </View> : null}
    </>
  );
}

export function SubjectArt({ id, width, height, radius, placeholder, style, testID, defer }: {
  /** defer: keep only the placeholder for now (Home holds the logos until after its first paint) */
  defer?: boolean; id: string; width?: number; height?: number; radius: number; placeholder?: React.ReactNode; style?: StyleProp<ViewStyle>; testID?: string;
}) {
  const art = artFor(id);
  const [loaded, setLoaded] = useState(false);
  const [orig, setOrig] = useState(false); // phase 102: the small copy failed - use the original
  const [box, setBox] = useState<{ W: number; H: number } | null>(width !== undefined && height !== undefined ? { W: width, H: height } : null);
  const turn = useArtTurn();
  if (!art) return <>{placeholder}</>;
  const c = art.crop;
  const sized = width !== undefined && height !== undefined;
  // the crop box: as tall as the box (or as wide, when the box is narrower than the crop's shape), centred
  const tall = !sized || width / height >= c.w / c.h;
  // a box wider than the whole image at this height would show a sliver of tile at each side: grow the art just enough
  // to cover it. One measurement; re-renders only if the box changes.
  const grow = box ? Math.max(1, Math.round((box.W * c.h) / box.H * 1000) / 1000) : 1;
  // phase 103: the crop is the glass slab itself, clipped with the slab's own corner radius (c.r × its width)
  const cropW = box ? (box.W / box.H >= c.w / c.h ? (box.H * c.w) / c.h : box.W) * grow : 0;
  // a box already the crop's shape (Home's tiles) is itself the rounded clip: no second clip inside it (cheaper to scroll)
  const own = !box || Math.abs(box.W / box.H - c.w / c.h) > 0.01;
  const onLayout = (e: LayoutChangeEvent) => {
    const { width: W, height: H } = e.nativeEvent.layout;
    if (!box || Math.abs(box.W - W) > 0.5 || Math.abs(box.H - H) > 0.5) setBox({ W, H });
  };
  return (
    <View testID={testID} accessible={false} importantForAccessibility="no-hide-descendants" onLayout={onLayout}
      style={[styles.box, { borderRadius: radius }, sized ? { width, height } : styles.fill, style]}>
      {!loaded ? placeholder : null}
      {defer || !turn ? null : <View pointerEvents="none" style={[styles.crop, tall ? { height: "100%" } : { width: "100%" }, { aspectRatio: c.w / c.h }, own ? { overflow: "hidden", borderRadius: c.r * cropW / grow } : null, grow > 1 ? { transform: [{ scale: grow }] } : null]}>
        <Image testID={testID ? `${testID}-image` : undefined} source={{ uri: orig ? art.uri : small(art.uri, 1024) }} cachePolicy="memory-disk" recyclingKey={id}
          transition={120} contentFit="fill" allowDownscaling onLoad={() => setLoaded(true)} onError={() => setOrig(true)}
          style={{ position: "absolute", width: `${100 / c.w}%`, height: `${100 / c.h}%`, left: `${(-100 * c.x) / c.w}%`, top: `${(-100 * c.y) / c.h}%` }} />
      </View>}
    </View>
  );
}

const styles = StyleSheet.create({
  box: { overflow: "hidden", alignItems: "center", justifyContent: "center" },
  fill: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  crop: {},
});
