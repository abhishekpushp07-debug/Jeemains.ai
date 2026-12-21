// Phase 94b (REQ-9425/9426/9427/9428/9430/9433): the game's glass chrome: HUD, learned strip, learned peek, the
// long-press full text, the non-blocking toast, pause / quit-confirm and the first-game coach marks. Glass cards and
// one live surface at a time (no per-tile blur).
import { useEffect, useState } from "react";
import { Pressable, ScrollView, StyleSheet, View } from "react-native";

import { GlassCard, GlassSurface, PressScale } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { Session } from "@/src/match/engine";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { hueOf } from "@/src/match/ui/colours";
import { SymbolMark } from "@/src/match/ui/Symbol";
import { VecText } from "@/src/match/ui/Vec";
import { storage } from "@/src/utils/storage";
import type { Learned, Toast } from "./useMatchGame";

/** 94c (a): text that may hold a combining vector arrow (U+20D7) - drawn by VecText (a real "→" over its letter), never
 *  as the fallback font's tilde ("(Ĩ)"); plain T otherwise. */
export function VT({ text, size, bold, color, testID }: { text: string; size: number; bold?: boolean; color: string; testID?: string }) {
  return <VecText testID={testID} text={text} size={size} style={{ fontSize: size, lineHeight: size * 1.3, color, fontFamily: bold ? fonts.bold : fonts.medium }} />;
}
const V = "\u20D7";

export function Hud({ s, tint, anchors }: { s: Session; tint: string; anchors: { text: string; k: number; n: number; hue: number }[] }) {
  return (
    <GlassCard radius={20} style={styles.hud}>
      <View style={styles.hudRow}>
        <Stat testID="match-hud-score" label="SCORE" value={String(s.score)} />
        <Stat testID="match-hud-level" label="LEVEL" value={`L ${s.level}`} />
        <Stat testID="match-hud-moves" label="MOVES" value={String(s.moves)} />
        <View testID="match-hud-lives" accessible accessibilityLabel={`${s.lives} of 5 lives left`} style={styles.lives}>
          {Array.from({ length: 5 }, (_, i) => <View key={i} style={[styles.life, i < s.lives ? { backgroundColor: tint, borderColor: "rgba(255,255,255,0.8)", boxShadow: `0 0 6px ${tint}` } : { backgroundColor: "transparent", borderColor: tint, borderWidth: 1.5, opacity: 0.7 }]}>
            {i < s.lives ? <View style={styles.lifeGlint} /> : null}
          </View>)}
        </View>
      </View>
      <View testID="match-hud-anchors" accessible accessibilityLabel={anchors.map((a) => `${a.text}: ${a.k} of ${a.n}`).join(", ") || "No anchors on the board"} style={styles.anchors}>
        {anchors.map((a, i) => (
          <Pill key={i} a={a} />

        ))}
      </View>
    </GlassCard>
  );
}
/** v4: an anchor's fill pill, tinted with its hue and symbol. */
function Pill({ a }: { a: { text: string; k: number; n: number; hue: number } }) {
  const { colors, scheme } = useTheme(), h = hueOf(a.hue), c = scheme === "light" ? h.lo : h.mid;
  return <View testID={`match-hud-pill-${h.name}`} style={[styles.fillBox, { borderColor: c }]}>
    <View style={[styles.fillBar, { width: `${a.n ? (a.k / a.n) * 100 : 0}%`, backgroundColor: c }]} />
    <View style={styles.fillRow}><SymbolMark sym={h.sym} color={c} /><VecText text={`${a.k}/${a.n} ${a.text}`} size={10.5} style={[styles.fillT, { color: colors.text, fontFamily: fonts.medium }]} /></View>
  </View>;
}
function Stat({ testID, label, value }: { testID: string; label: string; value: string }) {
  const { colors } = useTheme();
  return <View testID={testID} accessible accessibilityLabel={`${label.toLowerCase()} ${value}`} style={styles.stat}>
    <T variant="eyebrow" style={{ color: colors.textTertiary, fontSize: 9.5 }}>{label}</T>
    <T style={[styles.statV, { color: colors.text }]}>{value}</T>
  </View>;
}

export function LearnedStrip({ items, onOpen }: { items: Learned[]; onOpen: (i: number) => void }) {
  const { colors } = useTheme();
  if (!items.length) return <T testID="match-learned-empty" variant="caption" tone="secondary" style={{ textAlign: "center" }}>Complete a set to add it here.</T>;
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.strip}>
      {items.map((l, i) => (
        <Pressable key={l.set} testID={`match-learned-${i}`} accessibilityRole="button" accessibilityLabel={`Learned: ${l.anchor}. Open`} onPress={() => onOpen(i)}
          style={({ pressed }) => [styles.chip, { borderColor: colors.hairline, backgroundColor: colors.glassTop, opacity: pressed ? 0.75 : 1 }]}>
          {l.anchor.includes(V) ? <VT text={l.anchor} size={12} color={colors.text} /> : <T variant="caption" numberOfLines={1} style={{ color: colors.text }}>{l.anchor}</T>}
        </Pressable>
      ))}
    </ScrollView>
  );
}

const titles = new Map<string, string>();
/** REQ-9426: the learned peek: anchor, its facts, the why line and the source card title (looked up once per chapter). */
export function Peek({ l, chapter, onClose }: { l: Learned; chapter: string; onClose: () => void }) {
  const { colors } = useTheme();
  const [n, tick] = useState(0); // n < 0: the titles could not load
  useEffect(() => {
    if (!l.cards.length || titles.has(l.cards[0])) return;
    let live = true;
    void fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/witcards/chapter/${encodeURIComponent(chapter)}`).then((r) => r.json())
      .then((j: { cards?: { id: string; title: string }[] }) => { (j.cards ?? []).forEach((c) => titles.set(c.id, c.title)); if (live) tick((x) => x + 1); }).catch(() => { if (live) tick(-1); });
    return () => { live = false; };
  }, [l, chapter]);
  const src = l.cards.map((c) => titles.get(c)).filter(Boolean).join(" · ");
  const pending = l.cards.length > 0 && !src && n >= 0; // (b) a quiet placeholder of the same height while the title loads
  return (
    <Scrim onClose={onClose}>
      <GlassSurface testID="match-peek" kind="sheet" radius={26} style={styles.sheet}>
        <T variant="eyebrow" style={{ color: colors.textTertiary }}>LEARNED</T>
        {l.anchor.includes(V) ? <View style={styles.vl}><VT text={l.anchor} size={20} bold color={colors.text} /></View> : <T variant="title">{l.anchor}</T>}
        {l.facts.map((f, i) => f.includes(V) ? <View key={i} style={styles.vl}><VT text={`• ${f}`} size={15} color={colors.text} /></View> : <T key={i} variant="callout" style={{ color: colors.text }}>{`• ${f}`}</T>)}
        {l.why ? <T testID="match-peek-why" variant="callout" tone="secondary">{l.why}</T> : null}
        {pending ? <View testID="match-peek-source-pending" accessibilityLabel="Loading the source card" style={[styles.srcPh, { backgroundColor: colors.hairline }]} />
          : <T testID="match-peek-source" variant="caption" tone="tertiary">{src ? `From the card: ${src}` : "From your Wit Cards"}</T>}
        <GlossyCTA testID="match-peek-close" label="Close" onPress={onClose} />
      </GlassSurface>
    </Scrim>
  );
}

export function Hold({ t }: { t: { title: string; body: string } }) {
  const { colors } = useTheme();
  return <View pointerEvents="none" style={styles.holdWrap}>
    <GlassSurface testID="match-longpress" kind="sheet" radius={22} style={styles.hold}>
      {t.title.includes(V) ? <View style={styles.vl}><VT text={t.title} size={17} bold color={colors.text} /></View> : <T variant="headline">{t.title}</T>}
      {t.body ? <T variant="caption" tone="secondary">{t.body}</T> : null}
    </GlassSurface>
  </View>;
}

/** REQ-9428: never blocks play (no touches), stays >= 2.5 s. */
export function ToastView({ t, bottom }: { t: Toast; bottom: number }) {
  const { colors } = useTheme();
  return <View pointerEvents="none" style={[styles.toastWrap, { bottom }]}>
    <GlassSurface testID={`match-toast-${t.kind}`} kind="sheet" radius={20} style={[styles.toast, { borderColor: t.kind === "trap" ? "#7FD1FF" : colors.hairline }]}>
      <T variant="label" style={{ color: colors.text }}>{t.kind === "trap" ? `Trap · ${t.title}` : t.title}</T>
      {t.lines.map((x, i) => <T key={i} variant="caption" tone="secondary" numberOfLines={2}>{x}</T>)}
    </GlassSurface>
  </View>;
}

export function PauseSheet({ onResume, onQuit }: { onResume: () => void; onQuit: () => void }) {
  const [confirm, setConfirm] = useState(false);
  return (
    <Scrim onClose={onResume}>
      <GlassSurface testID="match-pause-sheet" kind="sheet" radius={26} style={styles.sheet}>
        <T variant="title">{confirm ? "Quit this game?" : "Paused"}</T>
        <T variant="callout" tone="secondary">{confirm ? "It ends now and isn't scored. Your level stays the same." : "The board waits for you."}</T>
        {confirm ? <>
          <GlossyCTA testID="match-quit-confirm" label="Quit game" onPress={onQuit} />
          <GlossyCTA testID="match-quit-cancel" label="Keep playing" onPress={onResume} />
        </> : <>
          <GlossyCTA testID="match-resume" label="Resume" onPress={onResume} />
          <GlossyCTA testID="match-quit" label="Quit" onPress={() => setConfirm(true)} />
        </>}
      </GlassSurface>
    </Scrim>
  );
}

const COACH = [
  { t: "Swipe to slide", b: "Swipe on the board: every tile slides that way until it meets a wall." },
  { t: "Feed each anchor", b: "Slide a fact into its own anchor (the solid pool). Fill it to finish the set." },
  { t: "Ice blocks the way", b: "Frosty droplets have no text. They block slides and melt as the ring empties." },
  { t: "Five lives", b: "If no swipe can move anything, you lose a life and the board clears a little." },
  { t: "Beat the clock", b: "Each level is a timed round. If time runs out you lose a life and get 15 more seconds. One undo and one hint (−10) per round." },
];
export const COACH_KEY = "match.coach.v1";
export const DECOR_KEY = "match.coach.decor.v2"; // v5.3: a new key, so every player sees the new line once

/** v5.3: one coach line, once, on the first ever round. Tap or 6 s to dismiss; play is never blocked. */
export function DecorTip({ onDone }: { onDone: () => void }) {
  const { colors } = useTheme();
  useEffect(() => { const t = setTimeout(onDone, 6000); return () => clearTimeout(t); }, [onDone]);
  return <Pressable testID="match-decor-tip" accessibilityRole="button" accessibilityHint="Tap to dismiss" onPress={onDone}>
    <GlassSurface radius={16} style={styles.tip}><T variant="callout" style={{ color: colors.text }}>Colours are just for fun — read and match by meaning</T></GlassSurface>
  </Pressable>;
}
/** REQ-9433: four cards, 4.5 s each (18 s max), Next (last: Got it) or a tap moves on, Skip ends them; shown once. */
export function Coach({ onDone }: { onDone: () => void }) {
  const [i, setI] = useState(0);
  useEffect(() => { void storage.setItem(COACH_KEY, true); }, []);
  const last = i >= COACH.length - 1;
  const next = () => (last ? onDone() : setI(i + 1));
  useEffect(() => { const t = setTimeout(() => (i >= COACH.length - 1 ? onDone() : setI(i + 1)), 4500); return () => clearTimeout(t); }, [i, onDone]);
  const c = COACH[i];
  return (
    <Scrim onClose={next}>
      <GlassSurface testID="match-coach" kind="sheet" radius={26} style={styles.sheet}>
        <T variant="eyebrow" tone="tertiary">{`HOW TO PLAY · ${i + 1} OF ${COACH.length}`}</T>
        <T variant="title">{c.t}</T>
        <T variant="callout" tone="secondary">{c.b}</T>
        <GlossyCTA testID="match-coach-next" label={last ? "Got it" : "Next"} onPress={next} />
        {last ? null : <Pressable testID="match-coach-skip" accessibilityRole="button" accessibilityLabel="Skip the tips" onPress={onDone} hitSlop={8} style={styles.textBtn}>
          <T variant="label" tone="secondary">Skip</T>
        </Pressable>}
      </GlassSurface>
    </Scrim>
  );
}

/** v2: the secondary action next to a GlossyCTA: clear glass, the same height, theme text. */
export function GlassButton({ testID, label, onPress }: { testID: string; label: string; onPress: () => void }) {
  return <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress} style={styles.glassBtn}>
    <GlassSurface radius={999} style={styles.glassBtnIn}><T variant="headline">{label}</T></GlassSurface>
  </PressScale>;
}

function Scrim({ children, onClose }: { children: React.ReactNode; onClose: () => void }) {
  return <View style={styles.scrimWrap}>
    <Pressable testID="match-scrim" accessibilityLabel="Close" style={[StyleSheet.absoluteFill, styles.scrim]} onPress={onClose} />
    {children}
  </View>;
}

const styles = StyleSheet.create({
  vl: { alignSelf: "flex-start" },
  hud: { paddingHorizontal: 14, paddingVertical: 10, gap: 8 },
  hudRow: { flexDirection: "row", alignItems: "center", gap: 10 },
  stat: { minWidth: 48 },
  statV: { fontFamily: "Geist-600", fontSize: 18, lineHeight: 22, fontVariant: ["tabular-nums"] },
  lives: { flex: 1, flexDirection: "row", justifyContent: "flex-end", gap: 5 },
  life: { width: 13, height: 16, borderTopLeftRadius: 7, borderTopRightRadius: 7, borderBottomLeftRadius: 7, borderBottomRightRadius: 7, borderWidth: 1.2 },
  anchors: { flexDirection: "row", gap: 6 },
  fillBox: { flex: 1, height: 22, borderRadius: 11, borderWidth: 1, overflow: "hidden", justifyContent: "center" },
  fillBar: { position: "absolute", left: 0, top: 0, bottom: 0, opacity: 0.45 },
  fillT: { fontSize: 10.5, lineHeight: 13, flexShrink: 1 },
  fillRow: { flexDirection: "row", alignItems: "center", gap: 4, paddingHorizontal: 7 },
  lifeGlint: { position: "absolute", left: 2.5, top: 2.5, width: 4, height: 5, borderRadius: 3, backgroundColor: "rgba(255,255,255,0.7)" },
  srcPh: { height: 10, width: "55%", borderRadius: 5, marginVertical: 3, opacity: 0.8 }, // the caption line's height (16)
  tip: { paddingHorizontal: 14, paddingVertical: 10 },
  strip: { gap: 8, paddingVertical: 2 },
  chip: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 12, minHeight: 34, justifyContent: "center", maxWidth: 220 },
  sheet: { padding: 20, gap: 10, width: "100%", maxWidth: 460 },
  holdWrap: { position: "absolute", left: 16, right: 16, top: "30%", alignItems: "center" },
  hold: { padding: 16, gap: 6, maxWidth: 420 },
  toastWrap: { position: "absolute", left: 12, right: 12, alignItems: "center" },
  toast: { paddingHorizontal: 16, paddingVertical: 12, gap: 4, maxWidth: 480, width: "100%", borderWidth: 1 },
  scrimWrap: { position: "absolute", left: 0, right: 0, top: 0, bottom: 0, alignItems: "center", justifyContent: "center", padding: 16 },
  scrim: { backgroundColor: "rgba(4,6,26,0.45)" },
  textBtn: { alignSelf: "center", minHeight: 44, minWidth: 88, alignItems: "center", justifyContent: "center" },
  glassBtn: { borderRadius: 999 },
  glassBtnIn: { minHeight: 56, alignItems: "center", justifyContent: "center", paddingHorizontal: 20 },
});
