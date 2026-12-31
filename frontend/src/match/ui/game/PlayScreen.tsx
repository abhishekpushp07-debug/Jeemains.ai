// Phase 94b: the Match play screen (setup -> play -> results), behind the 94a gate; the page scroll is switched off while
// a finger is down on the board (REQ-9434). 94c (UI v5): the exam's world (NEET pink / JEE teal), the owner's HUD, the
// frosted board, the status line, the timed round (pauses on pause / help / coach / background) and a 1-ahead swipe queue.
import { useRoundActive } from "@/src/trial/trial";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Platform, ScrollView as RNScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { ScrollView as GHScrollView } from "react-native-gesture-handler";
// Phase 137: on native the page scrolls through gesture-handler's ScrollView so the board's pan can block it (web: unchanged)
const ScrollView = Platform.OS === "web" ? RNScrollView : GHScrollView;
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, RoundButton } from "@/src/glass/Glass";
import type { Dir } from "@/src/match/engine";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { DEV_ROUTES } from "@/app/design-lab";
import { PREVIEW_DEV } from "@/src/devRoutes";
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
import { CardChooser, Coach, COACH_KEY, DECOR_KEY, DecorTip, Hold, LearnedStrip, PauseSheet, Peek, ToastView } from "./Overlays";
import { cardsOf, type CardRef, resolveCards } from "@/src/match/state/cards";
import { loadResume } from "@/src/match/state/resume";
import { Results } from "./Results";
import { SubjectTabs } from "./SubjectTabs";
import { useMatchGame } from "./useMatchGame";
import { useAccount } from "@/src/account/AccountProvider";
import { chapterOnly, chapterRoute, srcIdsOf, useRowKit } from "./rowKit";
import { LearnedCard, Nudge, NUDGE_IDLE_MS, nudgeDir, ReportSheet, type ReportTile } from "./Learning";
import type { HoldT } from "./GameBoard";


export function PlayScreen() {
  const { resume } = useLocalSearchParams<{ resume?: string }>();
  const router = useRouter();
  const [ok, setOk] = useState(resume === "1");
  useEffect(() => { // REQ-9508: a reload / relaunch on this page never overwrites a saved round: setup offers Resume / Abandon first
    if (ok) return;
    let live = true;
    void loadResume().then((sv) => { if (!live) return; if (sv) router.replace("/match"); else setOk(true); });
    return () => { live = false; };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps -- once, on open
  return <WorldScreen testID="match-play-screen">{ok ? <Play /> : null}</WorldScreen>;
}

const GAP = 150; // ms between applied swipes; a faster swipe waits (at most 1 queued, a newer one replaces it)

function Play() {
  const p = useLocalSearchParams<{ chapter_ids?: string; level?: string; names?: string; forceTrap?: string; resume?: string; revise?: string; replay?: string; autosolve?: string }>();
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
  const m = useMatchGame(ids, level, paused || coach || help, p.resume === "1", undefined, p.revise === "1", p.replay || undefined);
  useRoundActive(m.phase === "playing" || m.phase === "finishing"); // 120b (REQ-12023): the trial gate waits for the results
  const [scroll, setScroll] = useState(true);
  const scrollRef = useRef(null);
  const [peek, setPeek] = useState<number | null>(null);
  const [hold, setHold] = useState<HoldT | null>(null);
  const [decorTip, setDecorTip] = useState(false);
  const [noTrap, setNoTrap] = useState(false);
  const [deal, setDeal] = useState<string[] | null>(null); // v5.1: the subject tabs' filter for the next round
  const forced = useRef(false);
  useEffect(() => { // dev: /match/play?...&forceTrap=1 (the lab's button) forces the trap once the board is up
    if (!__DEV__ || !DEV_ROUTES || p.forceTrap !== "1" || forced.current || m.phase !== "playing") return;
    forced.current = true; setTimeout(() => { if (!m.forceTrap()) setNoTrap(true); }, 1500); // dev: after the pack (the trap search's content) loads
  }, [p.forceTrap, m.phase, m]);
  const solved = useRef(false);
  useEffect(() => { // preview dev (iteration_149): /match/play?...&autosolve=1 solves the round once the board is up
    if (!PREVIEW_DEV || p.autosolve !== "1" || solved.current || m.phase !== "playing") return;
    solved.current = true; setTimeout(m.solve, 1200);
  }, [p.autosolve, m.phase, m]);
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
    (globalThis as { __matchHues?: () => unknown }).__matchHues = () => ({ level: ses.level, tiles: ses.board.map((t) => (t && t.kind !== "ice" ? { kind: t.kind, set: t.set, id: t.id, hue: t.kind === "anchor" ? col.anchor(t.set) : col.fact(t.id) } : null)) });
  }, [m.s, col]);
  useEffect(() => { // v5.3: once, on the first ever round (after the coach cards): colours never hint
    if (m.phase !== "playing" || coach) return;
    void storage.getItem(DECOR_KEY, false).then((seen) => { if (!seen) { setDecorTip(true); void storage.setItem(DECOR_KEY, true); } });
  }, [m.phase, coach]);

  const dark = false; // 94c: the world is always light (pink / teal)
  const tint = RUBY, deep = "#7A0A20"; // lives stay ruby (v4); tile hues come from the colour book; the board is deep teal/navy glass
  const boardW = Math.min(width - 2 * TILE.margin, 520); // the content gate's geometry (tilefit: screen - 2 x margin), so every fact fits as gated
  const byId = useMemo(() => m.game.current?.byId ?? new Map(), [m.s]); // eslint-disable-line react-hooks/exhaustive-deps
  const swipeRef = useRef(m.swipe); swipeRef.current = m.swipe;
  const lastAt = useRef(0), pend = useRef<Dir | null>(null), timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const onSwipe = useCallback((d: Dir) => { // "butter": input never blocks - a swipe during a slide is queued (1 ahead)
    if (paused || coach || help) return;
    if (__DEV__ && DEV_ROUTES && Platform.OS === "web") { const g = globalThis as { __matchSwipes?: number }; g.__matchSwipes = (g.__matchSwipes ?? 0) + 1; } // dev tests only: gestures the board recognised (98b Q-9803)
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
  const next = () => { if (m.result?.checking) return; const n = m.result?.round?.nextLevel ?? m.result?.levels[0]?.to ?? level; setLvl(n); if (n === level) void m.again(n); };
  const again = () => { if (!m.result?.checking) void m.again(level); }; // P113: wait for the server's answer (a few hundred ms)
  const title = names[ids[0]] ?? "Match";
  // REQ-9507: "Open card": the learned sets' source cards resolved with one batched call per results screen
  const [cardsN, setCardsN] = useState(0);
  const [chooser, setChooser] = useState<CardRef[] | null>(null);
  const srcIds = (set: string) => srcIdsOf(byId, set);
  useEffect(() => { // 98b: learned + not finished + traps (the set each trapped fact belongs to), one batch
    if (m.phase !== "results" || !m.result || m.result.checking) return; // P113: once, on the server's answer
    let live = true;
    const sets = [...m.learned.map((l) => l.set), ...m.result.summary.unfinished.map((u) => u.set), ...m.result.traps.map((t) => t.set)];
    void resolveCards([...m.learned.flatMap((l) => l.cards), ...sets.flatMap(srcIds)]).then(() => { if (live) setCardsN((n) => n + 1); });
    return () => { live = false; };
  }, [m.phase, m.result]); // eslint-disable-line react-hooks/exhaustive-deps -- once per results screen
  const qChapter = (set: string) => chapterOnly(byId, set); // a question-sourced set (mq-…): its chapter's Stories, no card
  const isChapter = (i: number) => !!(m.learned[i] && qChapter(m.learned[i].set));
  const hasCard = (i: number) => isChapter(i) || (cardsN > 0 && cardsOf(m.learned[i]?.cards ?? []).length > 0);
  const openChapter = (id: string) => { setChooser(null); setPeek(null); router.push(chapterRoute(id) as never); }; // back returns here
  const go = (c: CardRef) => { setChooser(null); setPeek(null); router.push({ pathname: c.route.pathname, params: c.route.params } as never); }; // back returns here
  const openCard = (i: number) => { const ch = m.learned[i] && qChapter(m.learned[i].set); if (ch) { openChapter(ch); return; } const cs = cardsOf(m.learned[i]?.cards ?? []); if (!cs.length) return; if (cs.length <= 3 && cs.length > 1) setChooser(cs); else go(cs[0]); };
  // 98b (REQ-9809..9811): results row kit: the source cards, the Important star (Wit Cards marks, fav_cards), open, report
  const { token, guestId } = useAccount(), who = useMemo(() => ({ token, guestId }), [token, guestId]);
  // 98b (REQ-9814): Report from the Hold view. During a timed round it is QUEUED, never a sheet: the round is not paused
  // or covered; the sheet opens on the results screen ("Report saved — we'll ask you after the round").
  const [report, setReport] = useState<ReportTile | null>(null), [rq, setRq] = useState<ReportTile[]>([]);
  const kit = useRowKit(byId, cardsN, (cs) => { if (cs.length > 1 && cs.length <= 3) setChooser(cs); else go(cs[0]); }, (t) => setReport(t), openChapter);
  const [held, setHeld] = useState<ReportTile | null>(null), [saved, setSaved] = useState(false), lastHold = useRef<HoldT | null>(null);
  useEffect(() => {
    if (hold) { lastHold.current = hold; return; }
    const h = lastHold.current; lastHold.current = null;
    if (!h?.set || m.phase !== "playing") return;
    setHeld({ title: h.title, set: h.set, fact: h.fact }); const t = setTimeout(() => setHeld(null), 4000); return () => clearTimeout(t);
  }, [hold]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!saved) return; const t = setTimeout(() => setSaved(false), 2500); return () => clearTimeout(t); }, [saved]);
  useEffect(() => { if (m.phase === "results" && !report && rq.length) { setReport(rq[0]); setRq((q) => q.slice(1)); } }, [m.phase, report, rq]);
  useEffect(() => { if (m.phase !== "playing") setHeld(null); }, [m.phase]);
  // 98b (REQ-9813): the low-level nudge: L1-10, 8 s with no swipe, once per round; cleared by the next swipe
  const [nudge, setNudge] = useState<Dir | null>(null), nudged = useRef(false);
  const idle = paused || coach || help;
  useEffect(() => { if (m.phase === "loading") nudged.current = false; }, [m.phase]);
  useEffect(() => {
    setNudge(null);
    if (m.phase !== "playing" || idle || nudged.current || !m.s || m.s.level > 10) return;
    const t = setTimeout(() => { const cur = m.game.current; if (!m.s || !cur || nudged.current) return; const d = nudgeDir(m.s, cur.content); if (d) { nudged.current = true; setNudge(d); } }, NUDGE_IDLE_MS);
    return () => clearTimeout(t);
  }, [m.s?.moves, m.phase, idle]); // eslint-disable-line react-hooks/exhaustive-deps -- a swipe (moves) restarts the idle clock
  useEffect(() => { if (!nudge) return; const t = setTimeout(() => setNudge(null), 1800); return () => clearTimeout(t); }, [nudge]);
  useEffect(() => { if (!__DEV__ || !DEV_ROUTES || Platform.OS !== "web") return; (globalThis as { __matchNudge?: () => unknown }).__matchNudge = () => ({ nudge, used: nudged.current, level: m.s?.level ?? null, moves: m.s?.moves ?? null }); }, [nudge, m.s]); // dev tests only
  const tabs = <SubjectTabs ids={ids} deal={deal} width={width} onDeal={(d) => { setDeal(d); m.setDeal(d); }} />; // v5.1: the reference's tab row

  return (
    <>
      <ScrollView ref={scrollRef} scrollEnabled={scroll} showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-play-back" accessibilityLabel="Back to chapters" icon="chevronLeft" size={40} onPress={m.phase === "playing" ? () => setPaused(true) : back} />
          <View style={{ flex: 1 }}>
            <T variant="headline" numberOfLines={1} accessibilityRole="header" style={{ color: w.ink, fontFamily: fonts.bold }}>{title}</T>
          </View>
          {m.practice ? <View testID="match-practice-badge" style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}><T variant="caption" style={{ color: colors.text }}>Practice · not scored</T></View> : null}
          {__DEV__ && DEV_ROUTES && m.phase === "playing" ? <PressScale testID="match-dev-force-trap" accessibilityRole="button" accessibilityLabel="Dev: force a trap" onPress={() => { if (!m.forceTrap()) setNoTrap(true); }} style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
            <T variant="caption" style={{ color: colors.text }}>{noTrap ? "No trap in this pack" : "Force trap"}</T>
          </PressScale> : null}
          {PREVIEW_DEV && m.phase === "playing" ? <PressScale testID="match-dev-autosolve" accessibilityRole="button" accessibilityLabel="Dev: auto-solve this round" onPress={m.solve} style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
            <T variant="caption" style={{ color: colors.text }}>Auto-solve</T>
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
          <View testID="match-board-card" style={[styles.boardCard, { width: boardW }]}>
            <GameBoard s={m.s} fx={m.fx} col={col} byId={byId} w={boardW} reduce={reduceMotion} dark={dark} tint={tint} deep={deep} onSwipe={onSwipe} setScroll={setScroll} scrollRef={Platform.OS === "web" ? undefined : scrollRef} onHold={setHold}
              surface={w.board} cell={w.cell} hint={m.round.hint} skin={skin} />
            <LearnedCard learned={m.learned} playing={m.phase === "playing"} chapters={ids} reduce={reduceMotion} chapterOf={(set) => { const ch = qChapter(set); return ch ? names[ch] ?? null : null; }} />
            {nudge ? <Nudge dir={nudge} reduce={reduceMotion} /> : null}
          </View>
          <StatusLine st={m.round.status} level={m.s.level} reduce={reduceMotion} />
          {held || saved ? <View style={styles.repRow}>{saved ? <T testID="match-hold-report-saved" variant="caption" style={{ color: w.deep, fontFamily: fonts.bold }}>{"Report saved — we'll ask you after the round"}</T>
            : <PressScale testID="match-hold-report" accessibilityRole="button" accessibilityLabel={`Report the tile ${held!.title}`} onPress={() => { setRq((q) => [...q, held!]); setHeld(null); setSaved(true); }} style={[styles.badge, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
              <T variant="caption" numberOfLines={1} style={{ color: colors.text, maxWidth: 240 }}>{`Report “${held!.title}”`}</T>
            </PressScale>}</View> : null}
          <LearnedStrip items={m.learned} onOpen={setPeek} />
        </View> : null}
        {m.phase === "results" && m.result ? tabs : null}
        {m.phase === "results" && m.result ? <Results r={m.result} byId={byId} learned={m.learned} names={names} onOpen={setPeek} hasCard={hasCard} onCard={openCard} onNext={next} onAgain={again} onSetup={back} reduce={reduceMotion} kit={kit} /> : null}
      </ScrollView>
      {m.toast ? <ToastView t={m.toast} bottom={insets.bottom + 16} /> : null}
      {hold ? <Hold t={hold} /> : null}
      {peek !== null && m.learned[peek] ? <Peek l={m.learned[peek]} chapter={ids[0] ?? ""} onClose={() => setPeek(null)} onCard={m.phase === "results" && hasCard(peek) ? () => openCard(peek) : undefined} cardLabel={isChapter(peek) ? "Open chapter" : "Open card"} /> : null}
      {chooser ? <CardChooser cards={chooser} onPick={go} onClose={() => setChooser(null)} /> : null}
      {report ? <ReportSheet tile={report} who={who} onClose={() => setReport(null)} /> : null}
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
  boardCard: { alignSelf: "center" },
  repRow: { alignItems: "center", minHeight: 30, justifyContent: "center" }, // wider than the padded column: centred edge to edge
  err: { padding: 18, gap: 12 },
  pause: { width: 40, height: 40, borderRadius: 20, borderWidth: 1, flexDirection: "row", gap: 4, alignItems: "center", justifyContent: "center" },
  bar: { width: 3.5, height: 14, borderRadius: 2 },
});
