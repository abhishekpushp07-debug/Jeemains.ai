// Phase 50 (REQ-1163..1165, Q-492): in-place reading on a medical college page. Each section is a row on the page;
// tapping it opens an expanding glass card right there with its tabs (swipe left / right between them; swipe down on
// the card's top bar or ✕ closes it), and closing returns the page to the same scroll position. No jump to the
// full-screen story route; the "▶ Stories" button (CollegePage) keeps the story mode. The tabs are the same ones the
// story viewer shows (TabView), so both modes read the same words and numbers.
import React, { useEffect, useMemo, useRef, useState } from "react";
import { FlatList, PanResponder, Platform, Pressable, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { FadeIn } from "react-native-reanimated";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { space, story as S, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { College, loadSection, shownStories } from "../api";
import { CollegesBoundary } from "../ErrorBoundary";
import { Section, toSections } from "../viewer/tabs";
import { TabView } from "../viewer/TabView";

const ICON: Record<string, IconName> = { campus: "college", about: "info", rankings: "trophy", courses: "formula", admission: "target", fees: "gem",
  opportunities: "star", contact: "phone", clinical: "plus", updates: "bell", campus_life: "sparkle", hostel_life: "home" };
const DOT_SLOP = { left: 14, right: 14 }; // Phase 53: page dots get a 44 × 44 touch area (with dotHit)
const BAR = 52; // the card's top bar (title, dots, ✕)
/** One tab's page: the card (top bar + page) fills most of the screen, so a tab that fits the story viewer fits here. */
const pageH = (winH: number) => Math.max(520, Math.min(640, winH - 140));

export function preview(sec: Section): string | null {
  const t = sec.tabs.find((x) => x.kind === "lead" || x.kind === "photo" || x.kind === "segments");
  const g = t?.segments?.[0]; // Phase 56: engineering v2: the first segment's own chips
  return g ? `${g.title}: ${g.chips.slice(0, 2).join(" · ")}` : t?.lead?.headline ?? t?.caption ?? null;
}

export function InPlaceSections({ c, getY, getTop, scrollTo, title, hint }: { c: College; getY: () => number; getTop: () => number; scrollTo: (y: number) => void; title: string; hint: string }) {
  const { colors } = useTheme();
  const stories = shownStories(c);
  const sections = useMemo(() => toSections(stories, c).map((s) => ({ ...s, tabs: s.tabs.filter((t) => t.kind !== "end") })).filter((s) => s.tabs.length), [stories, c]);
  const [open, setOpen] = useState<string | null>(null);
  const saved = useRef(0);
  // every section's words come early (a few small requests), so a tapped card shows its tabs at once (Q-492)
  useEffect(() => { stories.forEach((s, i) => { if (s.lazy) setTimeout(() => void loadSection(c.id, s.key), 120 * i); }); }, [c.id]); // eslint-disable-line react-hooks/exhaustive-deps
  const close = () => { setOpen(null); const y = saved.current; requestAnimationFrame(() => scrollTo(y)); };
  return <View testID="college-inplace" style={styles.list}>
    <View style={{ gap: 2 }}>
      <T variant="headline">{title}</T>
      <T variant="caption" tone="tertiary">{hint}</T>
    </View>
    {sections.map((sec) => sec.key === open
      ? <View key={sec.key} onLayout={(e) => scrollTo(Math.max(0, getTop() + e.nativeEvent.layout.y - 8))}>
        <CollegesBoundary where={`inplace-${sec.key}`}><OpenCard c={c} sec={sec} onClose={close} /></CollegesBoundary>
      </View>
      : <PressScale key={sec.key} testID={`college-section-${sec.key}`} accessibilityRole="button" accessibilityLabel={`${sec.title} kholo`}
        onPress={() => { tapFeedback(); saved.current = getY(); setOpen(sec.key); }} style={[styles.row, { backgroundColor: colors.glassTop, borderColor: colors.border }]}>
        <View style={[styles.icon, { borderColor: colors.border }]}><Icon name={ICON[sec.key] ?? "info"} size={18} color={colors.text} /></View>
        <View style={styles.flex}>
          <T variant="label" numberOfLines={1}>{sec.title}</T>
          {preview(sec) ? <T testID={`college-section-${sec.key}-preview`} variant="caption" tone="secondary" numberOfLines={2}>{preview(sec)}</T> : null}
        </View>
        <T variant="caption" tone="tertiary">{sec.tabs.length > 1 ? `${sec.tabs.length} tabs` : ""}</T>
        <Icon name="chevronRight" size={16} color={colors.textSecondary} />
      </PressScale>)}
  </View>;
}

function OpenCard({ c, sec, onClose }: { c: College; sec: Section; onClose: () => void }) {
  const win = useWindowDimensions();
  const W = win.width - 2 * space.lg, H = pageH(win.height);
  const [page, setPage] = useState(0);
  const list = useRef<FlatList>(null);
  const pan = useRef(PanResponder.create({
    onMoveShouldSetPanResponder: (_, g) => g.dy > 12 && Math.abs(g.dy) > Math.abs(g.dx),
    onPanResponderRelease: (_, g) => { if (g.dy > 50) onClose(); },
  })).current;
  const at = useRef(0);
  const go = (i: number) => { const n = Math.max(0, Math.min(sec.tabs.length - 1, i)); list.current?.scrollToIndex({ index: n, animated: true }); at.current = n; setPage(n); };
  const goRef = useRef(go);
  goRef.current = go;
  // Phase 56 (iteration_77): on web a mouse / finger drag pages the card too (native: the FlatList's own paging swipe)
  const drag = useRef(PanResponder.create({
    onMoveShouldSetPanResponderCapture: (_, g) => Math.abs(g.dx) > 12 && Math.abs(g.dx) > Math.abs(g.dy) * 1.5,
    onPanResponderTerminationRequest: () => false,
    onPanResponderRelease: (_, g) => { if (g.dx < -40) goRef.current(at.current + 1); else if (g.dx > 40) goRef.current(at.current - 1); },
  })).current;
  return <Animated.View entering={FadeIn.duration(110)} testID="college-inplace-card" style={[styles.card, { borderColor: S.chipRim, backgroundColor: S.bg }]}>
    <View {...pan.panHandlers} testID="college-inplace-bar" style={[styles.bar, { backgroundColor: S.panel, borderColor: S.chipRim }]}>
      <View style={[styles.handle, { backgroundColor: S.chipRim }]} />
      <T testID="college-inplace-title" variant="label" numberOfLines={1} style={[styles.flex, { color: S.palette.text }]}>{sec.title}</T>
      <View style={styles.dots}>{sec.tabs.map((t, i) => <Pressable key={t.id} testID={`college-inplace-dot-${i}`} onPress={() => go(i)} hitSlop={DOT_SLOP} accessibilityRole="button" accessibilityLabel={`Tab ${i + 1}`}
        style={styles.dotHit}><View style={[styles.dot, { backgroundColor: i === page ? S.palette.text : S.chipRim }]} /></Pressable>)}</View>
      <PressScale testID="college-inplace-close" onPress={() => { tapFeedback(); onClose(); }} accessibilityRole="button" accessibilityLabel="Band karo" style={styles.x}>
        <Icon name="close" size={18} color={S.palette.text} />
      </PressScale>
    </View>
    <View testID="college-inplace-pager" {...(Platform.OS === "web" ? drag.panHandlers : {})}>
    <FlatList ref={list} data={sec.tabs} horizontal pagingEnabled showsHorizontalScrollIndicator={false} keyExtractor={(t) => t.id}
      getItemLayout={(_, i) => ({ length: W, offset: W * i, index: i })} initialNumToRender={2} windowSize={3}
      onMomentumScrollEnd={(e) => { at.current = Math.round(e.nativeEvent.contentOffset.x / W); setPage(at.current); }}
      renderItem={({ item, index }) => <View testID={index === page ? "college-inplace-page" : undefined} style={{ width: W, height: H }}>
        <CollegesBoundary where={`inplace-${item.id}`}><TabView tab={item} c={c} box={{ width: W, top: 8, bottom: 8, active: index === page }} fade={false} onClose={onClose} /></CollegesBoundary>
      </View>} />
    </View>
  </Animated.View>;
}

const styles = StyleSheet.create({
  list: { gap: space.sm },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 64, paddingHorizontal: space.md, paddingVertical: 10, borderRadius: 18, borderWidth: 1 },
  icon: { width: 36, height: 36, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  flex: { flex: 1, minWidth: 0 },
  card: { borderRadius: 24, borderWidth: 1, overflow: "hidden" },
  bar: { height: BAR, flexDirection: "row", alignItems: "center", gap: 10, paddingLeft: 16, paddingRight: 6, borderBottomWidth: 1 },
  handle: { position: "absolute", top: 5, alignSelf: "center", left: "50%", marginLeft: -18, width: 36, height: 4, borderRadius: 2 },
  dots: { flexDirection: "row" },
  dotHit: { width: 16, height: 44, alignItems: "center", justifyContent: "center" }, // Phase 53: 16 + 2 × 14 slop = a 44 × 44 touch area
  dot: { width: 7, height: 7, borderRadius: 4 },
  x: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
});
