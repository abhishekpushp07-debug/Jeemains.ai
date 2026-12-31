// Phase 94b (REQ-9431/9432) + 94c (UI v5): end of round. Cleared: a bubble burst, the stars fill one by one, the
// score with its time bonus, then "Next level" (primary) and "Replay". Failed: empty hearts, "Try again", and the learned
// sets are still shown. Below: the server-replayed score check, sets learned (tap -> peek), unfinished sets, traps.
import { LinearGradient } from "@/src/kit/Gradient";
import { memo, useEffect } from "react";
import { StyleSheet, Text, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withSpring, withTiming } from "react-native-reanimated";

import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { SetDef } from "@/src/match/engine";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { Heart } from "./Hud5";
import { Star } from "./HudV5";
import { RewardLine } from "@/src/match/ui/reward/RewardLine";
import { GlassButton, LearnedList } from "./Overlays";
import { type ReportTile, RowActions, type RowCards } from "./Learning";
import type { Learned, Result } from "./useMatchGame";

/** 98b: per-set row helpers (source cards, Important star, open, report) from the play screen. */
export type RowKit = { rc: (set: string) => RowCards; starred: (set: string) => boolean; open: (set: string) => void; star: (set: string) => void; report: (t: ReportTile) => void };
export function Results({ r, byId, learned, names, onOpen, hasCard, onCard, onNext, onAgain, onSetup, reduce, kit }: {
  r: Result; byId: Map<string, SetDef>; learned: Learned[]; names: Record<string, string>; onOpen: (i: number) => void; hasCard: (i: number) => boolean; onCard: (i: number) => void; onNext: () => void; onAgain: () => void; onSetup: () => void; reduce: boolean; kit: RowKit;
}) {
  const { colors } = useTheme(), w = useWorld();
  const sum = r.summary, ro = r.round; // 94c: the server-verified round (the phone's own values when practice / unverified)
  const cleared = ro.outcome === "cleared", score = ro.score;
  const same = ro.client.score === ro.score && ro.client.stars === ro.stars;
  const fact = (id: string) => { for (const s of byId.values()) { const f = s.fact_pool.find((x) => x.fact_id === id); if (f) return f.text; } return id; };
  useEffect(() => { if (typeof performance !== "undefined" && performance.mark) requestAnimationFrame(() => performance.mark("m113-paint")); }, []); // REQ-11309: the results-open harness
  return (
    <View testID="match-results" style={styles.wrap}>
      <GlassCard radius={28} style={styles.card}>
        {cleared && !reduce ? <Burst /> : null}
        {r.revise ? <View testID="match-results-revise-tag" style={[styles.tag, { borderColor: w.deep }]}><T variant="caption" style={{ color: w.deep, fontFamily: fonts.bold }}>Revise round</T></View> : null}
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.6 }}>{cleared ? "ROUND CLEARED" : ro.livesLost >= 5 ? "OUT OF LIVES" : "ROUND OVER"}</T>
        {cleared ? <View testID="match-results-stars" accessible accessibilityLabel={`${ro.stars ?? 0} of 3 stars`} style={styles.stars}>
          {[1, 2, 3].map((n) => <PopStar key={n} on={(ro.stars ?? 0) >= n} i={n} reduce={reduce} />)}
        </View> : <View testID="match-results-hearts" style={styles.stars}>{Array.from({ length: 5 }, (_, i) => <Heart key={i} on={false} size={26} reduce={reduce} />)}</View>}
        <Text testID="match-results-score" allowFontScaling={false} style={[styles.score, { color: w.deep }]}>{String(score)}</Text>
        {ro.timeBonus ? <T testID="match-results-bonus" variant="label" style={{ color: w.ink }}>{ro.bonusCapped ? `Time bonus +${ro.timeBonus} (max = pair points)` : `Time bonus +${ro.timeBonus} (${ro.leftS}s left)`}</T> : null}
        {ro ? <T testID="match-results-best" variant="caption" style={{ color: w.inkSoft }}>{`BEST ${ro.best.toLocaleString("en-US")}`}</T> : null}
        <T testID="match-results-verified" variant="caption" tone="secondary">
          {r.practice ? "Practice · not scored" : r.checking ? "Checking with the server…" : ro.verified ? (same ? "Verified by the server: equal to your game" : `Verified by the server (your phone said ${ro.client.score}, ${ro.client.stars}★)`) : r.error ?? "Not verified"}
        </T>
        {!r.practice ? <RewardLine reward={r.reward} /> : null}{/* phase 97 REQ-9709: the server's payout or zero reason */}
        <View style={styles.row}>
          <Kv k="Sets learned" v={String(sum.completed.length)} />
          <Kv k="Lives used" v={String(ro.livesLost)} testID="match-results-lives" />
          <Kv k="Moves" v={String(sum.moves)} />
        </View>
        <View testID="match-next-level" style={[styles.next, { backgroundColor: "rgba(255,255,255,0.55)" }]}>
          {r.levels.length ? r.levels.map((l) => <T key={l.chapter} variant="label" style={{ color: colors.text }}>{`${names[l.chapter] ?? "This chapter"}: next level L ${l.to}${l.to > l.from ? `  (+${l.to - l.from})` : l.to < l.from ? `  (−${l.from - l.to})` : "  (same)"}`}</T>)
            : <T variant="label" style={{ color: colors.text }}>{r.practice ? "Practice games don't change your level." : "Your level stays the same."}</T>}
        </View>
      </GlassCard>
      {cleared ? <><GlossyCTA testID="match-next" label="Next level" icon="bolt" onPress={onNext} /><GlassButton testID="match-again" label="Replay" onPress={onAgain} /></>
        : <GlossyCTA testID="match-again" label="Try again" icon="bolt" onPress={onAgain} />}
      <Section title="LEARNED"><LearnedList items={learned} onOpen={onOpen} hasCard={hasCard} onCard={onCard} isChapter={(i) => !!kit.rc(learned[i].set).chapter}
        actions={(i) => { const l = learned[i]; return <RowActions id={`match-learned-row-${i}`} rc={kit.rc(l.set)} starred={kit.starred(l.set)} onStar={() => kit.star(l.set)} onReport={() => kit.report({ title: l.anchor, set: l.set })} />; }} /></Section>
      {sum.unfinished.length && !cleared ? <Section title="NOT FINISHED">
        {sum.unfinished.map((u, i) => <View key={u.set} style={styles.rrow}>
          <T testID={`match-unfinished-${u.set}`} variant="callout" style={{ color: colors.text }}>{`${u.anchor}: ${u.absorbed.length} of ${u.absorbed.length + u.missing.length} joined`}</T>
          <RowActions id={`match-unfinished-row-${i}`} rc={kit.rc(u.set)} starred={kit.starred(u.set)} onOpen={() => kit.open(u.set)} onStar={() => kit.star(u.set)} onReport={() => kit.report({ title: u.anchor, set: u.set })} />
        </View>)}
      </Section> : null}
      {sum.traps.length ? <Section title="TRAPS">
        {sum.traps.map((t, i) => <View key={i} testID={`match-trap-${i}`} style={{ gap: 2 }}>
          <T variant="label" style={{ color: colors.text }}>{`"${fact(t.fact)}" isn't ${byId.get(t.hit)?.anchor.text ?? ""}`}</T>
          <T variant="caption" tone="secondary">{t.correction}</T>
          {r.traps[i] ? <RowActions id={`match-trap-row-${i}`} rc={kit.rc(r.traps[i].set)} starred={kit.starred(r.traps[i].set)} onOpen={() => kit.open(r.traps[i].set)} onStar={() => kit.star(r.traps[i].set)}
            onReport={() => kit.report({ title: fact(r.traps[i].factId), set: r.traps[i].set, fact: r.traps[i].factId })} /> : null}{/* 98b: the card of the set the fact belongs to */}
        </View>)}
      </Section> : null}
      <GlassButton testID="match-back-setup" label="Back to chapters" onPress={onSetup} />
      <T testID="match-results-attribution" variant="caption" tone="secondary" style={styles.attr}>Built from your Wit Cards and Rapid Fire questions.</T>
    </View>
  );
}

/** A star that fills in its turn (350 ms apart) with a soft spring; Reduce Motion: it fades in. */
function PopStar({ on, i, reduce }: { on: boolean; i: number; reduce: boolean }) {
  const t = useSharedValue(on ? 0 : 1);
  useEffect(() => { if (on) t.set(withDelay(300 + i * 350, reduce ? withTiming(1, { duration: 200 }) : withSpring(1, { dampingRatio: 0.55, duration: 420 }))); }, [on, i, reduce, t]);
  const st = useAnimatedStyle(() => ({ opacity: on ? Math.min(1, t.get() * 1.5) : 1, transform: reduce || !on ? [] : [{ scale: 0.3 + 0.7 * t.get() }, { rotate: `${(1 - t.get()) * -40}deg` }] }));
  return <View style={styles.starBox}><View style={StyleSheet.absoluteFill}><Star on={false} size={44} /></View><Animated.View testID={on ? `match-star-${i}` : undefined} style={st}>{on ? <Star on size={44} /> : null}</Animated.View></View>;
}

const BUBBLES = Array.from({ length: 14 }, (_, i) => ({ a: (i / 14) * Math.PI * 2, d: 90 + (i % 3) * 28, r: 7 + (i % 4) * 4 }));
/** The cleared round's bubble burst: droplets fly out from the stars and pop (UI thread, once). */
const Burst = memo(function Burst() {
  const t = useSharedValue(0);
  useEffect(() => { t.set(withTiming(1, { duration: 1100, easing: Easing.out(Easing.cubic) })); }, [t]);
  return <View testID="match-results-burst" pointerEvents="none" style={styles.burst}>{BUBBLES.map((b, i) => <Bub key={i} b={b} t={t} />)}</View>;
});
function Bub({ b, t }: { b: { a: number; d: number; r: number }; t: { get: () => number } }) {
  const w = useWorld();
  const st = useAnimatedStyle(() => ({ opacity: 1 - t.get() * t.get(), transform: [{ translateX: Math.cos(b.a) * b.d * t.get() }, { translateY: Math.sin(b.a) * b.d * t.get() }, { scale: 0.4 + t.get() }] }));
  return <Animated.View style={[styles.bub, { width: b.r * 2, height: b.r * 2, borderRadius: b.r, marginLeft: -b.r, marginTop: -b.r }, st]}>
    <LinearGradient colors={["rgba(255,255,255,0.95)", `${w.accentHi}AA`]} style={[StyleSheet.absoluteFill, { borderRadius: b.r }]} />
  </Animated.View>;
}

function Kv({ k, v, testID }: { k: string; v: string; testID?: string }) {
  const { colors } = useTheme();
  return <View testID={testID} style={{ flex: 1 }}><T variant="eyebrow" style={{ color: colors.textTertiary, fontSize: 9.5 }}>{k.toUpperCase()}</T><T variant="headline">{v}</T></View>;
}
function Section({ title, children }: { title: string; children: React.ReactNode }) {
  const { colors } = useTheme();
  return <GlassCard radius={22} style={styles.sec}><T variant="eyebrow" style={{ color: colors.textTertiary }}>{title}</T>{children}</GlassCard>;
}

const styles = StyleSheet.create({
  wrap: { gap: 14 },
  tag: { borderWidth: 1.5, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 2 },
  rrow: { gap: 6 },
  attr: { textAlign: "center", marginTop: -2 }, // phase 95 REQ-9512
  card: { padding: 20, gap: 10, alignItems: "center" },
  sec: { padding: 18, gap: 10 },
  stars: { flexDirection: "row", gap: 10, marginVertical: 4 },
  starBox: { width: 44, height: 44 },
  score: { fontFamily: fonts.bold, fontSize: 56, lineHeight: 62, letterSpacing: -1.5, fontVariant: ["tabular-nums"], textShadowColor: "rgba(255,255,255,0.9)", textShadowOffset: { width: 0, height: 1.5 }, textShadowRadius: 0.5 },
  row: { flexDirection: "row", gap: 10, alignSelf: "stretch" },
  next: { borderRadius: 16, padding: 12, gap: 4, alignSelf: "stretch" },
  burst: { position: "absolute", left: "50%", top: 70, width: 0, height: 0 },
  bub: { position: "absolute", borderWidth: 1, borderColor: "rgba(255,255,255,0.95)", overflow: "hidden" },
});
