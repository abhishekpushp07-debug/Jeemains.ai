// Phase 98b (REQ-9809..9816): Match learning-depth UI pieces.
// - LearnedCard (REQ-9812): a compact card at the board's top edge for 1.8 s when a set completes: anchor, why line,
//   "From: <card title>". pointerEvents="none" (never takes a touch, never pauses the clock); rapid completions queue.
// - Nudge (REQ-9813): L1-10, one pulse per round after 8 s idle, of a direction that makes progress (client engine
//   state only: never logged, never the paid hint).
// - RowActions (REQ-9809..9811): "Open card" / "Card unavailable", the Important star (MarksProvider fav_cards), Report.
// - ReportSheet (REQ-9814..9816): reasons + an optional 200-character note; the server's message shown as sent.
import { memo, useEffect, useRef, useState } from "react";
import { Modal, Pressable, StyleSheet, TextInput, View } from "react-native";
import Animated, { FadeIn, FadeInDown, FadeOut, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";

import { GlassSurface } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { REPORT_NOTE_MAX, REPORT_REASONS, type ReportReason } from "@/src/match/api/learning";
import { type Dir, move, type Session, type SetDef } from "@/src/match/engine";
import type { Who } from "@/src/match/state/api";
import { sendReport } from "@/src/match/state/learning";
import { useWorld } from "@/src/match/ui/World";
import { Icon } from "@/src/icons/Icon";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import type { Learned } from "./useMatchGame";

// ---- card titles (one GET /witcards/chapter/{id} per chapter, shared) ----
const titles = new Map<string, string>(), asked = new Set<string>();
export function useCardTitles(chapters: string[]) {
  const [, tick] = useState(0);
  useEffect(() => {
    let live = true;
    for (const c of chapters) {
      if (asked.has(c)) continue; asked.add(c);
      void fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/witcards/chapter/${encodeURIComponent(c)}`).then((r) => r.json())
        .then((j: { cards?: { id: string; title: string }[] }) => { (j.cards ?? []).forEach((x) => titles.set(x.id, x.title)); if (live) tick((n) => n + 1); }).catch(() => asked.delete(c));
    }
    return () => { live = false; };
  }, [chapters.join(",")]); // eslint-disable-line react-hooks/exhaustive-deps
  return (ids: string[]) => ids.map((i) => titles.get(i)).filter(Boolean).join(" · ");
}

// ---- Learned card ----
export const LEARNED_MS = 1800;
export function LearnedCard({ learned, playing, chapters, reduce, chapterOf }: { learned: Learned[]; playing: boolean; chapters: string[]; reduce: boolean; chapterOf: (set: string) => string | null }) {
  const title = useCardTitles(chapters);
  const seen = useRef(0), [q, setQ] = useState<Learned[]>([]), [cur, setCur] = useState<Learned | null>(null);
  useEffect(() => { // new completions join the queue; an undo that removes one only lowers the mark
    if (learned.length < seen.current) { seen.current = learned.length; return; }
    if (learned.length > seen.current) { const add = learned.slice(seen.current); seen.current = learned.length; if (playing) setQ((x) => [...x, ...add]); }
  }, [learned, playing]);
  useEffect(() => { if (!playing) { setQ([]); setCur(null); } }, [playing]);
  useEffect(() => { if (cur || !q.length) return; const t = setTimeout(() => { setCur(q[0]); setQ((x) => x.slice(1)); }, 220); return () => clearTimeout(t); }, [cur, q]); // the next one after the last has faded: never two at once
  useEffect(() => { if (!cur) return; const t = setTimeout(() => setCur(null), LEARNED_MS); return () => clearTimeout(t); }, [cur]);
  if (!cur) return null;
  const src = cur.cards.length ? title(cur.cards) : chapterOf(cur.set) ?? ""; // a question-sourced set: its chapter title, or no line
  return (
    <View pointerEvents="none" style={[styles.lcWrap, styles.noTouch]}>
      <Animated.View key={cur.set} pointerEvents="none" style={styles.noTouch} entering={reduce ? FadeIn.duration(120) : FadeInDown.duration(200)} exiting={FadeOut.duration(reduce ? 100 : 180)}>
        <LearnedBody l={cur} src={src} queued={q.length} />
      </Animated.View>
    </View>
  );
}
const LearnedBody = memo(function LearnedBody({ l, src, queued }: { l: Learned; src: string; queued: number }) {
  const w = useWorld(), { colors } = useTheme();
  return (
    <View testID="match-learned-card" style={[styles.lc, styles.noTouch, { borderColor: w.deep, backgroundColor: colors.surface }]}>
      <View style={styles.lcHead}>
        <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.2 }}>LEARNED</T>
        {l.beyond ? <View testID="match-learned-card-beyond-ncert" style={[styles.beyond, { borderColor: colors.borderStrong, backgroundColor: colors.brandTertiary }]}>
          <T variant="caption" numberOfLines={1} style={{ color: colors.onBrandTertiary }}>Beyond NCERT</T>
        </View> : null}
        {queued ? <T testID="match-learned-card-queued" variant="caption" tone="tertiary">{`+${queued} more`}</T> : null}
      </View>
      <T testID="match-learned-card-anchor" variant="label" numberOfLines={1} style={{ color: colors.text, fontFamily: fonts.bold }}>{l.anchor}</T>
      {l.why ? <T testID="match-learned-card-why" variant="caption" numberOfLines={2} tone="secondary">{l.why}</T> : null}
      {l.beyond ? <T testID="match-learned-card-beyond-source" variant="caption" numberOfLines={1} tone="tertiary">{`Source: ${l.beyond}`}</T> : null}
      {src || l.cards.length ? <T testID="match-learned-card-source" variant="caption" numberOfLines={1} tone="tertiary">{src ? `From: ${src}` : "From your Wit Cards"}</T> : null}
    </View>
  );
});

// ---- Nudge ----
const DIRS: Dir[] = ["up", "down", "left", "right"];
/** A direction that makes progress from the client engine state: a fact into its anchor first, else any board change. */
export function nudgeDir(s: Session, content: SetDef[]): Dir | null {
  let any: Dir | null = null;
  for (const d of DIRS) {
    try {
      const { events } = move(s, d, content);
      if (events.some((e) => e.t === "trap")) continue; // never point at a trap
      if (events.some((e) => e.t === "merge")) return d;
      if (!any && events.some((e) => e.t === "slide" || e.t === "bump")) any = d;
    } catch { /* not a legal preview: skip */ }
  }
  return any;
}
export const NUDGE_IDLE_MS = 8000;
export function Nudge({ dir, reduce }: { dir: Dir; reduce: boolean }) {
  const w = useWorld();
  const t = useSharedValue(reduce ? 1 : 0);
  useEffect(() => { if (!reduce) t.set(withRepeat(withSequence(withTiming(1, { duration: 380 }), withTiming(0.25, { duration: 380 })), 2, false)); }, [reduce, t]);
  const st = useAnimatedStyle(() => ({ opacity: t.get(), transform: reduce ? [] : [{ scale: 0.85 + 0.25 * t.get() }] }));
  const pos = dir === "up" ? styles.nUp : dir === "down" ? styles.nDown : dir === "left" ? styles.nLeft : styles.nRight;
  const rot = dir === "up" ? "-90deg" : dir === "down" ? "90deg" : dir === "left" ? "180deg" : "0deg"; // one chevron, turned
  return (
    <View pointerEvents="none" style={[styles.nWrap, pos, styles.noTouch]}>
      <Animated.View pointerEvents="none" testID={`match-nudge-${dir}`} accessibilityLabel={`Try swiping ${dir}`} style={[styles.nDot, { backgroundColor: w.deep }, st]}>
        <View style={{ transform: [{ rotate: rot }] }}><Icon name="chevronRight" size={26} color="#FFFFFF" /></View>
      </Animated.View>
    </View>
  );
}

// ---- results row actions ----
export type RowCards = { ids: string[]; cards: { card_id: string; title: string }[]; resolved: boolean; chapter?: string | null }; // chapter: a question-sourced set (no card ids)
export function RowActions({ id, rc, starred, onOpen, onStar, onReport }: { id: string; rc: RowCards; starred: boolean; onOpen?: () => void; onStar: () => void; onReport: () => void }) {
  const { colors } = useTheme(), w = useWorld();
  const has = rc.cards.length > 0;
  return (
    <View style={styles.acts}>
      {onOpen && rc.chapter ? <Pressable testID={`${id}-open-chapter`} accessibilityRole="button" accessibilityLabel="Open chapter" hitSlop={6} onPress={onOpen} style={({ pressed }) => [styles.act, { borderColor: colors.hairline, opacity: pressed ? 0.7 : 1 }]}>
        <T variant="caption" style={{ color: colors.text, fontFamily: fonts.bold }}>Open chapter</T><Icon name="arrowUpRight" size={13} color={colors.text} />
      </Pressable> : onOpen ? (has ? <Pressable testID={`${id}-open-card`} accessibilityRole="button" accessibilityLabel="Open card" hitSlop={6} onPress={onOpen} style={({ pressed }) => [styles.act, { borderColor: colors.hairline, opacity: pressed ? 0.7 : 1 }]}>
        <T variant="caption" style={{ color: colors.text, fontFamily: fonts.bold }}>Open card</T><Icon name="arrowUpRight" size={13} color={colors.text} />
      </Pressable> : rc.resolved ? <T testID={`${id}-card-unavailable`} variant="caption" tone="tertiary">Card unavailable</T> : <View testID={`${id}-card-pending`} style={[styles.ph, { backgroundColor: colors.hairline }]} />) : null}
      {has ? <Pressable testID={`${id}-star`} accessibilityRole="button" accessibilityState={{ selected: starred }} accessibilityLabel={starred ? "Remove from Important" : "Add to Important"} hitSlop={8} onPress={onStar} style={styles.icon}>
        <T testID={`${id}-star-${starred ? "on" : "off"}`} style={{ fontSize: 20, lineHeight: 22, color: starred ? "#E9A400" : colors.textTertiary }}>{starred ? "★" : "☆"}</T>
      </Pressable> : null}
      <Pressable testID={`${id}-report`} accessibilityRole="button" accessibilityLabel="Report this tile" hitSlop={6} onPress={onReport} style={({ pressed }) => [styles.act, { borderColor: colors.hairline, opacity: pressed ? 0.7 : 1 }]}>
        <T variant="caption" style={{ color: w.accentText, fontFamily: fonts.bold }}>Report</T>
      </Pressable>
    </View>
  );
}

// ---- report sheet ----
export type ReportTile = { title: string; set: string; fact?: string };
export function ReportSheet({ tile, who, onClose }: { tile: ReportTile; who: Who; onClose: () => void }) {
  const { colors } = useTheme(), w = useWorld();
  const [reason, setReason] = useState<ReportReason | null>(null), [note, setNote] = useState(""), [busy, setBusy] = useState(false), [res, setRes] = useState<{ ok: boolean; code: string; message: string } | null>(null);
  const send = async () => {
    if (!reason) return; setBusy(true);
    setRes(await sendReport(who, { set_id: tile.set, ...(tile.fact ? { fact_id: tile.fact } : { anchor: true as const }), reason, ...(note.trim() ? { note: note.trim().slice(0, REPORT_NOTE_MAX) } : {}) }));
    setBusy(false);
  };
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onClose}>
      <Pressable testID="match-report-backdrop" style={styles.scrim} onPress={onClose}>
        <Pressable onPress={() => {}} style={styles.sheetWrap}>
          <GlassSurface testID="match-report-sheet" kind="sheet" radius={24} style={styles.sheet}>
            <T variant="eyebrow" style={{ color: colors.textTertiary }}>REPORT A TILE</T>
            <T testID="match-report-tile" variant="headline" numberOfLines={3}>{tile.title}</T>
            {res ? <T testID={`match-report-result-${res.code}`} variant="callout" style={{ color: res.ok ? w.deep : colors.text, fontFamily: fonts.bold }}>{res.message}</T> : <>
              {REPORT_REASONS.map((r) => (
                <Pressable key={r.id} testID={`match-report-reason-${r.id}`} accessibilityRole="radio" accessibilityState={{ selected: reason === r.id }} onPress={() => setReason(r.id)}
                  style={[styles.reason, { borderColor: reason === r.id ? w.deep : colors.hairline, borderWidth: reason === r.id ? 2 : 1 }]}>
                  <View style={[styles.radio, { borderColor: w.deep }]}>{reason === r.id ? <View style={[styles.dot, { backgroundColor: w.deep }]} /> : null}</View>
                  <T variant="label" style={{ color: colors.text }}>{r.label}</T>
                </Pressable>))}
              <TextInput allowFontScaling={false} testID="match-report-note" value={note} onChangeText={(t) => setNote(t.slice(0, REPORT_NOTE_MAX))} maxLength={REPORT_NOTE_MAX} multiline placeholder="Add a note (optional)" placeholderTextColor={colors.textTertiary}
                style={[styles.note, { borderColor: colors.hairline, color: colors.text }]} />
              <T testID="match-report-count" variant="caption" tone="tertiary" style={{ alignSelf: "flex-end" }}>{`${note.length} / ${REPORT_NOTE_MAX}`}</T>
              <GlossyCTA testID="match-report-send" label="Send report" busy={busy} disabled={!reason || busy} onPress={() => void send()} />
            </>}
            <GlossyCTA testID="match-report-close" label={res ? "Done" : "Cancel"} onPress={onClose} />
          </GlassSurface>
        </Pressable>
      </Pressable>
    </Modal>
  );
}

const styles = StyleSheet.create({
  noTouch: { pointerEvents: "none" }, // web: also as a style, so no child (blur, layout animation) can take a touch
  lcWrap: { position: "absolute", top: 6, left: 8, right: 8, alignItems: "center", zIndex: 30 },
  lc: { paddingHorizontal: 14, paddingVertical: 8, gap: 2, maxWidth: 360, minWidth: 220, borderRadius: 18, borderWidth: 1.5, shadowColor: "#000", shadowOpacity: 0.18, shadowRadius: 10, shadowOffset: { width: 0, height: 4 }, elevation: 6 }, // solid: legible over tiles
  lcHead: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 },
  beyond: { flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }, // phase 139: the Wit Cards "Beyond NCERT" flag, static
  nWrap: { position: "absolute", zIndex: 25, alignItems: "center", justifyContent: "center" },
  nUp: { top: -6, left: 0, right: 0 }, nDown: { bottom: -6, left: 0, right: 0 }, nLeft: { left: -6, top: 0, bottom: 0 }, nRight: { right: -6, top: 0, bottom: 0 },
  nDot: { width: 46, height: 46, borderRadius: 23, alignItems: "center", justifyContent: "center", shadowColor: "#000", shadowOpacity: 0.25, shadowRadius: 8, shadowOffset: { width: 0, height: 3 } },
  acts: { flexDirection: "row", alignItems: "center", gap: 8, flexWrap: "wrap" },
  act: { flexDirection: "row", alignItems: "center", gap: 4, borderWidth: 1, borderRadius: 999, paddingHorizontal: 10, minHeight: 32, backgroundColor: "rgba(255,255,255,0.7)" },
  icon: { minWidth: 36, minHeight: 36, alignItems: "center", justifyContent: "center" },
  ph: { width: 72, height: 14, borderRadius: 7 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", justifyContent: "center", padding: 20 },
  sheetWrap: { width: "100%", maxWidth: 460, alignSelf: "center" },
  sheet: { padding: 18, gap: 8 },
  reason: { flexDirection: "row", alignItems: "center", gap: 10, borderRadius: 14, paddingHorizontal: 12, minHeight: 44 },
  radio: { width: 18, height: 18, borderRadius: 9, borderWidth: 2, alignItems: "center", justifyContent: "center" },
  dot: { width: 8, height: 8, borderRadius: 4 },
  note: { borderWidth: 1, borderRadius: 14, minHeight: 64, paddingHorizontal: 12, paddingVertical: 8, fontSize: 15, textAlignVertical: "top" },
});
