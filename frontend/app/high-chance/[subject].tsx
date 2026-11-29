// A High chance subject (PHY 100, CHEM 100, MATHS 100): its questions on highly repetitive concepts, two ways to a mock.
// "Random": only say how many (1 to 75); jeelive.ai picks them from this subject's high chance questions, new ones first.
// "Sawaal khud chuno": the subject's questions listed WITHOUT options, each with its chapter; tick 1 to 75.
// Either way "Mock banao" asks jeelive.ai to make the mock (src/highchance/api.ts) and its page opens; from there it is
// an ordinary paper. Until the website has put this subject's questions up, the page says "Jald aa raha hai".
import React, { useState } from "react";
import { FlatList, StyleSheet, View, useWindowDimensions } from "react-native";
import { Redirect, useLocalSearchParams, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { useCached } from "@/src/useCached";
import { Empty, ErrorBox, Notice, Skeleton, T } from "@/src/components/ui";
import { DCard, DSheet, Pill, ScreenHeader } from "@/src/components/design";
import { RedTabs } from "@/src/components/RedTabs";
import { ScreenMotion } from "@/src/motion";
import { colors, space } from "@/src/theme";
import { Question, SHORT, timeLabel } from "@/src/choice/api";
import { QuestionCard, StepBar, stemWidth } from "@/src/choice/parts";
import { BOX, HcAsk, HcQuestion, HcQuestions, getHcQuestions, isOpen, mockMinutes, onlyOf, poolOf, soonOf, subjectMost, subjectOfSlug, useHcBank } from "@/src/highchance/api";
import { CountPicker, HcMakeup, RULE, useMakeMock, useNote } from "@/src/highchance/parts";
import { clearTicks, ticksOf, toggleTick, useTicks } from "@/src/highchance/ticks";

const QUICK = [10, 15, 25, 30, 50, 75];
type Way = "random" | "pick";

export default function HighChanceSubject() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { subject: slug } = useLocalSearchParams<{ subject: string }>();
  const s = subjectOfSlug(slug);
  const { user } = useAuth();
  const uid = user?.id || "";
  const hc = useHcBank(user?.id);
  const bank = hc.data;
  const open = !!s && isOpen(bank, s);
  const [way, setWay] = useState<Way>("random");
  const most = bank && s ? subjectMost(bank, s) : 0;
  const [n, setN] = useState(30);
  const count = Math.max(1, Math.min(n, most));
  const version = useTicks();
  const list = useCached<HcQuestions>(s && open && way === "pick" && uid ? `hc.questions.${s}` : null, getHcQuestions(uid, s || "Physics"), false);
  const rows = s && list.data?.subject === s ? list.data.items : null;
  const picked = s ? ticksOf(uid, s) : [];
  const [full, say] = useNote();
  const width = stemWidth(useWindowDimensions().width);
  const [review, setReview] = useState(false);
  const mock = useMakeMock(!!bank?.sample);
  const toggle = (q: Question) => {
    if (s && !toggleTick(uid, s, q.id, most)) say(`${most} sawaal ho gaye: ek mock mein isse zyada nahi. Koi hatao, tab naya chuno.`);
  };

  if (!s) return <Redirect href="/exam/jee-main" />;
  const ids = (rows || []).filter(q => picked.includes(q.id)).map(q => q.id); // in the list's order; a question the website took away is not asked for
  const ticked = rows ? ids.length : picked.length;
  const asked = way === "random" ? count : ticked;
  const counts = onlyOf(s, asked);
  const ask: HcAsk = way === "random" ? { mode: "random", counts } : { mode: "pick", subject: s, question_ids: ids };
  const back = () => (router.canGoBack() ? router.back() : router.replace("/exam/jee-main"));
  const ready = !!bank && open && most > 0;
  return <ScreenMotion>
    <View testID="hc-subject-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="hc-subject-header" title={BOX[s]} eyebrow="JEE Main · High chance" backTestID="hc-subject-back" onBack={back} />
      <FlatList testID="hc-question-list" data={ready && way === "pick" ? rows || [] : []} keyExtractor={(q: HcQuestion) => q.id} extraData={version}
        renderItem={({ item, index }) => <View style={{ gap: 6 }}>
          {item.chapter ? <T testID={`hc-q-${item.id}-chapter`} w="bold" size={11} color={colors.custom_eyebrow} style={styles.caps} numberOfLines={1}>{item.chapter.toUpperCase()}</T> : null}
          <QuestionCard q={item} k={index} on={picked.includes(item.id)} width={width} onToggle={toggle} />
        </View>}
        initialNumToRender={6} maxToRenderPerBatch={6} windowSize={7} showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: space.xl, gap: space.md }}
        ListHeaderComponent={<View style={{ gap: space.md, paddingBottom: space.xs }}>
          <ErrorBox testID="hc-bank-error" error={hc.error} retry={hc.reload} />
          {!bank ? (hc.error ? null : <View testID="hc-loading" style={{ gap: space.sm }}><Skeleton h={130} /><Skeleton h={200} /></View>)
            : !ready ? <Empty testID="hc-soon" icon="clock-outline" title={`${BOX[s]}: jald aa raha hai`} body={soonOf(`${SHORT[s]} ke high chance sawaal`)}
              action={<Pill testID="hc-soon-back" kind="outline" label="JEE Main par wapas" onPress={back} />} />
            : <>
              <LinearGradient testID="hc-hero" colors={[colors.custom_hcPink, colors.custom_card]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.hero}>
                <T w="heavy" size={10.5} color={colors.custom_hcBlood} style={styles.caps}>HIGH CHANCE · HIGH REPETITIVE CONCEPTS</T>
                <T testID="hc-hero-title" w="heavy" size={22} color={colors.custom_hcDeep}>{SHORT[s]} · {poolOf(bank, s)} sawaal</T>
                <T size={13} color={colors.custom_hcSoft} style={{ lineHeight: 19 }}>Sabse zyada baar aane wale concepts ke sawaal. Ginti batao, ya khud chuno.</T>
              </LinearGradient>
              {bank.sample ? <Notice testID="hc-look" tone="warning">PREVIEW: namoone ke sawaal. “Mock banao” asli maang jeelive.ai ko bhejta hai; website ka yeh hissa banne tak paper nahi banega.</Notice> : null}
              <RedTabs prefix="hc-way" value={way} onChange={setWay} items={[{ key: "random", label: "Random" }, { key: "pick", label: "Sawaal khud chuno" }]} />
              {way === "random" ? <DCard testID="hc-random" style={{ gap: space.md }}>
                <View style={styles.head}>
                  <T w="heavy" size={10.5} color={colors.brandText} style={styles.caps}>KITNE SAWAAL</T>
                  <T testID="hc-random-most" size={12} color={colors.muted}>Max {most}</T>
                </View>
                <CountPicker id="hc-count" value={count} least={1} most={most} quick={QUICK} note="sawaal" onChange={setN} />
                <T testID="hc-random-time" w="bold" size={13} style={styles.center}>{timeLabel(mockMinutes(counts, bank))} · {count * bank.marks.correct} marks</T>
                <T size={12.5} color={colors.muted} style={{ lineHeight: 18 }}>Sawaal {SHORT[s]} ke high chance sawaalon se random aate hain. Pehle woh aate hain jo aapne kisi High chance mock mein abhi tak nahi kiye.</T>
              </DCard> : <>
                <T testID="hc-pick-hint" size={12.5} color={colors.muted} style={{ lineHeight: 18 }}>Yahan sirf sawaal hain, options mock mein milenge. Tap karke 1 se {most} sawaal chuno.</T>
                <ErrorBox testID="hc-questions-error" error={list.error} retry={list.reload} />
                {!rows && !list.error ? <View testID="hc-questions-loading" style={{ gap: space.sm }}><Skeleton h={96} /><Skeleton h={96} /><Skeleton h={96} /></View> : null}
              </>}
            </>}
        </View>}
        ListEmptyComponent={ready && way === "pick" && rows ? <Empty testID="hc-questions-empty" title="Abhi yahan sawaal nahi mile" body="Thodi der mein dobara dekho." /> : undefined} />
      {full ? <View style={styles.full}><Notice testID="hc-full" tone="warning">{full}</Notice></View> : null}
      {ready ? <StepBar testID="hc-bar" big={way === "random" ? `${count} sawaal · ${timeLabel(mockMinutes(counts, bank))}` : `${ticked} / ${most} sawaal`}
        small={asked ? (way === "random" ? `${count * bank.marks.correct} marks` : `${timeLabel(mockMinutes(counts, bank))} · ${ticked * bank.marks.correct} marks`) : "Tap karke chuno"}
        label="Mock banao" disabled={!asked || (way === "pick" && !rows)} onPress={() => { mock.setError(""); setReview(true); }} /> : null}
      {bank && ready ? <DSheet testID="hc-sheet" visible={review} onClose={() => { if (!mock.busy) setReview(false); }} title="Aapka mock">
        <HcMakeup testID="hc-makeup" counts={counts} bank={bank} />
        <T testID="hc-rule" size={12.5} color={colors.custom_softText} style={{ lineHeight: 19 }}>{RULE(bank, asked)}{way === "random" ? " Pehle naye sawaal aate hain." : ""}</T>
        {mock.error ? <Notice testID="hc-error" tone="error">{mock.error}</Notice> : null}
        <Pill testID="hc-make" size="lg" icon="bullseye-arrow" label="Haan, mock banao" busy={mock.busy}
          onPress={() => void mock.make(ask, () => { setReview(false); if (way === "pick") clearTicks(uid, s); })} />
        <Pill testID="hc-sheet-back" kind="outline" label={way === "random" ? "Ginti badlo" : "Aur sawaal chuno"} disabled={mock.busy} onPress={() => setReview(false)} />
      </DSheet> : null}
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  hero: { gap: space.sm, padding: 20, borderRadius: 24, borderWidth: 1, borderColor: colors.custom_cardLine },
  head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  caps: { letterSpacing: 1.3 },
  center: { textAlign: "center" },
  full: { paddingHorizontal: space.lg, paddingBottom: space.sm },
});
