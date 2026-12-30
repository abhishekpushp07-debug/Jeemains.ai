// Phase 90 (REQ-9019c, REQ-9030..9033): the Match board - tiles at their cells, a pan gesture that owns every swipe that
// STARTS on the board (the page scroll is switched off while a finger is down on it), merge ghosts and 2D ripple splashes.
import { memo, type RefObject, useEffect } from "react";
import { LinearGradient } from "@/src/kit/Gradient";
import { StyleSheet, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { runOnJS, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import type { Dir } from "../engine";
import { TILE } from "../tilefit";
import { DropTile, type TileView } from "./Tile";
import { anchorFit } from "./tileText";

export type Splash = { key: string; x: number; y: number; size: number; tint: string; drops?: number; fast?: boolean; burst?: string }; // drops (94b): the splash of n+1 droplets; fast: <= 250 ms; burst (v3): every other droplet in this colour

const Ripple = memo(function Ripple({ s, reduce }: { s: Splash; reduce: boolean }) {
  const t = useSharedValue(0);
  useEffect(() => { t.set(withTiming(1, { duration: s.drops || s.fast ? 250 : reduce ? 200 : 450 })); }, [t, reduce, s.drops, s.fast]); // 94b production splash: <= 250 ms
  const a = useAnimatedStyle(() => ({ opacity: (1 - t.get()) * 0.7, transform: [{ scale: reduce ? 1 : 0.35 + t.get() * 1.2 }] }));
  const b = useAnimatedStyle(() => ({ opacity: (1 - t.get()) * 0.5, transform: [{ scale: reduce ? 1 : 0.35 + t.get() * 1.7 }] }));
  const base = { position: "absolute" as const, left: s.x - s.size / 2, top: s.y - s.size / 2, width: s.size, height: s.size, borderRadius: s.size / 2, borderColor: s.tint };
  return (
    <>
      <Animated.View pointerEvents="none" testID="match-splash" style={[base, { borderWidth: 3 }, a]} />
      <Animated.View pointerEvents="none" style={[base, { borderWidth: 1.5 }, b]} />
      {Array.from({ length: s.drops ?? 0 }, (_, i) => <Drop key={i} s={s} i={i} t={t} reduce={reduce} />)}
    </>
  );
});

/** One droplet of the completion splash, flung out from the anchor's centre (Reduce Motion: it only fades). */
function Drop({ s, i, t, reduce }: { s: Splash; i: number; t: { get: () => number }; reduce: boolean }) {
  const ang = (i / (s.drops ?? 1)) * Math.PI * 2 - Math.PI / 2, d = s.size * 0.62, r = Math.max(5, s.size * 0.09);
  const st = useAnimatedStyle(() => ({ opacity: 1 - t.get(), transform: [{ translateX: reduce ? Math.cos(ang) * d : Math.cos(ang) * d * t.get() }, { translateY: reduce ? Math.sin(ang) * d : Math.sin(ang) * d * t.get() }, { scale: 1 - 0.4 * t.get() }] }));
  return <Animated.View pointerEvents="none" style={[{ position: "absolute", left: s.x - r, top: s.y - r, width: 2 * r, height: 2 * r, borderRadius: r, backgroundColor: s.burst && i % 2 ? s.burst : s.tint, borderWidth: 1, borderColor: s.burst && i % 2 ? "rgba(194,29,61,0.55)" : "rgba(255,255,255,0.85)" }, st]} />;
}

/** An empty-cell slot. v5.1: under a CIRCLE anchor the slot fades out, so the frosted panel shows round the circle (as
 *  the reference) instead of a square cell's corners; it fades back when the circle leaves. */
const Cell = memo(function Cell({ i, w, color, skin, under, reduce }: { i: number; w: number; color?: string; skin?: { shade: string; light: string }; under: boolean; reduce: boolean }) {
  const o = useSharedValue(under ? 0 : 1);
  useEffect(() => { o.set(withTiming(under ? 0 : 1, { duration: reduce ? 0 : under ? 140 : 180 })); }, [under, reduce, o]);
  const st = useAnimatedStyle(() => ({ opacity: o.get() }));
  const r = cellXY(0, w).w * CELL_R;
  return <Animated.View style={[styles.cell, cellStyle(i, w), color ? { backgroundColor: color } : null, st]}>
    {skin ? <><LinearGradient colors={[skin.shade, "rgba(255,255,255,0)", skin.light]} locations={[0, 0.42, 1]} style={[StyleSheet.absoluteFill, { borderRadius: r }]} />
      <View style={[StyleSheet.absoluteFill, styles.cellEdge, { borderTopColor: skin.shade, borderRadius: r }]} /></> : null}
  </Animated.View>;
});

export function Board(p: { w: number; h: number; tiles: TileView[]; splashes: Splash[]; reduce: boolean; onSwipe: (d: Dir) => void; setScroll: (on: boolean) => void; surface: string; cell?: string; label?: string;
  skin?: { rim: string; glow: string; shade: string; light: string }; scrollRef?: RefObject<unknown> }) { // 94c: the frosted container's white rim + glow, the cells' inner shading
  // Phase 137 (REQ-13711): the worklets capture only the two callbacks (not the whole props object with every tile), and on native the
  // board's pan blocks the page's gesture-handler ScrollView: Android's scroll view otherwise takes the vertical swipe before the pan
  // activates, so the board never moved. Web keeps its old path (no ref: same gesture as before).
  const { onSwipe, setScroll } = p;
  const base = Gesture.Pan().minDistance(10)
    .onBegin(() => { runOnJS(setScroll)(false); })
    .onEnd((e) => {
      const ax = Math.abs(e.translationX), ay = Math.abs(e.translationY);
      if (Math.max(ax, ay) < 18) return;
      runOnJS(onSwipe)(ax > ay ? (e.translationX > 0 ? "right" : "left") : (e.translationY > 0 ? "down" : "up"));
    })
    .onFinalize(() => { runOnJS(setScroll)(true); });
  const pan = p.scrollRef ? base.blocksExternalGesture(p.scrollRef as never) : base;
  const step = cellXY(1, p.w).x - cellXY(0, p.w).x, pad = cellXY(0, p.w).x;
  const round = new Set(p.tiles.filter((t) => t.kind === "anchor" && !t.ghost && !t.gone && anchorFit(t.text, t.w).circle)
    .map((t) => Math.round((t.y - pad) / step) * TILE.cols + Math.round((t.x - pad) / step)));
  return (
    <GestureDetector gesture={pan}>
      <View testID="match-board" collapsable={false} accessibilityLabel={p.label} style={[styles.board, { width: p.w, height: p.h, backgroundColor: p.surface }, p.skin ? { borderRadius: 24, boxShadow: `0 8px 30px ${p.skin.glow}, 0 0 0 1px rgba(255,255,255,0.6)` } : null]}>
        {p.skin ? <LinearGradient pointerEvents="none" colors={PANEL} locations={[0, 0.5, 1]} style={[StyleSheet.absoluteFill, { borderRadius: 24 }]} /> : null}
        {p.skin ? <View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.rim, { borderRadius: 24, borderColor: p.skin.rim }]} /> : null}
        {Array.from({ length: TILE.cols * TILE.cols }, (_, i) => <Cell key={i} i={i} w={p.w} color={p.cell} skin={p.skin} under={round.has(i)} reduce={p.reduce} />)}
        {p.tiles.map((t) => <DropTile {...t} key={t.key} />)}
        {p.splashes.map((s) => <Ripple key={s.key} s={s} reduce={p.reduce} />)}
      </View>
    </GestureDetector>
  );
}

/** v4.2: square cells (1 : 1) at every width - a square 5x5 board, as the owner's reference. */
export function cellXY(i: number, boardW: number) {
  const n = TILE.cols, tw = (boardW - 2 * TILE.boardPad - (n - 1) * TILE.gap) / n;
  return { x: TILE.boardPad + (i % n) * (tw + TILE.gap), y: TILE.boardPad + Math.floor(i / n) * (tw + TILE.gap), w: tw, h: tw };
}
const CELL_R = 0.3; // v5.1: puffy rounded empty cells, as the jelly facts
const PANEL = ["rgba(255,255,255,0.55)", "rgba(255,255,255,0.12)", "rgba(255,255,255,0.4)"] as const; // the frosted white panel's light
const cellStyle = (i: number, w: number) => { const c = cellXY(i, w); return { left: c.x, top: c.y, width: c.w, height: c.h, borderRadius: c.w * CELL_R }; };

const styles = StyleSheet.create({
  board: { borderRadius: 20, overflow: "hidden", alignSelf: "center" },
  cell: { position: "absolute", backgroundColor: "rgba(255,255,255,0.05)" },
  rim: { borderWidth: 2.5 }, // the glowing white rim
  cellEdge: { borderTopWidth: 1.5, borderBottomWidth: 1.5, borderBottomColor: "rgba(255,255,255,0.65)" }, // the inner shadow's top lip, the lit bottom edge
});
