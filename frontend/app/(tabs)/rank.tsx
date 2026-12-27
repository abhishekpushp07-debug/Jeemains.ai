// The Rank tab in the reference app's own look (Phase 27, REQ-670–676): one fixed black page in light and in every dark depth —
// the rule title, the serif title, Meri details, the six jewel tiles, the open tool below them, the notes.
// Every tool works for JEE Main: RANK WORLD, CUT OFF and COLLEGE WORLD (Phase 28), TARGET MARKS, COLLEGE COMPARE and
// DREAM COLLEGE (Phase 29), ported from the reference. Other exams inside the tools say "Jald aa raha hai". NEET shows
// its placeholder.
// Home's Rank cards open /rank?tool=world|cutoff|target.
import { TopButtons } from "@/src/nav/TopButtons"; // 120b (REQ-12016)
import { AfterPaint } from "@/src/kit/AfterPaint";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useFocusEffect, useLocalSearchParams } from "expo-router";
import { setStatusBarStyle } from "expo-status-bar";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { T } from "@/src/jl/components/ui";
import { MotionWhile, ScreenMotion } from "@/src/jl/motion";
import { PaletteContext, rankColors as colors, space } from "@/src/jl/theme";
import { ACCENTS, AccentContext } from "@/src/jl/rank/accent";
import { getMeta, Meta } from "@/src/jl/rank/api";
import { CollegeWorld } from "@/src/jl/rank/CollegeWorld";
import { Cutoff } from "@/src/jl/rank/Cutoff";
import { useShortlist } from "@/src/jl/rank/shortlist";
import { useCompareColleges } from "@/src/jl/rank/colleges";
import { Compare } from "@/src/jl/rank/Compare";
import { TargetMarks } from "@/src/jl/rank/TargetMarks";
import { DreamPanel } from "@/src/jl/dream/DreamPanel";
import { recordScore, setDreamAccount, useDreams } from "@/src/jl/dream/store";
import { DreamCheerHost } from "@/src/jl/dream/DreamCheer";
import { useWho } from "@/src/duel/api";
import { useRankDetails } from "@/src/rank/details";
import { RuleTitle } from "@/src/jl/rank/controls";
import { NeetCutoff, NeetWorld } from "@/src/jl/rank/Neet";
import { StateQuotaSection } from "@/src/jl/rank/StateQuota";
import type { NeetFocus } from "@/src/jl/rank/neetApi";
import { ProfileBar } from "@/src/jl/rank/ProfileBar";
import { Handover, RankWorld } from "@/src/jl/rank/RankWorld";
import type { XExam } from "@/src/jl/rank/xApi";
import { Tool, ToolGrid } from "@/src/jl/rank/ToolGrid";
import { SERIF } from "@/src/jl/rank/tones";
import { Screen } from "@/src/layout/Screen";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { usePrefs } from "@/src/prefs/PrefsProvider";

const LINK: Record<string, Tool> = { world: "rank", cutoff: "cutoff", target: "target", college: "college" }; // college: Phase 32 "Branch Dream Rank mein set karo"
let lastTool: Tool = "rank"; // the open tool survives tab switches
let lastNeet: Tool = "cutoff"; // Phase 50: NEET's open tool (Cut off or College world)

export default function RankTab() {
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { exam } = usePrefs();
  const { tool: link, exam: linkExam, at: linkAt, college: linkCollege, quota: linkQuota, category: linkCat, branch: linkBranch } = useLocalSearchParams<{ branch?: string; tool?: string; exam?: string; at?: string; college?: string; quota?: string; category?: string }>();
  // Phase 39b: a College cover's Cut off / Branch Dream hands its college over (exam + that exam's Rank id)
  // Phase 56 (REQ-1228): an engineering v2 cut-off row also hands over its branch and category
  const focus = useMemo(() => (linkCollege ? { exam: linkExam ?? "jee", key: String(linkCollege), at: Number(linkAt) || Date.now(), ...(linkBranch ? { branch: String(linkBranch), category: linkCat ? String(linkCat) : undefined } : {}) } : null),
    [linkCollege, linkExam, linkAt, linkBranch, linkCat]);
  // Phase 50: a medical college's closing-rank row hands its MCC institute, quota and category to NEET Cut off
  const neetFocus = useMemo<NeetFocus | null>(() => (linkExam === "neet" && linkCollege ? { id: String(linkCollege), quota: String(linkQuota ?? ""), category: String(linkCat ?? "Open"), at: Number(linkAt) || Date.now() } : null),
    [linkExam, linkCollege, linkQuota, linkCat, linkAt]);
  const [neetTool, setNeetTool] = useState<Tool>(lastNeet);
  useEffect(() => { if (neetFocus) { lastNeet = "cutoff"; setNeetTool("cutoff"); scroll.current?.scrollTo({ y: 0, animated: false }); } }, [neetFocus]);
  useEffect(() => { if (linkExam === "neet" && link === "college") { lastNeet = "college"; setNeetTool("college"); } }, [linkExam, link, linkAt]); // a college's "Apna NEET rank daalo"
  const [tool, setTool] = useState<Tool>(lastTool);
  const [seen, setSeen] = useState<Tool[]>([lastTool]);
  const scroll = useRef<React.ComponentRef<typeof ScrollView>>(null);
  const formTop = useRef(0);
  const scrollY = useRef(0);
  const winH = useWindowDimensions().height;
  const saved = useShortlist(), colleges = useCompareColleges(), dreams = useDreams();
  const who = useWho();
  useEffect(() => { setDreamAccount(who); }, [who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  const { details } = useRankDetails();
  const jee = details.jee; // COMPARE works out marks for Meri details' category, gender, PwD and state
  // Dream score (Phase 29 follow-up): each Meri details save with marks is the student's latest score (an estimate).
  useEffect(() => { const m = Number(jee?.marks); if (details.at && jee?.marks && Number.isFinite(m)) void recordScore(m, details.at); }, [details.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const jeeProfile = { category: jee?.category ?? "GEN", female: !!jee?.female, pwd: !!jee?.pwd, state: jee?.state ?? null } as const;
  const [meta, setMeta] = useState<Meta | null>(null);
  const [seed, setSeed] = useState<(Handover & { at: number }) | null>(null);
  const [collegeAsk, setCollegeAsk] = useState<{ exam: "comedk" | "bitsat" | XExam; marks?: number; at: number } | null>(null); // Phase 30
  useEffect(() => { getMeta().then(setMeta).catch(() => { /* CUT OFF works without the state list; COLLEGE WORLD shows its own retry */ }); }, []);
  const openTool = (t: Tool) => { lastTool = t; setTool(t); setSeen(s => (s.includes(t) ? s : [...s, t])); };
  const tapTool = (t: Tool) => {
    openTool(t);
    if (formTop.current - scrollY.current > winH * 0.62) scroll.current?.scrollTo({ y: Math.max(0, formTop.current - winH * 0.3), animated: true });
  };
  useFocusEffect(useCallback(() => { setStatusBarStyle("light"); return () => setStatusBarStyle("auto"); }, []));
  useEffect(() => {
    if (link && LINK[link]) { openTool(LINK[link]); scroll.current?.scrollTo({ y: 0, animated: false }); }
    if (link === "college" && (linkExam === "comedk" || linkExam === "bitsat" || linkExam === "adv" || linkExam === "wb")) setCollegeAsk({ exam: linkExam, at: Date.now() }); // that exam's pane in front
  }, [link, linkExam, linkAt]);
  const neet = exam === "NEET";
  // Phase 105 (Q-10508): a tool mounts in the task after the tab's first frame (the header and tiles paint first)
  const pane = (t: Tool, node: React.ReactNode) => seen.includes(t) ? <View key={t} style={[styles.tool, tool !== t && styles.hidden]}>
    <AfterPaint><MotionWhile on={tool === t}><AccentContext.Provider value={ACCENTS[t]}>{node}</AccentContext.Provider></MotionWhile></AfterPaint>
  </View> : null;

  return (
    <PaletteContext.Provider value={colors}>
    <ScreenMotion>
    <Screen testID="rank-screen" tab style={{ backgroundColor: colors.custom_rankBg }}>
      <ScrollView ref={scroll} testID="rank-scroll" keyboardShouldPersistTaps="handled" indicatorStyle="white"
        onScroll={e => { scrollY.current = e.nativeEvent.contentOffset.y; }} scrollEventThrottle={64}
        contentContainerStyle={[styles.body, { paddingTop: insets.top + space.lg, paddingBottom: pad }]}>
        <View style={{ gap: 6 }}>
          <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between" }}>
            <View style={{ flex: 1 }}><RuleTitle>Wit Cards · Rank</RuleTitle></View>
            <TopButtons id="rank" size={38} />
          </View>
          <T testID="rank-title" style={styles.title}>Rank & college world</T>
          <T size={12.5} color={colors.muted}>{neet ? "NEET UG 2025 · MCC ke har round ki closing AIR" : "JEE Main 2026 ka data · NTA ke 15,38,468 candidates"}</T>
        </View>
        {neet ? <>
          {/* Phase 50 (REQ-1172): NEET Cut off and NEET College world, the same tiles, forms and cards as JEE */}
          <View testID="rank-neet-grid">
            <ToolGrid value={neetTool} onChange={t => { lastNeet = t; setNeetTool(t); }} saved={0} colleges={0} dreams={0} only={["cutoff", "college"]}
              values={{ cutoff: "college se, har round", college: "rank se colleges" }} />
          </View>
          <View testID="rank-neet-cutoff" style={[styles.tool, neetTool !== "cutoff" && styles.hidden]}>
            <AccentContext.Provider value={ACCENTS.cutoff}><NeetCutoff focus={neetFocus} /></AccentContext.Provider>
          </View>
          {/* Phase 112 (REQ-11202): the State quota 85 % section beside the MCC results */}
          <View style={styles.tool}><StateQuotaSection /></View>
          {neetTool === "college" ? <View testID="rank-neet-world" style={styles.tool}>
            <AccentContext.Provider value={ACCENTS.college}><NeetWorld /></AccentContext.Provider>
          </View> : null}
        </> : <>
          <ProfileBar />
          <View testID="rank-grid" onLayout={e => { formTop.current = e.nativeEvent.layout.y + e.nativeEvent.layout.height + space.lg; }}>
            <ToolGrid value={tool} onChange={tapTool} saved={saved.length} colleges={colleges.length} dreams={dreams.dreams.length} />
          </View>
          {pane("rank", <RankWorld onScore={(m, at) => void recordScore(m, at)} onColleges={h => { setSeed({ ...h, at: Date.now() }); openTool("college"); scroll.current?.scrollTo({ y: 0, animated: false }); }}
            onExam={(exam, marks) => { setCollegeAsk({ exam, marks, at: Date.now() }); openTool("college"); scroll.current?.scrollTo({ y: 0, animated: false }); }} />)}
          {pane("cutoff", <Cutoff states={meta?.states ?? []} onWorld={() => tapTool("rank")} focus={link === "cutoff" ? focus : null} />)}
          {pane("college", <CollegeWorld seed={seed} ask={collegeAsk} onWorld={() => tapTool("rank")} focus={link === "college" ? focus : null} />)}
          {pane("target", <TargetMarks states={meta?.states ?? []} onWorld={() => tapTool("rank")} />)}
          {pane("compare", <Compare onGoCollege={() => openTool("college")} profile={jeeProfile} />)}
          {pane("dream", <DreamPanel onAdd={exam => {
            if (exam === "jee") { tapTool("college"); return; } // JEE Main: as before
            setCollegeAsk({ exam, at: Date.now() }); openTool("college"); scroll.current?.scrollTo({ y: 0, animated: false });
          }} />)}
        </>}
        <View testID="rank-footer" style={{ gap: 4 }}>
          <T size={12} color={colors.muted}>{neet ? "MCC 2025 ke data par. Seats aur cutoff har saal badalte hain." : "2026 ke data par estimate. Asli cutoff har saal badalta hai."}</T>
          {neet ? null : <T size={11.5} color={colors.custom_dim}>Data: NTA JEE Main 2026 result (20 Apr 2026).</T>}
        </View>
      </ScrollView>
      {neet ? null : <><DreamCheerHost exam="jee" /><DreamCheerHost exam="comedk" /><DreamCheerHost exam="bitsat" /></>}
    </Screen>
    </ScreenMotion>
    </PaletteContext.Provider>
  );
}

const styles = StyleSheet.create({
  body: { paddingHorizontal: space.lg, gap: space.lg },
  title: { fontFamily: SERIF, fontSize: 31, lineHeight: 38, color: colors.onSurface, textShadowColor: colors.custom_rankChrome, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 12 },
  tool: { gap: space.lg },
  hidden: { display: "none" },
});
