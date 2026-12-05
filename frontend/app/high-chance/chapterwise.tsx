// High chance chapter-wise, step 1 (website pack v7 §3): the open subjects' chapters with their MCQ and numerical
// counts. Tick chapters (search, "Sab chuno"); the ticks stay on this phone for the student. Then "Aage": weightage or
// "Sawaal khud chuno" (chapterwise-make.tsx). Only when the website says chapter-wise is open for this student.
import React, { useCallback, useState } from "react";
import { FlatList, StyleSheet, TextInput, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { Empty, ErrorBox, Icon, Skeleton, T } from "@/src/components/ui";
import { Pill, ScreenHeader } from "@/src/components/design";
import { RedTabs } from "@/src/components/RedTabs";
import { ScreenMotion } from "@/src/motion";
import { colors, space } from "@/src/theme";
import { SHORT, Subject } from "@/src/choice/api";
import { StepBar } from "@/src/choice/parts";
import { CwChapter, pickId, useCoverage, useCwList, useCwOpen } from "@/src/highchance/cw/api";
import { ChapterRow, CoverageLine } from "@/src/highchance/cw/parts";
import { setChapters, toggleChapter, useCwTicks } from "@/src/highchance/cw/ticks";

export default function HcChapterwise() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const uid = user?.id || "";
  const gate = useCwOpen(uid);
  const list = useCwList(uid, gate.open);
  const cov = useCoverage(uid, gate.open);
  const ticks = useCwTicks(uid, list.data);
  const subjects = list.data?.subjects || [];
  const [tab, setTab] = useState<Subject | null>(null);
  const s = subjects.find(x => x.name === tab)?.name || subjects[0]?.name;
  const [query, setQuery] = useState("");
  const chapters = subjects.find(x => x.name === s)?.chapters || [];
  const typed = query.trim().toLowerCase();
  const shown = typed ? chapters.filter(c => c.name.toLowerCase().includes(typed)) : chapters;
  const ticked = subjects.flatMap(x => x.chapters).filter(c => ticks.on.has(pickId(c)));
  const sum = ticked.reduce((n, c) => n + c.total, 0);
  const allOn = shown.length > 0 && shown.every(c => ticks.on.has(pickId(c)));
  const toggle = useCallback((c: CwChapter) => toggleChapter(uid, pickId(c)), [uid]);
  const back = () => (router.canGoBack() ? router.back() : router.replace("/exam/jee-main"));
  const ready = gate.open && !!list.data && ticks.ready;

  return <ScreenMotion>
    <View testID="hc-cw-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="hc-cw-header" title="Chapter-wise" eyebrow="JEE Main · High chance" backTestID="hc-cw-back" onBack={back} />
      <FlatList testID="hc-cw-list" data={ready ? shown : []} keyExtractor={c => pickId(c)} keyboardShouldPersistTaps="handled"
        renderItem={({ item }) => <ChapterRow c={item} on={ticks.on.has(pickId(item))} onToggle={toggle} />}
        initialNumToRender={12} showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: space.xl, gap: space.sm }}
        ListHeaderComponent={<View style={styles.top}>
          {gate.known && !gate.open ? <Empty testID="hc-cw-closed" icon="clock-outline" title="Chapter-wise abhi shuru nahi hua." body="Jaise hi jeelive.ai par khulega, yeh yahin khul jayega."
            action={<Pill testID="hc-cw-closed-back" kind="outline" label="JEE Main par wapas" onPress={back} />} /> : null}
          <ErrorBox testID="hc-cw-error" error={list.error} retry={list.reload} />
          {!ready && !(gate.known && !gate.open) && !list.error ? <View testID="hc-cw-loading" style={{ gap: space.sm }}><Skeleton h={120} /><Skeleton h={60} /><Skeleton h={60} /></View> : null}
          {ready ? <>
            <LinearGradient testID="hc-cw-hero" colors={[colors.custom_hcPink, colors.custom_card]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.hero}>
              <T w="heavy" size={10.5} color={colors.custom_hcBlood} style={styles.caps}>CHAPTER-WISE · HIGH CHANCE</T>
              <T w="heavy" size={21} color={colors.custom_hcDeep}>Apne chapters chuno</T>
              <T size={13} color={colors.custom_hcSoft} style={{ lineHeight: 19 }}>Phir ginti batao (weightage se) ya sawaal khud chuno. Mock banne se pehle website poora hisaab dikhayegi.</T>
            </LinearGradient>
            {cov.data ? <CoverageLine testID="hc-cw-coverage" coverage={cov.data} onPress={() => router.push("/high-chance/mine")} /> : null}
            <RedTabs prefix="hc-cw-subject" value={s as Subject} onChange={k => { setTab(k); setQuery(""); }}
              items={subjects.map(x => { const n = x.chapters.filter(c => ticks.on.has(pickId(c))).length; return { key: x.name, label: n ? `${SHORT[x.name]} · ${n}` : SHORT[x.name] }; })} />
            <View style={styles.tools}>
              <View style={styles.search}>
                <Icon name="magnify" size={18} color={colors.muted} />
                <TextInput testID="hc-cw-search" value={query} onChangeText={setQuery} placeholder="Chapter dhoondho" placeholderTextColor={colors.muted}
                  style={styles.input} autoCorrect={false} returnKeyType="search" accessibilityLabel="Chapter dhoondho" />
              </View>
              <Pill testID="hc-cw-all" size="sm" kind={allOn ? "outline" : "dark"} label={allOn ? "Sab hatao" : "Sab chuno"} disabled={!shown.length}
                onPress={() => setChapters(uid, shown.map(pickId), !allOn)} />
            </View>
            {typed && !shown.length ? <T testID="hc-cw-none" size={13} color={colors.muted}>“{query.trim()}” naam ka chapter {SHORT[s as Subject]} mein nahi mila.</T> : null}
          </> : null}
        </View>} />
      {ready ? <StepBar testID="hc-cw-bar" big={`${ticked.length} chapter${ticked.length === 1 ? "" : "s"} · ${sum} sawaal`}
        small={ticked.length ? "Aage: ginti batao ya sawaal khud chuno" : "Chapters tap karke chuno"} label="Aage"
        disabled={!ticked.length} onPress={() => router.push("/high-chance/chapterwise-make")} /> : null}
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  top: { gap: space.md, paddingBottom: space.xs },
  hero: { gap: space.sm, padding: 20, borderRadius: 24, borderWidth: 1, borderColor: colors.custom_cardLine },
  caps: { letterSpacing: 1.3 },
  tools: { flexDirection: "row", alignItems: "center", gap: space.sm },
  search: { flex: 1, minWidth: 0, flexDirection: "row", alignItems: "center", gap: 6, height: 44, paddingHorizontal: space.md, borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card },
  input: { flex: 1, minWidth: 0, height: 44, fontSize: 14, color: colors.onSurface },
});
