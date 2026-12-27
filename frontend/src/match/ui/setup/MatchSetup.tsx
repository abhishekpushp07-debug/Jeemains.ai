// Phase 94a (REQ-9401..9413): Match setup: subject chips -> chapters by class -> level -> Play. Home's look (the opaque
// luminous backdrop, glass tiles and cards), chapters from the app's cached syllabus, levels from src/match/state/levels.
import { AfterPaint } from "@/src/kit/AfterPaint";
import { useLocalSearchParams, useRouter } from "expo-router";
import { SELECTED_KEY, usePortal } from "@/src/match/state/portal";
import { RESTING_NOTE } from "@/src/match/ui/portal/PortalRings";
import { ResumePrompt } from "@/src/match/ui/portal/ResumePrompt";
import { flushEvents } from "@/src/match/state/events";
import { HistoryCard } from "./History";
import { DuelDock, DuelInbox } from "@/src/match/ui/duel/DuelEntries";
import { GroupDock } from "@/src/match/ui/group/GroupEntries";
import { ReviseEntry } from "./ReviseEntry";
import { FeelSettings, FirstGuide } from "./FirstGuide";
import { storage } from "@/src/utils/storage";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlassError } from "@/src/kit/WaterKit";
import { WorldScreen } from "@/src/match/ui/World";
import { type CatalogChapter, loadCatalog } from "@/src/match/state/api";
import { useLevels } from "@/src/match/state/levels";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { loadSyllabus } from "@/src/witcards/data";
import { Loading } from "@/src/witcards/Page";
import { SubjectSection, TextPill } from "./ChapterList";
import { LevelDock } from "./LevelDock";
import { SubjectTabs } from "./SubjectChips";
import { chaptersOf, defaultLevel, EXAM_SUBJECTS, type MatchSubjectId, parseSubjects, SUBJECT, type Syllabus } from "./subjects";

export function MatchSetup() {
  return <WorldScreen testID="match-setup"><Setup /></WorldScreen>; // 94c: the exam's world, its palette for everything inside
}

const MAX_ROUND_CHAPTERS = 5; // the server's limit per round (features/match/multi.py MAX_CHAPTERS)
const PREFIX: Record<string, string> = { "jee-phy-": "physics", "jee-chem-": "chemistry", "jee-math": "maths" };

function Setup() {
  const { subject, chapter } = useLocalSearchParams<{ subject?: string; chapter?: string }>(); // REQ-9505: deep links preselect
  const portal = usePortal(usePrefs().exam === "NEET" ? "NEET" : "JEE");
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const { colors } = useTheme();
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const ids = EXAM_SUBJECTS[exam];
  const [syl, setSyl] = useState<Syllabus | null | undefined>(undefined);
  const [tick, setTick] = useState(0); // Phase 109 (REQ-10902): Retry
  // Phase 104 (REQ-10416..10418, 10427): one active subject tab at a time; chapters chosen under other tabs stay chosen
  const [active, setActive] = useState<MatchSubjectId>(() => EXAM_SUBJECTS[exam][0]);
  const [seenTabs, setSeenTabs] = useState<MatchSubjectId[]>([]); // tabs opened once stay mounted (hidden), so going back is instant
  const [picked, setPicked] = useState<Set<string>>(() => new Set());
  const [level, setLevel] = useState(1);
  const [dockH, setDockH] = useState(220);
  const { levels, ready } = useLevels();
  const [cat, setCat] = useState<Record<string, CatalogChapter> | null>(null);
  useEffect(() => { void flushEvents(); }, []); // REQ-9511: queued offline events go out when setup opens online
  useEffect(() => { let live = true; void loadCatalog().then((c) => { if (live) setCat(c); }); return () => { live = false; }; }, []);

  useEffect(() => { // the exam's syllabus; a stale reply never lands on another exam
    let live = true;
    setSyl(undefined);
    void loadSyllabus(exam).then((v) => { if (live) setSyl(v); });
    return () => { live = false; };
  }, [exam, tick]);
  useEffect(() => { // REQ-9402 / 10427: ?subject= (or the ?chapter='s subject) opens its tab; without them, the exam's first subject
    const fromChapter = chapter ? (Object.entries(PREFIX).find(([k]) => chapter.startsWith(k))?.[1] ?? null) : null;
    const pre = parseSubjects(subject ?? fromChapter ?? undefined, exam);
    const first = pre[0] ?? EXAM_SUBJECTS[exam][0];
    setActive(first);
    setSeenTabs([first]);
    setPicked(new Set(chapter ? [chapter] : [])); // an unknown / "Coming soon" chapter drops out of `chosen` by itself
  }, [subject, chapter, exam]);

  const bySubject = useMemo(() => Object.fromEntries(ids.map((id) => [id, chaptersOf(syl ?? null, id)])) as Record<MatchSubjectId, ReturnType<typeof chaptersOf>>, [ids, syl]);
  const names = useMemo(() => Object.fromEntries(ids.flatMap((id) => bySubject[id].flatMap((c) => c.chapters.map((ch) => [ch.id, ch.name])))), [ids, bySubject]);
  // REQ-9436: a chapter the catalog lists with 0 sets (or doesn't list) is "Coming soon"; with no catalog at all, nothing is blocked
  const soon = useMemo(() => (cat ? new Set(Object.values(names).length ? Object.keys(names).filter((id) => !(cat[id]?.set_count > 0)) : []) : new Set<string>()), [cat, names]);
  const order = useMemo(() => ids.flatMap((id) => bySubject[id].flatMap((c) => c.chapters.map((ch) => ch.id))).filter((id) => !soon.has(id)), [ids, bySubject, soon]); // every tab's chapters
  const chosen = useMemo(() => order.filter((id) => picked.has(id)), [order, picked]);
  const levelOf = useMemo(() => Object.fromEntries(Object.entries(levels).map(([k, v]) => [k, v.level])), [levels]);
  const key = chosen.join(",");
  useEffect(() => { if (key) void storage.setItem(SELECTED_KEY, JSON.stringify(key.split(",").slice(0, 6))); }, [key]); // REQ-9509: Home prefetches these
  const def = useMemo(() => defaultLevel(key ? key.split(",") : [], levels, names), [key, levels, names]);
  useEffect(() => { if (ready && def) setLevel(def.level); }, [ready, def]); // REQ-9407/9408: a new selection, a new default

  const toggle = useCallback((id: string) => setPicked((p) => { const n = new Set(p); if (n.has(id)) n.delete(id); else n.add(id); return n; }), []);
  const of = useCallback((id: MatchSubjectId) => bySubject[id].flatMap((c) => c.chapters.map((ch) => ch.id)).filter((x) => !soon.has(x)), [bySubject, soon]);
  const allOf = useCallback((id: MatchSubjectId) => setPicked((p) => new Set([...p, ...of(id)])), [of]);
  const clearOf = useCallback((id: MatchSubjectId) => { const gone = new Set(of(id)); setPicked((p) => new Set([...p].filter((x) => !gone.has(x)))); }, [of]);
  // Q-10405: once the first tab has painted and the page is idle, the other tabs mount one by one (hidden), so a switch
  // only shows an already-built list
  useEffect(() => {
    const missing = syl ? ids.find((id) => !seenTabs.includes(id)) : undefined;
    if (!missing) return;
    const g = globalThis as { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number; cancelIdleCallback?: (h: number) => void };
    let h: number | undefined;
    const go = () => setSeenTabs((s) => (s.includes(missing) ? s : [...s, missing]));
    const t = setTimeout(() => { if (g.requestIdleCallback) h = g.requestIdleCallback(go, { timeout: 1500 }); else go(); }, 900);
    return () => { clearTimeout(t); if (h !== undefined) g.cancelIdleCallback?.(h); };
  }, [syl, ids, seenTabs]);
  const pickTab = useCallback((id: MatchSubjectId) => { setActive(id); setSeenTabs((t) => (t.includes(id) ? t : [...t, id])); }, []);
  const counts = useMemo(() => Object.fromEntries(ids.map((id) => [id, of(id).filter((x) => picked.has(x)).length])) as Record<MatchSubjectId, number>, [ids, of, picked]);
  // play carries every subject with a chosen chapter (in the exam's order); with none chosen, the active tab
  const subjects = useMemo(() => { const s = ids.filter((id) => counts[id] > 0); return s.length ? s : [active]; }, [ids, counts, active]);
  const activeAll = of(active), activeOn = counts[active] ?? 0;
  const play = (revise = false) => router.push({ pathname: "/match/play", params: { exam, subjects: subjects.join(","), chapter_ids: chosen.join(","), level: String(level), names: JSON.stringify(Object.fromEntries(chosen.slice(0, 5).map((id) => [id, names[id]]))), ...(revise ? { revise: "1" } : {}) } }); // 98b: revise
  const ceil = chosen.length && cat ? Math.max(...chosen.map((id) => cat[id]?.content_ceiling ?? 100)) : 100;
  const back = () => (router.canGoBack() ? router.back() : router.replace("/home"));

  const pad = width >= 400 ? 20 : 16;
  const inner = Math.min(width, 600) - 2 * pad;
  return (
    <>
      <ScrollView testID="match-scroll" showsVerticalScrollIndicator={false}
        contentContainerStyle={[styles.body, { paddingTop: insets.top + 10, paddingBottom: dockH + 20, paddingHorizontal: pad }]}>
        <View style={styles.head}>
          <RoundButton testID="match-back" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
          <View style={{ flex: 1 }}>
            <T variant="eyebrow" style={{ color: colors.textTertiary }}>{`${exam} · MATCH`}</T>
            <T testID="match-title" variant="display" accessibilityRole="header">Match</T>
          </View>
        </View>
        <T variant="callout" tone="secondary" style={styles.lead}>Join each formula with its facts. Pick your chapters, then a level.</T>
        {portal.state === "resting" ? <GlassCard radius={22} style={styles.empty}><T testID="match-resting" variant="callout" tone="secondary">{`${RESTING_NOTE}. Chapters saved on this phone still play offline (Practice · not scored).`}</T></GlassCard> : null}
        <SubjectTabs ids={ids} active={active} counts={counts} onPick={pickTab} width={inner} />
        {/* Phase 106 part 2: the screen's heavy parts render in time slices after its first frame (AfterPaint) */}
        <AfterPaint>
          <DuelInbox title={names[chosen[0]] ?? "Match duel"} />{/* phase 96b: duel invites + friends playing now */}
          <HistoryCard chosen={chosen} names={names} />{/* REQ-9506 */}
          <FeelSettings />{/* Phase 113: haptics (on) and sounds (off by default) */}
        </AfterPaint>
        <View style={styles.bar}>
          <T testID="match-count" variant="label" style={{ flex: 1, color: colors.text }}>{`${chosen.length} of ${order.length} chapters`}</T>
          {/* phase 104: Select all / Clear act on the active tab only; the count line covers every tab */}
          <TextPill testID="match-select-all" label="Select all" a11y={`Select all ${SUBJECT[active].name} chapters`} onPress={() => allOf(active)} off={!activeAll.length || activeOn === activeAll.length} />
          <TextPill testID="match-clear-all" label="Clear" a11y={`Clear ${SUBJECT[active].name} chapters`} onPress={() => clearOf(active)} off={!activeOn} />
        </View>
        {syl === undefined ? <Loading testID="match-loading" /> : syl === null ? (
          <GlassError textTestID="match-offline" text="Internet nahi mil raha. Net check karke Retry dabao." retry={{ label: "Retry", testID: "match-retry", onPress: () => setTick((t) => t + 1) }} />
        ) : <AfterPaint>{seenTabs.map((id) => ( // only the active tab shows; opened tabs stay mounted underneath (display none), so a switch is cheap
          <View key={id} style={id === active ? null : styles.hidden}>
            <SubjectSection id={id} classes={bySubject[id]} picked={picked} levels={levelOf} soon={soon} onToggle={toggle} onAll={allOf} onClear={clearOf} head={false} />
          </View>
        ))}</AfterPaint>}
      </ScrollView>
      <ResumePrompt where="setup" />
      <LevelDock level={level} onLevel={setLevel} count={chosen.length} onPlay={() => play()} onHeight={setDockH} extra={<><ReviseEntry chosen={chosen} onStart={() => play(true)} /><DuelDock chosen={chosen} level={level} title={names[chosen[0]] ?? "Match duel"} /><GroupDock chosen={chosen} level={level} title={names[chosen[0]] ?? "Match"} /></>}
        max={MAX_ROUND_CHAPTERS}
        note={chosen.length > MAX_ROUND_CHAPTERS ? `One round plays up to ${MAX_ROUND_CHAPTERS} chapters: ${chosen.length} are chosen.` : level > ceil ? `Highest level for now: L ${ceil}. Above it you play L ${ceil} content at your level's pace.` : def?.note ?? "Each chapter remembers your level."} />
      <FirstGuide />{/* after the dock: the guide sits on top of it (iteration 97) */}
    </>
  );
}

const styles = StyleSheet.create({
  body: { gap: 16, width: "100%", maxWidth: 600, alignSelf: "center" },
  head: { flexDirection: "row", alignItems: "center", gap: 12 },
  lead: { marginTop: -6 },
  bar: { flexDirection: "row", alignItems: "center", gap: 8 },
  empty: { padding: 18 },
  hidden: { display: "none" },
});
