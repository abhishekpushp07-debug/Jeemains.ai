// Witcircle NEET Rank: NEET's Rank tab is JEE's Rank tab (app/(tabs)/rank.tsx) in NEET Blue pearl glass on night navy:
// the same title, the same six tool tiles with their gloss, running edge and corner-to-corner glass ray, and the same tool
// forms below them. Rank World works from NTA's own numbers (./RankWorld.tsx); the five college tools are JEE Advanced's
// and WBJEE's tools on MCC's 2026 rounds (/api/rank/x/neet/..., src/rank/X*.tsx). They open together on the owner's tools
// switch; while it is off the server answers SOON and each shows its SOON card (./CollegeSoon.tsx).
import React, { useCallback, useEffect, useRef, useState } from "react";
import { ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useFocusEffect, useLocalSearchParams } from "expo-router";
import { setStatusBarStyle } from "expo-status-bar";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { T } from "@/src/components/ui";
import { PaletteContext, neetRank as n, rankColors as colors, space } from "@/src/theme";
import { usesNativeTabs } from "@/src/navigation";
import { track } from "@/src/jlTracker";
import { AccentContext } from "@/src/rank/accent";
import { RuleTitle } from "@/src/rank/controls";
import { SERIF } from "@/src/rank/tones";
import { Tool, TOOLS, ToolGrid } from "@/src/rank/ToolGrid";
import { MotionWhile, ScreenMotion } from "@/src/motion";
import { useWcSwitches } from "../exam";
import { NEET_ACCENTS, NEET_LOOK, NEET_LOOK_OPEN } from "./look";
import { RankWorld } from "./RankWorld";
import { CollegeSoon, CollegeTool } from "./CollegeSoon";
import { xMeta } from "@/src/rank/xApi";
import { XCompare, XCutoff, XTarget } from "@/src/rank/XLists";
import { XColleges } from "@/src/rank/XTools";
import { useXDreams, XDream } from "@/src/rank/XDream";
import { CardBrand } from "@/src/rank/MetalCard";
import { RankNudge } from "@/src/rank/RankNudge";

const COLLEGE_TOOLS: CollegeTool[] = ["cutoff", "target", "college", "compare", "dream"];
const COLLEGE: Record<CollegeTool, React.ReactNode> = {
  cutoff: <XCutoff exam="neet" />, target: <XTarget exam="neet" />, college: <XColleges exam="neet" />,
  compare: <XCompare exam="neet" />, dream: <XDream exam="neet" />,
};

export function NeetRankTab() {
  const insets = useSafeAreaInsets();
  const brand = useWcSwitches().brand ? "Witcircle" : "JEELIVE.AI"; // the owner's name switch, as it arrives
  const [tool, setTool] = useState<Tool>("rank");
  // The owner's tools switch: off, the server answers SOON and every college tool shows its SOON card.
  const [soon, setSoon] = useState(false);
  useEffect(() => { xMeta("neet").then(() => setSoon(false), e => setSoon(e?.message === "SOON")); }, []);
  const [dreamIds] = useXDreams("neet");
  // A tool mounts the first time it is opened and then only hides, so its answer is still there when the student comes back.
  const [seen, setSeen] = useState<Tool[]>(["rank"]);
  const openTool = (t: Tool) => { setTool(t); setSeen(s => (s.includes(t) ? s : [...s, t])); };
  const scroll = useRef<React.ComponentRef<typeof ScrollView>>(null);
  // Where the tool's form starts (just under the tiles) and how far the page is scrolled, so a tile tap brings its form into view.
  const formTop = useRef(0);
  const scrollY = useRef(0);
  const winH = useWindowDimensions().height;
  const tapTool = (t: Tool) => {
    if (t !== tool) track("rank_tool_opened", { tool: t, exam: "NEET" });
    openTool(t);
    if (formTop.current - scrollY.current > winH * 0.62) scroll.current?.scrollTo({ y: Math.max(0, formTop.current - winH * 0.3), animated: true });
  };
  useFocusEffect(useCallback(() => { setStatusBarStyle("light"); return () => setStatusBarStyle("dark"); }, []));
  // A link (a story's Rank button, Home) can open any tool: ?tool=cutoff and so on.
  const params = useLocalSearchParams<{ tool?: string; at?: string }>();
  useEffect(() => {
    const t = params.tool as Tool;
    if (!TOOLS.includes(t)) return;
    openTool(t);
    scroll.current?.scrollTo({ y: 0, animated: false });
  }, [params.tool, params.at]);
  // Each tool pane carries its form colour; a pane that is not the open one stays mounted but hidden, so its shine rests.
  const pane = (t: Tool, node: React.ReactNode) => seen.includes(t) ? <View key={t} style={[st.tool, tool !== t && st.hidden]}>
    <MotionWhile on={tool === t}><AccentContext.Provider value={NEET_ACCENTS[t]}>{node}</AccentContext.Provider></MotionWhile>
  </View> : null;

  return (
    <PaletteContext.Provider value={colors}>
    <CardBrand.Provider value={brand.toUpperCase()}>
    <RankNudge />
    <ScreenMotion>
    <View testID="neet-rank" style={st.page}>
      {/* Night navy with a soft sapphire light from the top right and an icy one from the bottom left: still, so it costs nothing. */}
      <LinearGradient pointerEvents="none" colors={[n.pageGlow, n.pageClear]} start={{ x: 1, y: 0 }} end={{ x: 0.2, y: 0.55 }} style={st.glowTop} />
      <LinearGradient pointerEvents="none" colors={[n.pageGlowSoft, n.pageClear]} start={{ x: 0, y: 1 }} end={{ x: 0.6, y: 0.4 }} style={StyleSheet.absoluteFill} />
      <ScrollView ref={scroll} testID="rank-screen" keyboardShouldPersistTaps="handled" indicatorStyle="white"
        onScroll={e => { scrollY.current = e.nativeEvent.contentOffset.y; }} scrollEventThrottle={64}
        contentContainerStyle={{ paddingTop: insets.top + space.lg, paddingBottom: (usesNativeTabs ? insets.bottom : 0) + space.xxl, paddingHorizontal: space.lg, gap: space.lg }}>
        <View style={{ gap: 6 }}>
          <RuleTitle>{`${brand} · NEET Rank`}</RuleTitle>
          <T testID="rank-title" style={st.title}>Rank & college world</T>
          <T size={12.5} color={n.sub}>NTA NEET (UG) 2024–2026 · MCC 2026 ke har round ka closing AIR</T>
        </View>
        <View onLayout={e => { formTop.current = e.nativeEvent.layout.y + e.nativeEvent.layout.height + space.lg; }}>
          <ToolGrid value={tool} onChange={tapTool} saved={0} colleges={0} dreams={soon ? 0 : dreamIds.length} look={soon ? NEET_LOOK : NEET_LOOK_OPEN} />
        </View>
        {pane("rank", <RankWorld onColleges={() => tapTool("college")} />)}
        {COLLEGE_TOOLS.map(t => pane(t, soon ? <CollegeSoon tool={t} /> : COLLEGE[t]))}
      </ScrollView>
    </View>
    </ScreenMotion>
    </CardBrand.Provider>
    </PaletteContext.Provider>
  );
}

const st = StyleSheet.create({
  page: { flex: 1, backgroundColor: n.page },
  glowTop: { position: "absolute", top: 0, left: 0, right: 0, height: 460 },
  title: { fontFamily: SERIF, fontSize: 31, lineHeight: 38, color: n.title, textShadowColor: n.halo, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 14 },
  tool: { gap: space.lg },
  hidden: { display: "none" },
});
