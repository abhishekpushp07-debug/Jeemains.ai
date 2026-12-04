// JEE Main's page: the big "High chance questions" button, then six boxes, two by three (PYQ, Chapter wise, PHY 300,
// CHEM 300, MATHS 300, AITS), and a thin "Results & history" line at the bottom. PYQ and Chapter wise leave with their
// section when the owner hides it on the website, as before; a new section the website sends gets a box after the six.
// The button and the three subject boxes open as the website puts their questions up (src/highchance/api.ts); until
// then a tap says "Jald aa raha hai". BITSAT and COMEDK keep their own page (src/components/ExamHub.tsx).
import React, { useCallback, useEffect, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Empty, ErrorBox, IconName, Notice, Press, Skeleton, T } from "@/src/components/ui";
import { DSheet, Pill, ScreenHeader } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { MyPapersLine } from "@/src/components/MyPapersLine";
import { ExamGrid, GridItem } from "@/src/components/home/HomeParts";
import { colors, space } from "@/src/theme";
import { useAuth } from "@/src/auth";
import { warmExamCatalogue } from "@/src/api/catalogueWarm";
import { cachedExamName, catalogueKind, ExamSection, sectionParam, useExam } from "@/src/api/examCatalog";
import { useListFocus } from "@/src/useListFocus";
import { ScreenMotion } from "@/src/motion";
import { SUBJECTS, Subject, splitOf } from "@/src/choice/api";
import { BOX, LEAST_MIX, SLUG, isOpen, mixMost, soonOf, useHcBank } from "./api";
import { HighChanceButton } from "./HighChanceButton";
import { CountPicker, HcMakeup, RULE, useMakeMock, useNote } from "./parts";

const SLUG_JEE = "jee-main";
const QUICK = [10, 15, 30, 45, 60, 75];
const WAITING = "Ek pal: High chance ke sawaal dekhe ja rahe hain.";
const FAILED = "High chance abhi load nahi ho paaya. Dobara dekha ja raha hai.";
const ICON: Record<Subject, IconName> = { Physics: "atom-variant", Chemistry: "flask-outline", Mathematics: "calculator-variant-outline" };
const sectionTo = (s: ExamSection) => {
  const section = sectionParam(s);
  return `/catalogue?slug=${SLUG_JEE}&kind=${catalogueKind(s)}${section ? `&section=${encodeURIComponent(section)}` : ""}`;
};

export function JeeMainPage() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const { exam, sections, error, loading, refreshing, reload, revalidate } = useExam(SLUG_JEE);
  const hc = useHcBank(user?.id);
  const hcAgain = hc.revalidate;
  useListFocus(useCallback(() => { revalidate(); hcAgain(); }, [revalidate, hcAgain])); // back on this page: both are asked again, quietly
  useEffect(() => { if (user?.id) warmExamCatalogue(user.id, SLUG_JEE); }, [user?.id]);
  const bank = hc.data;
  // The owner's PREVIEW switch (only when our server says `look`): the page as it is open, and as "Jald aa raha hai".
  const [shown, setShown] = useState<"open" | "soon">("open");
  const look = !!bank?.look, sample = !!bank?.sample, shut = look && shown === "soon";
  const unknown = !bank; // no answer yet (on its way, or the line failed): nothing is called "Jald aa raha hai" before the website's word is known
  const open = (s: Subject) => !shut && isOpen(bank, s);
  const most = bank && !shut ? mixMost(bank) : 0;
  const all = SUBJECTS.every(open) && most >= LEAST_MIX; // the big button: all three subjects
  const [note, say] = useNote();
  const [sheet, setSheet] = useState(false);
  const [n, setN] = useState(30);
  const value = Math.max(LEAST_MIX, Math.min(n, most));
  const counts = splitOf(value, SUBJECTS); // shared equally: 10 = 4 + 3 + 3
  const mock = useMakeMock(sample);

  const tapBig = () => {
    if (all) { mock.setError(""); setSheet(true); }
    else if (unknown) { say(hc.error ? FAILED : WAITING); if (hc.error) hc.reload(); } // asked again by itself
    else say(soonOf("High chance questions"));
  };

  const sent = !!exam?.sections?.length; // the website sent a section list for JEE Main
  const site = sections.filter(s => s.kind !== "pyq" && s.kind !== "aits"); // PYQ and the All India series have their own boxes
  const chapters = sent ? site.find(s => s.layout === "chapters") : undefined;
  const boxes: GridItem[] = [
    ...(!sent || sections.some(s => s.kind === "pyq") ? [{ id: "pyq", icon: "file-document-check-outline" as IconName, label: "PYQ", value: "pyq papers", to: "/pyq" }] : []),
    ...(!sent || chapters ? [{ id: "chapters", icon: "book-open-page-variant-outline" as IconName, label: "CHAPTER WISE", value: "chapter-wise practice", wrap: true,
      to: chapters ? sectionTo(chapters) : `/catalogue?slug=${SLUG_JEE}&kind=chapters` }] : []),
    // Each subject box wears a baby-pink "HIGH CHANCE" band (owner, 4 Dec 2026); tapped before its questions are up it says "Jald aa raha hai".
    ...SUBJECTS.map(s => ({ id: SLUG[s], icon: ICON[s], label: BOX[s], value: "high chance · high repetitive concepts", wrap: true, to: `/high-chance/${SLUG[s]}`,
      ribbon: "HIGH CHANCE", ribbonTone: "pink" as const, ...(open(s) || unknown ? {} : { onPress: () => say(soonOf(BOX[s])) }) })),
    { id: "aits", icon: "calendar-check-outline", label: "AITS", value: "50 mocks", to: "/live" },
    // A section the website adds for JEE Main shows here at once, without an app update.
    ...site.filter(s => s !== chapters).map(s => ({ id: `section-${s.slug}`, icon: (s.layout === "chapters" ? "book-open-page-variant-outline" : "file-document-multiple-outline") as IconName,
      label: s.name.toUpperCase(), value: s.layout === "chapters" ? "chapter-wise practice" : "papers", to: sectionTo(s) })),
  ];

  const header = <ScreenHeader title={exam?.name || cachedExamName(user?.id, SLUG_JEE)} titleColor={colors.custom_royalMaroon} eyebrow="Exam" testID="exam-hub-heading-jee-main"
    backTestID="exam-hub-back-jee-main" onBack={() => router.back()} />;
  if (!exam) return <View testID="exam-hub-jee-main" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
    {header}
    <View style={styles.content}>
      {loading ? <><Skeleton h={106} /><Skeleton h={340} /></> : <Empty title="This exam is not available right now." body="It may have been hidden on the website. Check Home for the current exams." />}
      <ErrorBox error={error} retry={reload} testID="exam-hub-error" />
    </View>
  </View>;
  return <ScreenMotion>
    <View testID="exam-hub-jee-main" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      {header}
      <ScrollView contentContainerStyle={[styles.content, { paddingBottom: insets.bottom + space.xxl }]} showsVerticalScrollIndicator={false}
        refreshControl={<RefreshControl testID="exam-hub-refresh" refreshing={refreshing} onRefresh={() => { reload(); hc.reload(); }} />}>
        {look ? <View testID="jee-hc-look" style={styles.look}>
          <T size={12} color={colors.custom_softText} style={{ flex: 1, lineHeight: 17 }}>{sample ? "PREVIEW: namoone ke sawaal. Yeh switch sirf aapko dikhta hai." : "PREVIEW: yeh switch sirf aapko dikhta hai."}</T>
          <Pill testID="jee-hc-preview" size="sm" kind="outline" icon="eye-outline" label={shut ? "Jald aa raha" : "Khula"} accessibilityLabel={`PREVIEW: ${shut ? "jald aa raha hai wala roop" : "khula roop"}. Doosra roop dekho`}
            onPress={() => setShown(v => (v === "open" ? "soon" : "open"))} />
        </View> : null}
        <HighChanceButton testID="jee-high-chance" soon={!all && !unknown} onPress={tapBig} />
        {note ? <Notice testID="jee-hc-note" tone="info">{note}</Notice> : null}
        <ExamGrid items={boxes} prefix="exam-destination" testID="exam-sections" />
        <Press testID="exam-destination-history" onPress={() => router.push(`/catalogue?slug=${SLUG_JEE}&kind=history` as any)} accessibilityLabel="Results & history" scaleTo={0.99} style={styles.history}>
          <Glyph name="history" size={18} color={colors.custom_savedBlue} />
          <T testID="exam-history-title" w="semibold" size={14} style={{ flex: 1 }}>Results & history</T>
          <Glyph name="chevron-right" size={16} color={colors.custom_dim} />
        </Press>
        <MyPapersLine kind="high_chance" label="Mere High chance mocks" testID="exam-destination-high-chance-mine" />
      </ScrollView>
      {bank ? <DSheet testID="jee-hc-sheet" visible={sheet && all} onClose={() => { if (!mock.busy) setSheet(false); }} title="High chance mock">
        <T size={13} color={colors.custom_softText} style={{ lineHeight: 19 }}>Kitne sawaal? Physics, Chemistry aur Maths se barabar aayenge.</T>
        <CountPicker id="jee-hc-count" value={value} least={LEAST_MIX} most={most} quick={QUICK} note="sawaal" onChange={setN} />
        <HcMakeup testID="jee-hc-makeup" counts={counts} bank={bank} />
        <T testID="jee-hc-rule" size={12.5} color={colors.custom_softText} style={{ lineHeight: 19 }}>{RULE(bank, value)} Pehle woh sawaal aate hain jo aapne kisi High chance mock mein abhi tak nahi kiye.</T>
        {sample ? <Notice testID="jee-hc-sheet-look" tone="warning">PREVIEW: “Mock banao” asli maang jeelive.ai ko bhejta hai. Website ka yeh hissa banne tak paper nahi banega.</Notice> : null}
        {mock.error ? <Notice testID="jee-hc-error" tone="error">{mock.error}</Notice> : null}
        <Pill testID="jee-hc-make" size="lg" icon="bullseye-arrow" label="Mock banao" busy={mock.busy} onPress={() => void mock.make({ mode: "random", counts }, () => setSheet(false))} />
      </DSheet> : null}
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  content: { padding: space.lg, paddingTop: space.sm, gap: space.lg },
  look: { flexDirection: "row", alignItems: "center", gap: space.sm, padding: space.md, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_warningSoft },
  history: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 48, paddingHorizontal: space.md, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card },
});
