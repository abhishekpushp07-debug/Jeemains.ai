// Phase 61 (REQ-1268): Important, its own static route: the subject's saved cards in the Phase 59 Inshorts + Tinder deck.
// Chapter cards are read in Chapter Stories (/chapter-stories/[id]); /cards/[id] is the pre-Phase-59 viewer again.
// Phase 62-UI (REQ-1292..1294): segmented subject tabs with saved counts and a sliding glossy blood-red tab line; the
// deck switches in place (?subject= kept in sync); blood-red card look; an empty subject offers "Open chapters".
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Pressable, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useReducedMotion, useSharedValue, withSpring, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { DeckRise } from "@/src/kit/motion2";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { Image } from "expo-image";
import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { Icon } from "@/src/icons/Icon";
import { fonts, useTheme } from "@/src/theme";
import { CardFace, deckTextH, stripFace } from "@/src/witcards/CardFace";
import { loadCounts, loadImportant, loadSyllabus, subjectChapters, useMarks, WitCard } from "@/src/witcards/data";
import { Balloon, BLOOD, BloodGloss, bloodInk } from "@/src/witcards/Balloon";
import { DropletLens, LiquidMaterial } from "@/src/glass/liquid";
import { Deck } from "@/src/witcards/Deck";
import { fitCard } from "@/src/witcards/fit";
import { faceSpec } from "@/src/keyfact/fit";
import { PowerSheet } from "@/src/witcards/PowerSheet";
import { Loading, Page } from "@/src/witcards/Page";
import { OFFLINE_CARDS } from "@/app/chapter/[id]";
import { GlassError } from "@/src/kit/WaterKit";

type Sid = keyof typeof SUBJECTS;
// short names people (and old links) use for ?subject=; the subject ids themselves are physics / chemistry / mathematics / biology
const SUBJECT_ALIAS: Record<string, Sid> = { maths: "mathematics", math: "mathematics", chem: "chemistry", phy: "physics", bio: "biology" };
type Seg = { id: Sid; label: string };
const PHY: Seg = { id: "physics", label: "Physics" }, CHEM: Seg = { id: "chemistry", label: "Chemistry" };
// the exam's own subjects: JEE Physics · Chemistry · Maths, NEET Physics · Chemistry · Biology
const SEGS: Record<"JEE" | "NEET", Seg[]> = { JEE: [PHY, CHEM, { id: "mathematics", label: "Maths" }], NEET: [PHY, CHEM, { id: "biology", label: "Biology" }] };
// a subject not opened yet counts its saved ids by the card id's subject prefix (wc-phy11-…, wc-chem11-…, wc-math12-…, wc-bio11-…)
const PREFIX: Record<Sid, RegExp> = { physics: /^wc-phy/, chemistry: /^wc-chem/, mathematics: /^wc-math/, biology: /^wc-bio/ };
const SEG_H = 60;

export default function ImportantPage() {
  const { subject: rawSubject } = useLocalSearchParams<{ subject?: string }>();
  const subject = SUBJECT_ALIAS[String(rawSubject ?? "").toLowerCase()] ?? rawSubject; // ?subject=maths -> mathematics
  const router = useRouter();
  const { exam, ready } = usePrefs();
  const { width, height: winH } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { fav_cards, toggleCard, markSeen } = useMarks();
  const [cards, setCards] = useState<WitCard[] | null>(null);
  const [glyphs, setGlyphs] = useState<Record<string, string>>({});
  const [offline, setOffline] = useState(false);
  const [names, setNames] = useState<Record<string, string>>({});
  const [pool, setPool] = useState<Partial<Record<Sid, string[]>>>({}); // each opened subject's card ids (exact counts)
  const ex = exam ?? "JEE";
  const segs = SEGS[ex];
  // a ?subject= outside the current exam falls back to Physics (once the saved exam is known)
  const sid = isSubjectId(subject) && (!ready || segs.some((g) => g.id === subject)) ? subject : "physics";
  const [hueOf, setHueOf] = useState(() => subjectHueKey(SUBJECTS[sid].name)); // Phase 34c: the card's faint glass tint
  const hue = useHues()[hueOf];
  const [at, setAt] = useState(0);
  useEffect(() => {
    let alive = true; // a quick tab switch: only the last subject's load lands
    setHueOf(subjectHueKey(SUBJECTS[sid].name));
    setCards(null); setAt(0);
    void Promise.all([loadSyllabus(ex), loadCounts(ex)]).then(async ([syl, counts]) => {
      const all = (["Class 11", "Class 12"] as const).flatMap((c) => subjectChapters(syl, SUBJECTS[sid].name, c).flatMap((b) => b.chapters));
      const r = await loadImportant(ex, all, counts);
      if (!alive) return;
      setGlyphs(r.glyphs); setCards(r.cards); setOffline(false);
      setPool((p) => ({ ...p, [sid]: r.cards.map((c) => c.id) }));
      setNames(Object.fromEntries(all.flatMap((ch) => ch.subtopics ?? []).map((t) => [t.id, t.name]))); // full ids: short keys repeat across chapters
    });
    return () => { alive = false; };
  }, [sid, ex]);
  const [boxH, setBoxH] = useState(0);
  const [power, setPower] = useState<WitCard | null>(null);
  // the deck follows the marks (un-starring here removes the card)
  const shown = useMemo(() => (cards ?? []).filter((c) => fav_cards.includes(c.id)), [cards, fav_cards]);
  const saved = useMemo(() => {
    const fav = new Set(fav_cards);
    return Object.fromEntries(segs.map(({ id }) => [id, pool[id] ? pool[id]!.filter((x) => fav.has(x)).length : fav_cards.filter((x) => PREFIX[id].test(x)).length])) as Record<Sid, number>;
  }, [fav_cards, pool, segs]);
  const cardW = Math.min(width - 32, 560);
  const cardH = Math.max(360, (boxH || winH - 111 - SEG_H - insets.bottom - 8) - 64);
  // Phase 61 (REQ-1270): the face shows the title + gist (<= 160 chars), never a cut core; the full core is "More"
  const fits = useMemo(() => shown.map((c) => {
    // Phase 76 v2: a gist face is only a slim strip, so the title + gist get the room it leaves (deckTextH)
    const f = fitCard({ title: c.title, core: c.gist || c.core }, cardW, deckTextH(c, cardH), c.gist ? 5 : 4, !!stripFace(c));
    return c.gist ? { ...f, more: c.core } : f;
  }), [shown, cardW, cardH]);
  useEffect(() => { if (shown.length && at > shown.length - 1) setAt(shown.length - 1); }, [shown.length, at]); // keep the place in a shorter deck
  // REQ-190: the card on screen, the first one too, counts as seen after 2 s.
  const current = shown[at]?.id;
  useEffect(() => {
    if (!current) return;
    const t = setTimeout(() => markSeen(current), 2000);
    return () => clearTimeout(t);
  }, [current, markSeen]);
  // Phase 59 (REQ-1243): the figures 2 cards ahead are fetched before they are needed (code-drawn ones need nothing)
  // Phase 76 (REQ-7614): key-fact faces are drawn live, so their images are never fetched ahead
  useEffect(() => { shown.slice(at + 1, at + 3).forEach((c) => { if (c.figure?.url && !faceSpec(c.figure)) void Image.prefetch(c.figure.url); }); }, [at, shown]);
  const render = useCallback((i: number, active: boolean) => {
    const item = shown[i];
    return item ? <CardFace card={item} glyphs={glyphs} subtopic={names[item.subtopic_id] ?? names[item.subtopic_key]} w={cardW} h={cardH} hue={hue} index={i} total={shown.length} active={active} fit={fits[i]} /> : null;
  }, [shown, glyphs, names, cardW, cardH, hue, fits]);
  const top = shown[at];
  const starred = !!top && fav_cards.includes(top.id);
  const actions = top ? <>
    <Balloon testID="witcard-important" icon="star" label="Important" on={!!starred} hue={hue} onPress={() => toggleCard(top.id)} pop />
    <Balloon testID="witcard-power" icon="bolt" label="Power" hue={hue} dot={!!fits[at]?.more} onPress={() => setPower(top)} />
  </> : null;
  const pick = (id: Sid) => { if (id !== sid) router.setParams({ subject: id }); };

  return (
    <Page wash="water" testID="cards-page" title="Important" subtitle={shown.length ? `${at + 1} / ${shown.length}` : undefined} scroll={false}>
      <SegTabs segs={segs} sid={sid} saved={saved} onPick={pick} small={width < 370} />
      {/* Phase 59: n / N (header) plus a thin progress line */}
      <View testID="cards-progress" style={[styles.track, { backgroundColor: hue.wash }]}>
        <View style={[styles.fill, { backgroundColor: hue.stroke, width: `${shown.length ? ((at + 1) / shown.length) * 100 : 0}%` }]} />
      </View>
      {cards === null ? <View style={{ paddingHorizontal: 16 }}><Loading testID="cards-loading" shape="deck" /></View> : offline ? (
        <GlassError textTestID="cards-offline" text={OFFLINE_CARDS} style={{ marginHorizontal: 16 }} />
      ) : !shown.length ? (
        <View testID="important-empty" style={styles.empty}>
          <T variant="callout" style={{ textAlign: "center" }}>Koi card Important nahi. Card par Important dabao, yahan milega.</T>
          <Pressable testID="important-empty-open" accessibilityRole="button" accessibilityLabel={`Open ${SUBJECTS[sid].name} chapters`} onPress={() => router.push(`/subject/${sid}`)}
            style={({ pressed }) => [styles.open, { opacity: pressed ? 0.88 : 1, transform: [{ scale: pressed ? 0.98 : 1 }] }]}>
            <BloodGloss />
            <T variant="label" style={styles.openText}>Open chapters</T>
            <View><Icon name="chevronRight" size={16} color="#FFFFFF" /></View>
          </Pressable>
        </View>
      ) : (
        <View testID="witcard-deck-box" style={[styles.deckBox, { paddingBottom: insets.bottom + 8 }]} onLayout={(e) => setBoxH(e.nativeEvent.layout.height - insets.bottom - 16)}>
          <DeckRise style={styles.center}><Deck n={shown.length} at={Math.min(at, Math.max(0, shown.length - 1))} onAt={setAt} w={cardW} h={cardH} hue={hue} render={render} actions={actions} /></DeckRise>
        </View>
      )}
      <PowerSheet card={power} more={power ? fits[shown.indexOf(power)]?.more : undefined} onClose={() => setPower(null)} />
      <View style={{ height: 4 }} />
    </Page>
  );
}

/** Phase 62-UI (REQ-1292, REQ-1293): the exam's subjects (JEE: Maths, NEET: Biology) with saved counts; a glossy blood-red line
 *  as wide as the active label slides under it (still with Reduce Motion). */
function SegTabs({ segs, sid, saved, onPick, small }: { segs: Seg[]; sid: Sid; saved: Record<Sid, number>; onPick: (id: Sid) => void; small: boolean }) {
  const { colors, scheme } = useTheme();
  const ink = bloodInk(scheme);
  const still = useReducedMotion();
  const segX = useRef<Partial<Record<Sid, number>>>({});
  const segW = useRef<Partial<Record<Sid, number>>>({});
  const bx = useSharedValue(0), bw = useSharedValue(0); // Phase 63b: the droplet lens behind the active tab
  const lab = useRef<Partial<Record<Sid, { x: number; w: number }>>>({});
  const [laid, setLaid] = useState(0); // bumps when a tab or label is measured
  const x = useSharedValue(0), w = useSharedValue(0);
  useEffect(() => {
    const s = segX.current[sid], l = lab.current[sid];
    if (s === undefined || !l) return;
    const tx = s + l.x, cw = segW.current[sid] ?? 0;
    if (still || !w.get()) { x.set(tx); w.set(l.w); bx.set(s + 3); bw.set(Math.max(0, cw - 6)); return; }
    const e = { duration: 280, easing: Easing.out(Easing.cubic) };
    x.set(withTiming(tx, e)); w.set(withTiming(l.w, e));
    bx.set(withSpring(s + 3, { damping: 20, stiffness: 300, mass: 0.8 })); bw.set(withTiming(Math.max(0, cw - 6), e));
  }, [sid, laid, still, x, w, bx, bw]);
  const lens = useAnimatedStyle(() => ({ width: bw.get(), opacity: bw.get() ? 1 : 0, transform: [{ translateX: bx.get() }] }));
  const line = useAnimatedStyle(() => ({ width: w.get(), opacity: w.get() ? 1 : 0, transform: [{ translateX: x.get() }] }));
  return (
    <View testID="important-segs" accessibilityRole="tablist" style={[styles.segs, { borderColor: colors.border }]}>
      <LiquidMaterial radius={16} />
      <Animated.View testID="important-seg-lens" pointerEvents="none" style={[styles.segLens, lens]}><DropletLens deep radius={13} style={StyleSheet.absoluteFill} /></Animated.View>
      {segs.map(({ id, label }) => {
        const on = id === sid;
        return (
          <Pressable key={id} testID={`important-seg-${id}`} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={`${SUBJECTS[id].name}, ${saved[id]} saved`}
            onPress={() => onPick(id)} onLayout={(e) => { segX.current[id] = e.nativeEvent.layout.x; segW.current[id] = e.nativeEvent.layout.width; setLaid((n) => n + 1); }} style={styles.seg}>
            <T numberOfLines={1} onLayout={(e) => { const { x: lx, width: lw } = e.nativeEvent.layout; lab.current[id] = { x: lx, w: lw }; setLaid((n) => n + 1); }}
              style={[styles.segLabel, { fontSize: small ? 13 : 14, fontFamily: on ? fonts.semibold : fonts.medium, color: on ? ink : colors.textSecondary }]}>{label}</T>
            <T testID={`important-seg-${id}-count`} variant="caption" numberOfLines={1} style={{ fontSize: 11, lineHeight: 14, color: on ? ink : colors.textTertiary }}>{`${saved[id]} saved`}</T>
          </Pressable>
        );
      })}
      <Animated.View testID="important-seg-line" pointerEvents="none" style={[styles.segLine, line]}><BloodGloss /></Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  deckBox: { flex: 1, paddingTop: 8 },
  track: { height: 3, marginHorizontal: 16, marginTop: 10, borderRadius: 2, overflow: "hidden" },
  fill: { height: 3, borderRadius: 2 },
  center: { flex: 1, alignItems: "center" },
  empty: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 32, gap: 20 },
  open: { minHeight: 48, paddingHorizontal: 22, borderRadius: 24, overflow: "hidden", flexDirection: "row", alignItems: "center", gap: 6, borderWidth: 1, borderColor: BLOOD.deep },
  openText: { color: "#FFFFFF", fontFamily: fonts.semibold },
  segs: { height: SEG_H - 8, marginHorizontal: 16, marginTop: 4, flexDirection: "row", borderRadius: 16, borderWidth: StyleSheet.hairlineWidth },
  seg: { flex: 1, minHeight: 44, alignItems: "center", justifyContent: "center", gap: 1, paddingBottom: 4 },
  segLabel: { lineHeight: 18, letterSpacing: -0.1 },
  segLens: { position: "absolute", left: 0, top: 3, bottom: 3 },
  segLine: { position: "absolute", left: 0, bottom: 3, height: 3, borderRadius: 2, overflow: "hidden" },
});
