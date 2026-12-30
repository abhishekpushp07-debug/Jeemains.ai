// Phase 94b (REQ-9423/9424/9427/9434): the production 5×5 board. Live tiles at their cells (testID match-tile-<r>-<c>),
// plus short-lived ghosts from the last move's events: a fact flowing into its anchor (absorb), a completed anchor
// leaving with a splash of n+1 droplets, melting ice, evaporating rescue tiles. All motion is the lab's UI-thread tile
// animation (<= 250 ms; Reduce Motion = fades). A long press shows a tile's full text until release.
import { memo, type RefObject, useEffect, useMemo, useRef, useState } from "react";

import { bandFor, type Event, type Session, type SetDef } from "@/src/match/engine";
import { Board, cellXY, type Splash } from "@/src/match/ui/Board";
import type { TileView } from "@/src/match/ui/Tile";
import { TILE } from "@/src/match/tilefit";
import { hueOf, type Colours } from "@/src/match/ui/colours";
import { useMotion } from "@/src/motion/MotionProvider";
import type { Fx } from "./useMatchGame";

export const boardSize = (w: number) => w; // v4.2: square cells, a square board

type P = { s: Session; fx: Fx | null; col: Colours; byId: Map<string, SetDef>; w: number; reduce: boolean; dark: boolean; tint: string; deep: string;
  onSwipe: (d: "up" | "down" | "left" | "right") => void; setScroll: (on: boolean) => void; scrollRef?: RefObject<unknown>; onHold: (t: HoldT | null) => void; surface: string; cell: string;
  hint?: { fact: number; anchor: number } | null; skin?: { rim: string; glow: string; shade: string; light: string } }; // 94c

const NONE_T: TileView[] = [], NONE_S: Splash[] = [];

/** The long-press view of a tile; set (+ fact for a fact tile, none for the anchor) name it for a tile report (98). */
export type HoldT = { title: string; body: string; set?: string; fact?: string };
export const GameBoard = memo(function GameBoard(p: P) {
  const { s, fx, byId, w, reduce, dark, tint, deep, col } = p;
  const [doneSeq, setDoneSeq] = useState(-1); // the move whose ghosts and splashes have finished
  const bumps = useRef<Record<number, number>>({});
  const hold = useRef(p.onHold); hold.current = p.onHold;
  const live = useRef(new Map<number, HoldT>());
  const peeks = useRef(new Map<number, () => void>());
  const release = useRef(() => hold.current(null)).current;
  const peekOf = (id: number) => { let f = peeks.current.get(id); if (!f) { f = () => { const v = live.current.get(id); if (v) hold.current(v); }; peeks.current.set(id, f); } return f; };
  const fact = (set: string, f?: string) => byId.get(set)?.fact_pool.find((x) => x.fact_id === f);
  // Phase 113 (REQ-11305): on the low-end tier (Smooth Mode level 2) the tiles drop their decorative layers (shadow, specular
  // cap, glints, the inner bounce light) and splashes their flying droplets. Slides, merges and fills stay UI-thread animations.
  const lite = useMotion().smoothLevel === 2;
  const base = { tint, deep, dark, reduce, lite, onPeek: () => {} };

  // The last move's ghosts and splashes, built in the SAME render as the new board (v3: before, they came one frame
  // later from an effect, so merging/completing tiles blinked out for a frame). They clear after the animation.
  const last = useMemo(() => {
    const g: TileView[] = [], sp: Splash[] = [];
    if (!fx) return { g, sp };
    for (const e of fx.events as Event[]) {
      const tint = "set" in e ? hueOf(col.anchor(e.set)).hi : ""; // v4: ripples and bursts in the anchor's hue
      if (e.t === "merge") { const from = cellXY(e.from, w), to = cellXY(e.at, w);
        sp.push({ key: `rp${e.fact}-${fx.seq}`, x: to.x + to.w / 2, y: to.y + to.h / 2, size: to.w * 0.9, tint, fast: true });
        g.push({ ...base, key: `g${e.fact}-${fx.seq}`, kind: "fact", text: fact(e.set, e.factId)?.text ?? "", ...from, ghost: { x: to.x, y: to.y }, hue: col.fact(e.fact), sym: false, testID: `match-ghost-${e.fact}` }); }
      else if (e.t === "complete") {
        const at = cellXY(e.at, w);
        g.push({ ...base, key: `g${e.anchor}-${fx.seq}`, kind: "anchor", text: byId.get(e.set)?.anchor.text ?? "", ...at, gone: true, k: e.facts, n: e.facts, hue: col.anchor(e.set), testID: `match-ghost-${e.anchor}` });
        sp.push({ key: `sp${e.anchor}-${fx.seq}`, x: at.x + at.w / 2, y: at.y + at.h / 2, size: at.w * 1.6, tint, burst: "#FFFFFF", drops: e.facts + 1 }); // the splash of n+1: the anchor's hue + white
      } else if (e.t === "bump") bumps.current[e.tile] = (bumps.current[e.tile] ?? 0) + 1;
      else if (e.t === "melt") g.push({ ...base, key: `g${e.tile}-${fx.seq}`, kind: "ice", text: "", ...cellXY(e.at, w), gone: true, thaw: 0, thawMax: 1, testID: `match-ghost-${e.tile}` });
      else if (e.t === "rescue") e.tiles.forEach((t, j) => g.push({ ...base, key: `g${t.id}-${fx.seq}`, kind: t.kind, text: t.kind === "anchor" ? byId.get(t.set)?.anchor.text ?? "" : t.kind === "fact" ? fact(t.set, t.fact)?.text ?? "" : "", ...cellXY(e.cells[j] ?? 0, w), gone: true,
        hue: t.kind === "anchor" ? col.anchor(t.set) : col.fact(t.id), sym: false, testID: `match-ghost-${t.id}` }));
    }
    return { g, sp };
  }, [fx]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!fx) return; const t = setTimeout(() => setDoneSeq(fx.seq), 300); return () => clearTimeout(t); }, [fx]);
  const playing = !!fx && doneSeq !== fx.seq;
  const ghosts = playing ? last.g : NONE_T, splashes = playing ? last.sp : NONE_S;

  // 94c (c): a big deal (the opening ~55-70 % of cells) pops in as a diagonal wave, 25 ms apart - never one frame dump
  const born = useMemo(() => {
    const sp = (fx?.events ?? []).filter((e) => e.t === "spawn") as { tile: number; at: number }[], cols = s.cols ?? 5;
    const order = sp.length > 4 ? [...sp].sort((a, b) => (a.at % cols) + Math.floor(a.at / cols) - ((b.at % cols) + Math.floor(b.at / cols)) || a.at - b.at) : sp;
    return new Map(order.map((e, i) => [e.tile, sp.length > 4 ? Math.min(i, 24) * 25 : 0]));
  }, [fx, s.cols]);
  const tiles = useMemo(() => {
    const thawMax = bandFor(s.level).ice?.thaw ?? 1;
    const out = s.board.flatMap((t, i): TileView[] => {
      if (!t) return [];
      const at = cellXY(i, w), r = Math.floor(i / TILE.cols), c = i % TILE.cols, testID = `match-tile-${r}-${c}`;
      if (t.kind === "ice") return [{ ...base, key: `t${t.id}`, kind: "ice", text: "", ...at, thaw: t.thaw, thawMax: s.iceThaw ?? thawMax, born: born.has(t.id), delay: born.get(t.id), testID }];
      const d0 = byId.get(t.set), f = t.kind === "fact" ? fact(t.set, t.fact) : undefined;
      const n = s.facts[t.set]?.length ?? 0, k = t.absorbed?.length ?? 0;
      const text = t.kind === "anchor" ? d0?.anchor.text ?? "" : f?.text ?? "";
      live.current.set(t.id, t.kind === "anchor" ? { title: text, body: `${k} of ${n} facts joined`, set: t.set } : { title: text, body: t.frost ? `Frozen for ${t.frost} more moves` : "", set: t.set, fact: t.fact }); // 98: set/fact name the tile for "Report"
      const hue = t.kind === "anchor" ? col.anchor(t.set) : col.fact(t.id); // anchors their own hue; facts decoration only, never an anchor's (v5.3)
      return [{ ...base, key: `t${t.id}`, kind: t.kind, text, ...at, k, n, frost: t.frost, bump: bumps.current[t.id], born: born.has(t.id), delay: born.get(t.id), testID, hue, sym: false, glow: p.hint && (p.hint.fact === t.id || p.hint.anchor === t.id) ? true : undefined,
        onPeek: peekOf(t.id), onRelease: release, label: t.kind === "anchor" ? `Anchor: ${text}, ${k} of ${n} facts` : t.frost ? `Frozen fact: ${text}` : `Fact: ${text}` }];
    });
    return [...out, ...ghosts];
  }, [s, ghosts, born, w, byId, tint, deep, dark, reduce, lite, col, p.hint]); // eslint-disable-line react-hooks/exhaustive-deps
  const shown = useMemo(() => (lite ? splashes.map((x) => ({ ...x, drops: 0 })) : splashes), [lite, splashes]);

  return <Board w={w} h={boardSize(w)} tiles={tiles} splashes={shown} reduce={reduce} onSwipe={p.onSwipe} setScroll={p.setScroll} scrollRef={p.scrollRef} surface={p.surface} cell={p.cell} skin={p.skin}
    label="Match board. Swipe up, down, left or right to slide every tile." />;
});
