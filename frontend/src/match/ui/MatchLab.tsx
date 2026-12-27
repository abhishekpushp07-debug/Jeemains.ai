// Phase 90 (REQ-9026..9037): the Match lab (preview only, /match-lab behind EXPO_PUBLIC_DEV_ROUTES=1). Chapter, level and
// seed controls, a debug overlay (tile levels + trap marks), the board, a HUD, a non-blocking learned toast (~1.6 s, tap to
// dismiss), a long-press peek, a learned panel and the results panel. The page scrolls; swipes that start on the board are moves.
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useRouter } from "expo-router";

import { useMotion } from "@/src/motion/MotionProvider";
import { fonts, storyRing, useTheme } from "@/src/theme";
import { bandFor, forceStuck, move, newGame, summary, type Dir, type Event, type Session, type SetDef } from "../engine";
import { TILE } from "../tilefit";
import { Board, cellXY, type Splash } from "./Board";
import { DropTile, type TileView } from "./Tile";
import { VT } from "./game/Overlays";

const CHAPTERS = [
  { id: "jee-phy-11-laws-of-motion", label: "Laws of Motion", subject: "Physics" },
  { id: "jee-chem-11-chemical-bonding-and-molecular-structure", label: "Chemical Bonding", subject: "Chemistry" },
];
type Toast = { key: number; kind: "learned" | "trap" | "rescue"; title: string; lines: string[] };

type Pal = ReturnType<typeof useTheme>["colors"];
function Chip({ on, label, onPress, testID, tint, c }: { on: boolean; label: string; onPress: () => void; testID: string; tint: string; c: Pal }) {
  return (
    <Pressable testID={testID} onPress={onPress} style={[styles.chip, { borderColor: on ? tint : c.surfaceTertiary, backgroundColor: on ? c.surfaceTertiary : "transparent" }]}>
      <Text style={[styles.chipT, { color: c.onSurface }]}>{label}</Text>
    </Pressable>
  );
}

/** root 21 Dec: the UI never renders an empty "why" - anchor.why, else the API's learned_line (peek falls back to the facts). */
const whyOf = (d?: SetDef) => (d?.anchor.why || d?.learned_line || "").trim();

/** 94c (a): the vector-arrow cases as real tiles and plain-text chips ("Impulse (I⃗)" must never read "(Ĩ)"). */
const VEC_CASES = ["Impulse (I⃗)", "F⃗AB = −F⃗BA", "a⃗(frame) = 0", "P⃗(total) = const"];
function VecProof({ w }: { w: number }) {
  const { colors: c } = useTheme();
  return <View testID="match-vec-proof" style={{ paddingHorizontal: 12, gap: 8, marginBottom: 12 }}>
    <View style={{ flexDirection: "row", gap: 6, height: w }}>{VEC_CASES.map((t, i) => <View key={t} style={{ width: w, height: w }}>
      <DropTile key={t} kind={i % 2 ? "fact" : "anchor"} text={t} x={0} y={0} w={w} h={w} tint="" deep="" k={1} n={2} reduce onPeek={() => {}} testID={`match-vec-tile-${i}`} hue={i + 1} sym />
    </View>)}</View>
    <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 10 }}>{VEC_CASES.map((t, i) => <VT key={t} testID={`match-vec-chip-${i}`} text={t} size={14} color={c.text} />)}</View>
  </View>;
}

export function MatchLab() {
  const th = useTheme(), c = th.colors, dk = th.scheme === "dark";
  const insets = useSafeAreaInsets();
  const { reduceMotion } = useMotion();
  const { width } = useWindowDimensions();
  const boardW = Math.min(width, 480) - 2 * TILE.margin;
  const boardH = boardW; // v4.2: square cells
  const [chapter, setChapter] = useState(CHAPTERS[0]);
  const router = useRouter();
  const [level, setLevel] = useState(10);
  const [seed, setSeed] = useState("1");
  const [debug, setDebug] = useState(true);
  const [sets, setSets] = useState<SetDef[] | null>(null);
  const [err, setErr] = useState("");
  const [s, setS] = useState<Session | null>(null);
  const [ghosts, setGhosts] = useState<Record<string, TileView>>({});
  const [splashes, setSplashes] = useState<Splash[]>([]);
  const [bumps, setBumps] = useState<Record<number, number>>({});
  const [born, setBorn] = useState<Set<number>>(new Set());
  const [toast, setToast] = useState<Toast | null>(null);
  const [peek, setPeek] = useState<{ title: string; body: string } | null>(null);
  const [learned, setLearned] = useState<Toast[]>([]);
  const [scroll, setScroll] = useState(true);
  const toastTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const keySeq = useRef(0);
  const nextKey = () => ++keySeq.current; // unique React keys for toasts / learned rows (Date.now() collided within one move)
  const tint = storyRing.tint[chapter.subject], deep = storyRing.iconLight[chapter.subject];

  useEffect(() => {
    setSets(null); setErr(""); setS(null);
    fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/match/v1/pilot/sets?chapter=${chapter.id}`)
      .then((r) => r.json()).then((j) => setSets(j.sets ?? [])).catch(() => setErr("Couldn't load the pilot sets."));
  }, [chapter]);

  const byId = useMemo(() => new Map((sets ?? []).map((x) => [x.set_id, x])), [sets]);
  const factOf = useCallback((set: string, f?: string) => byId.get(set)?.fact_pool.find((x) => x.fact_id === f), [byId]);

  const start = useCallback(() => {
    if (!sets) return;
    const g = newGame(sets, { level, seed: Number(seed) || 1 });
    setS(g.session); setGhosts({}); setSplashes([]); setLearned([]); setToast(null);
    setBorn(new Set(g.events.filter((e) => e.t === "spawn").map((e) => (e as { tile: number }).tile)));
  }, [sets, level, seed]);
  useEffect(() => { if (sets?.length) start(); }, [sets]); // eslint-disable-line react-hooks/exhaustive-deps

  /** Lab-only PERF STRESS (not a valid game): a real session whose empty cells are filled with fact beads of the anchors on board,
   *  so every swipe animates a full 25-tile board (slides, bumps, merges, rescues). Never reachable outside the dev lab. */
  const stress = useCallback(() => {
    if (!sets) return;
    const g = newGame(sets, { level, seed: Number(seed) || 1 });
    const ses = { ...g.session, board: [...g.session.board] };
    const anchors = ses.board.filter((t) => t?.kind === "anchor");
    let id = ses.nextId, k = 0;
    ses.board = ses.board.map((t) => {
      if (t || !anchors.length) return t;
      const a = anchors[k % anchors.length]!, need = ses.facts[a.set] ?? [];
      k += 1;
      return need.length ? { id: id++, kind: "fact" as const, set: a.set, fact: need[k % need.length] } : null;
    });
    ses.nextId = id;
    setS(ses); setGhosts({}); setSplashes([]); setLearned([]); setToast(null); setBorn(new Set());
  }, [sets, level, seed]);

  const show = useCallback((t: Toast) => {
    setToast(t);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), t.kind === "trap" ? 2200 : t.kind === "rescue" ? 1500 : 1600);
  }, []);

  const apply = useCallback((r: { session: Session; events: Event[] }) => {
    if (!s || !sets || r.events[0]?.t === "noop") return;
    const g: Record<string, TileView> = {}, sp: Splash[] = [], nb: Record<number, number> = { ...bumps };
    for (const e of r.events as Event[]) {
      if (e.t === "merge") {
        const from = cellXY(e.from, boardW), to = cellXY(e.at, boardW);
        const f = factOf(e.set, e.factId);
        g[`t${e.fact}`] = { key: `t${e.fact}`, kind: "fact", text: f?.text ?? "", ...from, ghost: { x: to.x, y: to.y }, tint, deep, reduce: reduceMotion, onPeek: () => {}, testID: `match-ghost-${e.fact}` };
      } else if (e.t === "complete") {
        const at = cellXY(e.at, boardW), d0 = byId.get(e.set);
        g[`t${e.anchor}`] = { key: `t${e.anchor}`, kind: "anchor", text: d0?.anchor.text ?? "", ...at, gone: true, k: e.facts, n: e.facts, tint, deep, reduce: reduceMotion, onPeek: () => {}, testID: `match-ghost-${e.anchor}` };
        sp.push({ key: `sp${e.anchor}-${r.session.moves}`, x: at.x + at.w / 2, y: at.y + at.h / 2, size: at.w * 1.2, tint });
        const t: Toast = { key: nextKey(), kind: "learned", title: `${d0?.anchor.text ?? ""}${e.combo > 1 ? `  ·  combo ×${e.combo}` : ""}  +${e.points}`,
          lines: [...(r.session.facts[e.set] ?? []).map((fid) => `• ${factOf(e.set, fid)?.text ?? ""}`), ...(whyOf(d0) ? [whyOf(d0)] : [])] };
        show(t); setLearned((l) => [t, ...l]);
      } else if (e.t === "bump") nb[e.tile] = (nb[e.tile] ?? 0) + 1;
      else if (e.t === "melt") g[`t${e.tile}`] = { key: `t${e.tile}`, kind: "ice", text: "", ...cellXY(e.at, boardW), gone: true, thaw: 0, thawMax: 1, tint, deep, reduce: reduceMotion, onPeek: () => {}, testID: `match-ghost-${e.tile}` };
      else if (e.t === "rescue") { // REQ-9035a: evaporate the cleared tiles, flash their correct pairings (non-blocking)
        e.tiles.forEach((t, j) => {
          const at = cellXY(e.cells[j] ?? 0, boardW), d0 = byId.get(t.set), f = t.kind === "fact" ? factOf(t.set, t.fact) : undefined;
          g[`t${t.id}`] = { key: `t${t.id}`, kind: t.kind, text: t.kind === "anchor" ? d0?.anchor.text ?? "" : t.kind === "ice" ? "" : f?.text ?? "", ...at, gone: true, tint, deep, reduce: reduceMotion, onPeek: () => {}, testID: `match-ghost-${t.id}` };
        });
        show({ key: nextKey(), kind: "rescue", title: `Board stuck · −1 life (${e.lives} left)`, lines: e.sets.map((id) => `${byId.get(id)?.anchor.text ?? id} ← ${(r.session.facts[id] ?? []).map((fid) => factOf(id, fid)?.text ?? "").join(" · ")}`) });
      } else if (e.t === "trap") {
        const f = factOf(e.set, e.factId);
        show({ key: nextKey(), kind: "trap", title: `Trap: "${f?.text ?? ""}" isn't for ${byId.get(e.trapSet)?.anchor.text ?? ""}  ${e.points}`, lines: [e.correction, `It belongs to ${byId.get(e.set)?.anchor.text ?? ""}.`] });
      }
    }
    setBorn(new Set(r.events.filter((e) => e.t === "spawn").map((e) => (e as { tile: number }).tile)));
    setBumps(nb); setGhosts(g); setSplashes((o) => [...o.slice(-3), ...sp]); setS(r.session);
    setTimeout(() => setGhosts((o) => { const n = { ...o }; Object.keys(g).forEach((k) => delete n[k]); return n; }), 280);
  }, [s, sets, bumps, boardW, factOf, byId, tint, deep, reduceMotion, show]);
  const onSwipe = useCallback((d: Dir) => { if (s && sets && !s.over) apply(move(s, d, sets)); }, [s, sets, apply]);
  // LAB ONLY (root 20 Dec #3): fill with legal spawns, then the real stuck branch: -1 life + evaporation, or game over at 0
  const onForceStuck = useCallback(() => { if (s && sets && !s.over) apply(forceStuck(s, sets)); }, [s, sets, apply]);

  const auto = useCallback(() => { // lab debug: 40 seeded engine moves at once (no animation) - to reach rescues / results fast
    if (!s || !sets) return;
    let cur = s, x = Math.floor(Math.random() * 4294967296); // UI-only randomness (the engine stays seeded); a fixed seed here can 2-cycle
    const ds: Dir[] = ["up", "left", "down", "right"];
    for (let i = 0; i < 40 && !cur.over; i++) {
      x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
      for (let k = 0; k < 4; k++) { const r = move(cur, ds[((x >>> 30) + k) % 4], sets); if (r.events[0]?.t !== "noop") { cur = r.session; break; } } // a no-op tries the next direction
    }
    setGhosts({}); setSplashes([]); setBorn(new Set()); setS(cur);
    setLearned((l) => [...cur.completed.slice(s.completed.length).reverse().map((cpl, i) => ({ key: nextKey(), kind: "learned" as const,
      title: `${byId.get(cpl.set)?.anchor.text ?? ""}  +${cpl.points}`, lines: [...(cur.facts[cpl.set] ?? []).map((fid) => `• ${factOf(cpl.set, fid)?.text ?? ""}`), ...(whyOf(byId.get(cpl.set)) ? [whyOf(byId.get(cpl.set))] : [])] })), ...l]);
  }, [s, sets, byId, factOf]);

  const tiles: TileView[] = useMemo(() => {
    if (!s) return [];
    const live = s.board.flatMap((t, i): TileView[] => {
      if (!t) return [];
      if (t.kind === "ice") { const p = cellXY(i, boardW); return [{ key: `t${t.id}`, kind: "ice", text: "", ...p, tint, deep, thaw: t.thaw, thawMax: bandFor(s.level).ice?.thaw ?? t.thaw, born: born.has(t.id), reduce: reduceMotion, onPeek: () => {}, testID: `match-tile-${t.id}` }]; }
      const p = cellXY(i, boardW), d0 = byId.get(t.set), f = t.kind === "fact" ? factOf(t.set, t.fact) : undefined;
      const lv = t.kind === "anchor" ? d0?.level : f?.level;
      return [{ key: `t${t.id}`, kind: t.kind, text: t.kind === "anchor" ? d0?.anchor.text ?? "" : f?.text ?? "", ...p, tint, deep,
        k: t.absorbed?.length, n: s.facts[t.set]?.length, frost: t.frost, dark: dk, bump: bumps[t.id], born: born.has(t.id), reduce: reduceMotion,
        debug: debug ? `L${lv}${f?.trap && s.level >= 30 ? " T" : ""}` : undefined, testID: `match-tile-${t.id}`,
        onPeek: () => setPeek(t.kind === "anchor" ? { title: d0?.anchor.text ?? "", body: whyOf(d0) || (d0 ? (s.facts[d0.set_id] ?? []).map((fid) => `• ${factOf(d0.set_id, fid)?.text ?? ""}`).join("\n") : "") } : { title: f?.text ?? "", body: `${f?.peek || f?.text || ""}${f?.trap && s.level >= 30 ? `\nLook-alike: ${byId.get(f.trap.anchor_set_id)?.anchor.text}` : ""}` }) }];
    });
    return [...live, ...Object.values(ghosts)];
  }, [s, ghosts, boardW, byId, factOf, tint, deep, bumps, born, reduceMotion, debug, dk]);

  const sum = s?.over && sets ? summary(s, sets) : null;
  const ink = c.onSurface, sub = c.onSurfaceSecondary;
  return (
    <View testID="match-lab" style={[styles.root, { backgroundColor: c.surface }]}>
      <ScrollView scrollEnabled={scroll} contentContainerStyle={{ paddingTop: insets.top + 12, paddingBottom: insets.bottom + 120 }}>
        <VecProof w={cellXY(0, boardW).w} />
        <View style={styles.pad}>
          <Text style={[styles.h1, { color: ink }]}>Match lab</Text>
          <Text style={[styles.note, { color: sub }]}>Slide a fact into its formula. Fill a formula to clear it. Long-press any tile to read it in full.</Text>
          {__DEV__ ? <Pressable testID="match-dev-force-trap" accessibilityRole="button" onPress={() => router.push(`/match/play?chapter_ids=${chapter.id}&level=60&forceTrap=1`)} style={[styles.devBtn, { borderColor: sub }]}>
            <Text style={[styles.note, { color: ink }]}>Force trap (opens the play screen on a seeded trap)</Text>
          </Pressable> : null}
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
            {CHAPTERS.map((ch) => <Chip tint={tint} c={c} key={ch.id} testID={`match-chapter-${ch.subject.toLowerCase()}`} on={ch.id === chapter.id} label={ch.label} onPress={() => setChapter(ch)} />)}
          </ScrollView>
          <View style={styles.row}>
            <Text style={[styles.lbl, { color: ink }]} testID="match-level-value">Level {level}</Text>
            {[-10, -1, 1, 10].map((d) => <Chip tint={tint} c={c} key={d} testID={`match-level-${d > 0 ? "up" : "down"}-${Math.abs(d)}`} on={false} label={d > 0 ? `+${d}` : `${d}`} onPress={() => setLevel((l) => Math.max(1, Math.min(100, l + d)))} />)}
          </View>
          <View style={styles.row}>
            <Text style={[styles.lbl, { color: ink }]}>Seed</Text>
            <TextInput allowFontScaling={false} testID="match-seed-input" value={seed} onChangeText={setSeed} keyboardType="number-pad" style={[styles.seed, { color: ink, borderColor: c.surfaceTertiary }]} />
            <Chip tint={tint} c={c} testID="match-debug-toggle" on={debug} label="Debug" onPress={() => setDebug((v) => !v)} />
            <Chip tint={tint} c={c} testID="match-start-button" on label="Start" onPress={start} />
            {debug ? <Chip tint={tint} c={c} testID="match-auto-button" on={false} label="Auto ×40" onPress={auto} /> : null}
          </View>
          {debug ? (
            <View style={styles.row}>
              <Text style={[styles.lbl, { color: ink }]}>Perf</Text>
              <Chip tint={tint} c={c} testID="match-stress-button" on={false} label="Stress 25 (perf only)" onPress={stress} />
              <Chip tint={tint} c={c} testID="match-force-stuck-button" on={false} label="Force stuck" onPress={onForceStuck} />
            </View>
          ) : null}
          <View testID="match-hud" style={styles.hud}>
            <View style={styles.hudCell}><View testID="match-hud-lives" style={styles.lives}>{Array.from({ length: 5 }, (_, i) => <View key={i} style={[styles.life, { backgroundColor: i < (s?.lives ?? 5) ? tint : "transparent", borderColor: tint }]} />)}</View><Text style={[styles.hudK, { color: sub }]}>Lives</Text></View>
            {[["Score", s?.score ?? 0, "match-hud-score"], ["Level", s?.level ?? level, "match-hud-level"], ["Moves", s?.moves ?? 0, "match-hud-moves"], ["Cleared", s?.completed.length ?? 0, "match-hud-completed"]].map(([k, v, id]) => (
              <View key={String(k)} style={styles.hudCell}><Text style={[styles.hudV, { color: ink }]} testID={String(id)}>{String(v)}</Text><Text style={[styles.hudK, { color: sub }]}>{String(k)}</Text></View>
            ))}
          </View>
          {s && debug ? <Text testID="match-debug-window" style={[styles.note, { color: sub }]}>{`window [${s.window.lo}, ${s.window.hi}] floor ${s.window.floor} · anchors ≤ ${s.cap}${s.ceiling ? ` · content ceiling L${s.ceiling} (pressure L${s.level})` : ""}${s.iceThaw ? ` · ice thaw ${s.iceThaw}` : ""}${s.window.widened ? ` · ${s.window.note}` : ""}`}</Text> : null}
        </View>
        {!sets && !err ? <ActivityIndicator testID="match-loading" style={{ marginTop: 40 }} color={tint} /> : null}
        {err ? <Text testID="match-error" style={[styles.note, styles.pad, { color: ink }]}>{err}</Text> : null}
        {s ? <Board w={boardW} h={boardH} tiles={tiles} splashes={splashes} reduce={reduceMotion} onSwipe={onSwipe} setScroll={setScroll} surface={c.surfaceSecondary} /> : null}
        {sum ? (
          <View testID="match-results" style={[styles.panel, { borderColor: tint }]}>
            <Text style={[styles.h2, { color: ink }]}>{s?.over === "full" ? "Out of lives" : "All cleared"} · {sum.score} points · lives used {sum.livesUsed}/5</Text>
            {sum.completed.map((x) => <Text key={x.set} style={[styles.li, { color: ink }]}>✓ {x.anchor}: {x.facts.join(" · ")}</Text>)}
            {sum.unfinished.map((x) => <Text key={x.set} style={[styles.li, { color: sub }]}>○ {x.anchor}: missing {x.missing.join(" · ")}</Text>)}
            {sum.traps.map((x, i) => <Text key={i} style={[styles.li, { color: sub }]}>✗ {x.fact} → not {x.hit}. {x.correction}</Text>)}
            <Chip tint={tint} c={c} testID="match-play-again" on label="Play again" onPress={() => { setSeed(String((Number(seed) || 1) + 1)); setTimeout(start, 0); }} />
          </View>
        ) : null}
        {learned.length ? (
          <View testID="match-learned-panel" style={[styles.panel, { borderColor: c.surfaceTertiary }]}>
            <Text style={[styles.h2, { color: ink }]}>Learned</Text>
            {learned.map((t) => <View key={t.key} style={styles.lp}><Text style={[styles.li, { color: ink, fontFamily: fonts.semibold }]}>{t.title}</Text>{t.lines.map((l, i) => <Text key={i} style={[styles.li, { color: sub }]}>{l}</Text>)}</View>)}
          </View>
        ) : null}
      </ScrollView>
      {toast ? (
        <Pressable testID={`match-toast-${toast.kind}`} onPress={() => setToast(null)} style={[styles.toast, { bottom: insets.bottom + 16, backgroundColor: c.surfaceInverse, borderColor: toast.kind === "trap" ? "#7FD1FF" : tint }]}>
          <Text style={[styles.tt, { color: c.onSurfaceInverse }]}>{toast.kind === "learned" ? "Learned · " : ""}{toast.title}</Text>
          {toast.lines.map((l, i) => <Text key={i} style={[styles.tl, { color: c.onSurfaceInverse }]}>{l}</Text>)}
        </Pressable>
      ) : null}
      {peek ? (
        <Pressable testID="match-peek" onPress={() => setPeek(null)} style={[StyleSheet.absoluteFill, styles.peekBack]}>
          <View style={[styles.peekCard, { backgroundColor: c.surfaceInverse }]}>
            <Text style={[styles.h2, { color: c.onSurfaceInverse }]}>{peek.title}</Text>
            <Text style={[styles.li, { color: c.onSurfaceInverse }]}>{peek.body}</Text>
          </View>
        </Pressable>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  devBtn: { borderWidth: 1, borderRadius: 12, paddingHorizontal: 12, minHeight: 44, justifyContent: "center", marginBottom: 8 },
  root: { flex: 1 },
  pad: { paddingHorizontal: 16 },
  h1: { fontFamily: fonts.bold, fontSize: 24 },
  h2: { fontFamily: fonts.bold, fontSize: 16, marginBottom: 6 },
  note: { fontFamily: fonts.regular, fontSize: 13, lineHeight: 18, marginTop: 4 },
  row: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 10 },
  chip: { height: 36, paddingHorizontal: 12, borderRadius: 18, borderWidth: 1, justifyContent: "center", flexShrink: 0 },
  chipT: { fontFamily: fonts.semibold, fontSize: 13 },
  lbl: { fontFamily: fonts.semibold, fontSize: 14, minWidth: 70 },
  seed: { width: 70, height: 36, borderWidth: 1, borderRadius: 10, paddingHorizontal: 10, fontFamily: fonts.semibold },
  hud: { flexDirection: "row", marginTop: 14, marginBottom: 8 },
  hudCell: { flex: 1, alignItems: "center" },
  lives: { flexDirection: "row", gap: 3, height: 24, alignItems: "center" },
  life: { width: 8, height: 11, borderRadius: 5, borderTopLeftRadius: 1, borderWidth: 1, transform: [{ rotate: "45deg" }] },
  hudV: { fontFamily: fonts.bold, fontSize: 20 },
  hudK: { fontFamily: fonts.regular, fontSize: 11 },
  panel: { marginHorizontal: 16, marginTop: 16, padding: 14, borderRadius: 16, borderWidth: 1 },
  li: { fontFamily: fonts.regular, fontSize: 13, lineHeight: 19 },
  lp: { marginBottom: 8 },
  toast: { position: "absolute", left: 16, right: 16, padding: 12, borderRadius: 16, borderWidth: 1.5 },
  tt: { fontFamily: fonts.bold, fontSize: 14, marginBottom: 2 },
  tl: { fontFamily: fonts.regular, fontSize: 12.5, lineHeight: 17 },
  peekBack: { backgroundColor: "rgba(0,0,0,0.45)", justifyContent: "center", padding: 24 },
  peekCard: { borderRadius: 18, padding: 18 },
});
