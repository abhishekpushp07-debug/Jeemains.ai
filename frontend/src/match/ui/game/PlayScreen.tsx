// Phase 94b: the Match play screen (setup -> play -> results), behind the 94a gate; the page scroll is switched off while
// a finger is down on the board (REQ-9434). 94c (UI v5): the exam's world (NEET pink / JEE teal), the owner's HUD, the
// frosted board, the status line, the timed round (pauses on pause / help / coach / background) and a 1-ahead swipe queue.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Platform, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, RoundButton } from "@/src/glass/Glass";
import type { Dir } from "@/src/match/engine";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { DEV_ROUTES } from "@/app/design-lab";
import { GlossyCTA } from "@/src/kit/feedback";
import { clampLevel } from "@/src/match/state/levels";
import { TILE } from "@/src/match/tilefit";
import { useMotion } from "@/src/motion/MotionProvider";
import { RUBY } from "@/src/match/ui/palette";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";
import { GameBoard } from "./GameBoard";
import { ColourBook } from "@/src/match/ui/colours";
import { StatusLine } from "./Hud5";
import { HudV5 } from "./HudV5";
import { Coach, COACH_KEY, DECOR_KEY, DecorTip, Hold, LearnedStrip, PauseSheet, Peek, ToastView } from "./Overlays";
import { Results } from "./Results";
import { SubjectTabs } from "./SubjectTabs";
import { useMatchGame } from "./useMatchGame";


export function PlayScreen() {
  return <WorldScreen testID="match-play-screen"><Play /></WorldScreen>;
}

const GAP = 150; // ms between applied swipes; a faster swipe waits (at most 1 queued, a newer one replaces it)

function Play() {
  const p = useLocalSearchParams<{ chapter_ids?: string; level?: string; names?: string; forceTrap?: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const { colors } = useTheme();
  const w = useWorld();
  const { reduceMotion } = useMotion();
  const ids = useMemo(() => (p.chapter_ids ?? "").split(",").filter(Boolean), [p.chapter_ids]);
  const [level, setLvl] = useState(() => clampLevel(Number(p.level ?? 1)));
  const [paused, setPaused] = useState(false);
  const [help, setHelp] = useState(false);
  const [coach, setCoach] = useState(false);
  const m = useMatchGame(ids, level, paused || coach || help);
  const [scroll, setScroll] = useState(true);
  const [peek, setPeek] = useState<number | null>(null);
  const [hold, setHold] = useState<{ title: string; body: string } | null>(null);
  const [decorTip, setDecorTip] = useState(false);
  const [noTrap, setNoTrap] = useState(false);
  const [deal, setDeal] = useState<string[] | null>(null); // v5.1: the subject tabs' filter for the next round
  const forced = useRef(false);
  useEffect(() => { // dev: /match/play?...&forceTrap=1 (the lab's button) forces the trap once the board is up
    if (!__DEV__ || !DEV_ROUTES || p.forceTrap !== "1" || forced.current || m.phase !== "playing") return;
    forced.current = true; setTimeout(() => { if (!m.forceTrap()) setNoTrap(true); }, 1500); // dev: after the pack (the trap search's content) loads
  }, [p.forceTrap, m.phase, m]);
  const book = useRef(new ColourBook()).current;
  const col = useMemo(() => (m.s ? book.update(m.s) : null), [m.s, book]); // v4: anchor hues + fact hint/decor hues
  const names = useMemo(() => { try { return JSON.parse(p.names ?? "{}") as Record<string, string>; } catch { return {}; } }, [p.names]);
  const hold2 = useRef(false); hold2.current = paused || coach || help; // the dev seam respects pause and coach marks, like a swipe
  useEffect(() => { if (!__DEV__) return; if (DEV_ROUTES && Platform.OS === "web") (globalThis as { __matchAuto?: (n: number) => void }).__matchAuto = (n: number) => { if (!hold2.current) m.auto(n); }; }, [m.auto]); // eslint-disable-line react-hooks/exhaustive-deps -- dev tests only
  useEffect(() => { if (!__DEV__) return; if (DEV_ROUTES && Platform.OS === "web") (globalThis as { __matchTimeout?: () => void }).__matchTimeout = m.devTimeout; }, [m.devTimeout]); // dev tests only: a time-out now
  useEffect(() => { void storage.getItem(COACH_KEY, false).then((seen) => { if (!seen) setCoach(true); }); }, []);
  useEffect(() => { // dev tests only: the board's hues, to audit the colour rules
    if (!__DEV__) return; // stripped from production builds
    if (!DEV_ROUTES || Platform.OS !== "web" || !m.s || !col) return;
    const ses = m.s;
    (globalThis as { __matchHues?: () => unknown }).__matchHues = () => ({ hint: col.hint, level: ses.level, tiles: ses.board.map((t) => (t && t.kind !== "ice" ? { kind: t.kind, set: t.set, id: t.id, hue: t.kind === "anchor" ? col.anchor(t.set) : col.fact(t.id, t.set) } : null)) });
  }, [m.s, col]);
  useEffect(() => { // v4: once, the first time a student plays at L21+ (colours become decoration)
    if (level < 21 || m.phase !== "playing" || coach) return;
    void storage.getItem(DECOR_KEY, false).then((seen) => { if (!seen) { setDecorTip(true); void storage.setItem(DECOR_KEY, true); } });
  }, [level, m.phase, coach]);

  const dark = false; // 94c: the world is always light (pink / teal)
  const tint = RUBY, deep = "#7A0A20"; // lives stay ruby (v4); tile hues come from the colour book; the board is deep teal/navy glass
  const boardW = Math.min(width - 2 * TILE.margin, 520); // the content gate's geometry (tilefit: screen - 2 x margin), so every fact fits as gated
  const byId = useMemo(() => m.game.current?.byId ?? new Map(), [m.s]); // eslint-disable-line react-hooks/exhaustive-deps
  const swipeRef = useRef(m.swipe); swipeRef.current = m.swipe;
  const lastAt = useRef(0), pend = useRef<Dir | null>(null), timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const onSwipe = useCallback((d: Dir) => { // "butter": input never blocks - a swipe during a slide is queued (1 ahead)
    if (paused || coach || help) return;
    const now = performance.now(), wait = lastAt.current + GAP - now;
    if (wait <= 0 && !timer.current) { lastAt.current = now; swipeRef.current(d); return; }
    pend.current = d;
    if (!timer.current) timer.current = setTimeout(() => { timer.current = null; const x = pend.current; pend.current = null; if (x) { lastAt.current = performance.now(); swipeRef.current(x); } }, Math.max(0, wait));
  }, [paused, coach, help]);
  useEffect(() => () => { if (timer.current) clearTimeout(timer.current); }, []);
  const anchors = useMemo(() => (m.s?.board ?? []).filter((t) => t?.kind === "anchor").map((t) => `${byId.get(t!.set)?.anchor.text ?? ""}: ${t!.absorbed?.length ?? 0} of ${m.s?.facts[t!.set]?.length ?? 0}`).join(", "), [m.s, byId]);
  const skin = useMemo(() => ({ rim: w.boardRim, glow: w.boardGlow, shade: w.cellShade, light: w.cellLight }), [w]); // stable: the board never re-renders for a clock tick
  const back = () => (router.canGoBack() ? router.back() : router.replace("/match"));
  const quit = async () => { setPaused(false); await m.quit(); back(); };
  const next = () => { const n = m.result?.round?.nextLevel ?? m.result?.levels[0]?.to ?? level; setLvl(n); if (n === level) void m.again(n); };
  const again = () => void m.again(level);
  const title = names[ids[0]] ?? "Match";
  const tabs = <SubjectTabs ids={ids} deal={deal} width={width} onDeal={(d) => { setDeal(d); m.setDeal(d); }} />; // v5.1: the reference's tab row

  return (
    <>
      <ScrollView scrollEnabled={scroll} showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-play-back" accessibilityLabel="Back to chapters" icon="chevronLeft" size={40} onPress={m.phase === "playing" ? () => setPaused(true) : back} />
          <View style={{ flex: 1 }}>
            <T variant="headline" numberOfLines={1} accessibilityRole="header" style={{ color: w.ink, fontFamily: fonts.bold }}>{title}</T>
          </View>
          {m.practice ? <View testID="match-practice-badge" style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}><T variant="caption" style={{ color: colors.text }}>Practice · not scored</T></View> : null}
          {__DEV__ && DEV_ROUTES && m.phase === "playing" ? <PressScale testID="match-dev-force-trap" accessibilityRole="button" accessibilityLabel="Dev: force a trap" onPress={() => { if (!m.forceTrap()) setNoTrap(true); }} style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
            <T variant="caption" style={{ color: colors.text }}>{noTrap ? "No trap in this pack" : "Force trap"}</T>
          </PressScale> : null}
          {m.phase === "playing" ? <PressScale testID="match-pause" accessibilityRole="button" accessibilityLabel="Pause" onPress={() => setPaused(true)} style={[styles.pause, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
            <View style={[styles.bar, { backgroundColor: colors.text }]} /><View style={[styles.bar, { backgroundColor: colors.text }]} />
          </PressScale> : null}
        </View>
        {m.single ? <T testID="match-single-note" variant="caption" tone="secondary">{`Mixing chapters is coming soon, so this game plays ${title} only.`}</T> : null}
        {m.phase === "loading" || (m.phase === "finishing" && !m.result) ? <ActivityIndicator testID="match-loading" color={colors.text} style={{ marginTop: 60 }} /> : null}
        {m.phase === "error" ? <GlassCard radius={22} style={styles.err}><T testID="match-error" variant="callout">{m.err}</T><GlossyCTA testID="match-retry" label="Try again" onPress={() => void m.again(level)} /></GlassCard> : null}
        {m.s && col && m.phase !== "results" && m.phase !== "error" ? <View testID="match-play-block" style={styles.play}>
          {tabs}
          <HudV5 s={m.s} r={m.round} width={width} reduce={reduceMotion} anchors={anchors} onHint={() => void m.hint()} onUndo={() => void m.undo()} onHelp={() => setHelp(true)} />
          {decorTip ? <DecorTip onDone={() => setDecorTip(false)} /> : null}
          <View style={[styles.boardCard, { width: boardW }]}>
            <GameBoard s={m.s} fx={m.fx} col={col} byId={byId} w={boardW} reduce={reduceMotion} dark={dark} tint={tint} deep={deep} onSwipe={onSwipe} setScroll={setScroll} onHold={setHold}
              surface={w.board} cell={w.cell} hint={m.round.hint} skin={skin} />
          </View>
          <StatusLine st={m.round.status} level={m.s.level} reduce={reduceMotion} />
          <LearnedStrip items={m.learned} onOpen={setPeek} />
        </View> : null}
        {m.phase === "results" && m.result ? tabs : null}
        {m.phase === "results" && m.result ? <Results r={m.result} byId={byId} learned={m.learned} names={names} onOpen={setPeek} onNext={next} onAgain={again} onSetup={back} reduce={reduceMotion} /> : null}
      </ScrollView>
      {m.toast ? <ToastView t={m.toast} bottom={insets.bottom + 16} /> : null}
      {hold ? <Hold t={hold} /> : null}
      {peek !== null && m.learned[peek] ? <Peek l={m.learned[peek]} chapter={ids[0] ?? ""} onClose={() => setPeek(null)} /> : null}
      {paused ? <PauseSheet onResume={() => setPaused(false)} onQuit={() => void quit()} /> : null}
      {coach && m.phase === "playing" ? <Coach onDone={() => setCoach(false)} /> : null}
      {help ? <Coach onDone={() => setHelp(false)} /> : null}
    </>
  );
}

const styles = StyleSheet.create({
  body: { gap: 12, paddingHorizontal: 12, width: "100%", maxWidth: 640, alignSelf: "center", flexGrow: 1 },
  play: { flexGrow: 1, justifyContent: "center", gap: 12 }, // 94c (b): the HUD + board block sits centred in the height left on tall phones
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  badge: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 10, minHeight: 28, justifyContent: "center" },
  boardCard: { alignSelf: "center" }, // wider than the padded column: centred edge to edge
  err: { padding: 18, gap: 12 },
  pause: { width: 40, height: 40, borderRadius: 20, borderWidth: 1, flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center" },
  bar: { width: 3.5, height: 14, borderRadius: 2 },
});
