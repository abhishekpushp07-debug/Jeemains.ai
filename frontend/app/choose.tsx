// Witcircle part 2 (plan/plan.md v4): the exam and class, asked once at the first open before sign-in (src AuthGate,
// app/_layout.tsx), and changed later from Account → "Meri taiyari" or Home's exam chip (?edit=1). Two steps, no typing.
// Neutral dark; the chosen exam's colour flows over it (0.6 s; at once in Smooth Mode). NEET can be chosen only while
// the owner has NEET on; until then its card says "Jald aa raha hai". Everything here is off until the owner turns
// "choose" on (backend/witcircle.py).
import React, { useEffect, useState } from "react";
import { BackHandler, ScrollView, StyleSheet, View } from "react-native";
import { type Href, useLocalSearchParams, useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import Animated, { useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { useAuth } from "@/src/auth";
import { buzz, Icon, Press, T } from "@/src/components/ui";
import { FULL, useShineLevel } from "@/src/analysis/smooth";
import { HOME_ROUTE } from "@/src/arenaMode";
import { radius, space, wc } from "@/src/theme";
import { CLASSES, chooseType, type Exam, type Klass, useStudentType } from "@/src/witcircle/type";
import { syncType } from "@/src/witcircle/sync";
import { useWcSwitches } from "@/src/witcircle/exam";
import { CLASS_WORDS, SUBJECTS, targetYear } from "@/src/witcircle/words";

const EXAMS: Exam[] = ["JEE", "NEET"];
const look = (e: Exam | null) => e === "NEET"
  ? { top: wc.neetTop, mid: wc.neet, deep: wc.neetDeep, glow: wc.neetGlow, rim: wc.neetRim, soft: wc.neetSoft }
  : { top: wc.jeeTop, mid: wc.jee, deep: wc.jeeDeep, glow: wc.jeeGlow, rim: wc.jeeRim, soft: wc.jeeSoft };

export default function Choose() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { edit, next, as } = useLocalSearchParams<{ edit?: string; next?: string; as?: string }>();
  const editing = edit === "1";
  const { user } = useAuth();
  const sw = useWcSwitches();
  const kept = useStudentType();
  // "See the app as" (the owner's control room): ?as=neet.12 arrives with that exam and class already picked.
  const preset = typeof as === "string" ? /^(jee|neet)\.(11|12|dropper)$/.exec(as) : null;
  const given = preset && (preset[1] === "jee" || sw.neet) ? { exam: preset[1].toUpperCase() as Exam, cls: preset[2] as Klass } : null;
  const [exam, setExam] = useState<Exam | null>(given ? given.exam : editing ? kept?.exam ?? null : null);
  const [cls, setCls] = useState<Klass | null>(given ? given.cls : editing ? kept?.cls ?? null : null);
  const [step, setStep] = useState<1 | 2>(given ? 2 : 1);
  // The switches can arrive after the first paint: a NEET preset is applied once NEET is known to be open.
  const presetExam = given?.exam, presetCls = given?.cls;
  useEffect(() => {
    if (!presetExam || !presetCls) return;
    setExam(e => e ?? presetExam);
    setCls(c => c ?? presetCls);
    setStep(2);
  }, [presetExam, presetCls]);
  const moves = useShineLevel() === FULL;

  const jee = useSharedValue(exam === "JEE" ? 1 : 0);
  const neet = useSharedValue(exam === "NEET" ? 1 : 0);
  useEffect(() => {
    const d = { duration: moves ? 600 : 0 };
    jee.set(withTiming(exam === "JEE" ? 1 : 0, d));
    neet.set(withTiming(exam === "NEET" ? 1 : 0, d));
  }, [exam, moves, jee, neet]);
  const jeeWash = useAnimatedStyle(() => ({ opacity: jee.value }));
  const neetWash = useAnimatedStyle(() => ({ opacity: neet.value }));

  // Android's back key on the class step goes back to the exams, as the arrow does.
  useEffect(() => {
    if (step !== 2) return;
    const sub = BackHandler.addEventListener("hardwareBackPress", () => { setStep(1); return true; });
    return () => sub.remove();
  }, [step]);

  const leave = () => {
    if (!editing) router.replace((typeof next === "string" && next.startsWith("/") ? next : user ? HOME_ROUTE : "/entry") as Href);
    else if (router.canGoBack()) router.back();
    else router.replace(HOME_ROUTE);
  };
  const back = () => (step === 2 ? setStep(1) : leave());
  const pickExam = (e: Exam) => { setExam(e); setStep(2); };
  const save = () => {
    if (!exam || !cls) return;
    buzz("success");
    // The same choice again changes nothing (no new change on the account).
    if (!(kept && kept.exam === exam && kept.cls === cls)) {
      chooseType(exam, cls);
      if (user?.id) void syncType(user.id);
    }
    leave();
  };
  const ink = look(exam);

  return (
    <View testID="wc-choose" style={st.root}>
      <StatusBar style="light" />
      <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, jeeWash]}>
        <LinearGradient colors={[wc.jee, wc.jeeDeep, wc.night]} locations={[0, 0.45, 0.9]} style={StyleSheet.absoluteFill} />
      </Animated.View>
      <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, neetWash]}>
        <LinearGradient colors={[wc.neet, wc.neetDeep, wc.night]} locations={[0, 0.45, 0.9]} style={StyleSheet.absoluteFill} />
      </Animated.View>
      <ScrollView style={st.fill} contentContainerStyle={[st.body, { paddingTop: insets.top + space.md, paddingBottom: space.xl }]}>
        <View style={st.top}>
          {step === 2 || editing
            ? <Press testID="wc-choose-back" onPress={back} accessibilityLabel="Peeche" style={st.round}><Icon name="arrow-left" size={22} color={wc.text} /></Press>
            : <View style={st.round} />}
          <View testID="wc-choose-steps" style={st.dots}>
            {[1, 2].map(n => <View key={n} style={[st.dot, n <= step && st.dotOn]} />)}
          </View>
          <View style={st.round} />
        </View>
        <View style={st.head}>
          <T w="bold" size={12} color={wc.muted} style={st.eyebrow}>{editing ? "MERI TAIYARI" : `STEP ${step} / 2`}</T>
          <T testID="wc-choose-title" w="heavy" size={28} color={wc.text}>{step === 1 ? "Tum kiski taiyari kar rahe ho?" : "Kaunsi class mein ho?"}</T>
          <T size={14} color={wc.muted}>{step === 1 ? "Ek tap. Baad mein Account se kabhi bhi badal sakte ho." : `Tumhara quiz, rank aur daily cards ${exam} ke hisaab se.`}</T>
        </View>
        {step === 1
          ? <View style={st.list}>{EXAMS.map(e => <ExamCard key={e} exam={e} picked={exam === e} soon={e === "NEET" && !sw.neet} onPress={() => pickExam(e)} />)}</View>
          : <View style={st.list}>{CLASSES.map(c => <ClassCard key={c} cls={c} exam={exam ?? "JEE"} picked={cls === c} onPress={() => setCls(c)} />)}</View>}
      </ScrollView>
      {step === 2 ? <View style={[st.foot, { paddingBottom: insets.bottom + space.lg }]}>
        <Press testID="wc-choose-save" disabled={!cls} onPress={save} accessibilityLabel={editing ? "Save karo" : "Aage badho"} style={[st.save, { backgroundColor: ink.top, borderColor: ink.glow }]}>
          <T w="heavy" size={16} color={wc.text}>{editing ? "Save karo" : "Aage badho"}</T>
          <Icon name="arrow-right" size={20} color={wc.text} />
        </Press>
      </View> : null}
    </View>
  );
}

function ExamCard({ exam, picked, soon, onPress }: { exam: Exam; picked: boolean; soon: boolean; onPress: () => void }) {
  const c = look(exam);
  const face = (
    <>
      <LinearGradient colors={[c.top, c.mid, c.deep]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      <View pointerEvents="none" style={st.gloss} />
      <View style={[st.fill, soon && st.dim]}>
        <T w="heavy" size={34} color={wc.text}>{exam}</T>
        <T w="semibold" size={14} color={wc.text}>{SUBJECTS[exam]}</T>
      </View>
    </>
  );
  // Not open yet: a card, not a key (only its words are dimmed, so "Jald aa raha hai" reads at full strength).
  if (soon) return (
    <View testID={`wc-exam-${exam.toLowerCase()}`} accessible accessibilityRole="button" accessibilityLabel={`${exam}, jald aa raha hai`}
      accessibilityState={{ disabled: true }} aria-disabled style={[st.exam, { borderColor: c.rim }]}>
      {face}
      <View testID={`wc-exam-${exam.toLowerCase()}-soon`} style={st.soon}><T w="heavy" size={13} color={wc.text}>Jald aa raha hai</T></View>
    </View>
  );
  return (
    <Press testID={`wc-exam-${exam.toLowerCase()}`} onPress={onPress} scaleTo={0.98}
      accessibilityLabel={`${exam}, ${SUBJECTS[exam]}`} accessibilityState={{ selected: picked }}
      style={[st.exam, { borderColor: picked ? c.glow : c.rim }, picked && st.examPicked]}>
      {face}
      <View style={[st.tick, picked && st.tickOn]}><Icon name={picked ? "check" : "chevron-right"} size={20} color={picked ? c.deep : wc.text} /></View>
    </Press>
  );
}

function ClassCard({ cls, exam, picked, onPress }: { cls: Klass; exam: Exam; picked: boolean; onPress: () => void }) {
  const c = look(exam);
  return (
    <Press testID={`wc-class-${cls}`} onPress={onPress} scaleTo={0.98} accessibilityRole="radio"
      accessibilityLabel={`${CLASS_WORDS[cls]}, ${exam} ${targetYear(cls)}`} accessibilityState={{ checked: picked }}
      style={[st.cls, picked && { borderColor: c.glow, backgroundColor: c.soft }]}>
      <View style={st.fill}>
        <T w="heavy" size={20} color={wc.text}>{CLASS_WORDS[cls]}</T>
        <T size={13} color={wc.muted}>{`${exam} ${targetYear(cls)} ki taiyari`}</T>
      </View>
      <View style={[st.radio, picked && { borderColor: c.glow, backgroundColor: c.top }]}>
        {picked ? <Icon name="check" size={16} color={wc.text} /> : null}
      </View>
    </Press>
  );
}

const st = StyleSheet.create({
  root: { flex: 1, backgroundColor: wc.night },
  fill: { flex: 1 },
  body: { paddingHorizontal: space.lg, gap: space.xl },
  top: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  round: { width: 44, height: 44, borderRadius: radius.pill, alignItems: "center", justifyContent: "center" },
  dots: { flexDirection: "row", gap: 6 },
  dot: { width: 8, height: 8, borderRadius: radius.pill, backgroundColor: wc.nightEdge },
  dotOn: { width: 22, backgroundColor: wc.text },
  head: { gap: space.sm },
  eyebrow: { letterSpacing: 1.4 },
  list: { gap: space.md },
  exam: { minHeight: 124, borderRadius: 24, borderWidth: 1.5, padding: space.lg, flexDirection: "row", alignItems: "center", gap: space.md, overflow: "hidden" },
  examPicked: { borderWidth: 2.5 },
  gloss: { position: "absolute", left: 0, right: 0, top: 0, height: "45%", backgroundColor: wc.gloss },
  tick: { width: 40, height: 40, borderRadius: radius.pill, alignItems: "center", justifyContent: "center", borderWidth: 1.5, borderColor: wc.text },
  tickOn: { backgroundColor: wc.text },
  soon: { paddingHorizontal: space.md, paddingVertical: 7, borderRadius: radius.pill, backgroundColor: wc.night, borderWidth: 1, borderColor: wc.gloss },
  dim: { opacity: 0.55 },
  cls: { minHeight: 76, borderRadius: 20, borderWidth: 1.5, borderColor: wc.nightEdge, backgroundColor: wc.nightHi, paddingHorizontal: space.lg, paddingVertical: space.md, flexDirection: "row", alignItems: "center", gap: space.md },
  radio: { width: 28, height: 28, borderRadius: radius.pill, borderWidth: 2, borderColor: wc.faint, alignItems: "center", justifyContent: "center" },
  foot: { paddingHorizontal: space.lg, paddingTop: space.md },
  save: { minHeight: 56, borderRadius: radius.pill, borderWidth: 1.5, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm },
});
