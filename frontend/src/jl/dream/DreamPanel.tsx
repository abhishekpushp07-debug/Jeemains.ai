// The Rank tab's Dream College tool (its own dark violet tile, Phase 29 port): the exam switch (JEE Main / BITSAT /
// COMEDK with N/5) and the Dream College Meter for that exam, with remove buttons. BITSAT and COMEDK say "Jald aa raha
// hai" for now (REQ-737).
import React, { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { space } from "@/src/jl/theme";
import { Strip, Switch } from "@/src/jl/rank/controls";
import { SoonBody } from "@/src/jl/rank/Soon";
import { DreamMeter } from "./DreamMeter";
import { DreamExam, dreamsOf, EXAM_NAME, EXAMS, MAX_DREAMS, useDreams } from "./store";

export function DreamPanel({ onAdd }: { onAdd: () => void }) {
  const s = useDreams();
  const [exam, setExam] = useState<DreamExam | null>(null);
  const first = EXAMS.find(e => dreamsOf(s, e).length) ?? null;
  // Until the student picks an exam, follow the first exam that has dreams (they load from the phone after mount).
  useEffect(() => { if (exam === null && first) setExam(first); }, [exam, first]);
  const shown = exam ?? first ?? "jee";
  return <View testID="dream-panel" style={styles.wrap}>
    <Switch prefix="dream-exam" value={shown} onChange={setExam}
      items={EXAMS.map(e => ({ key: e, label: `${EXAM_NAME[e]} ${dreamsOf(s, e).length}/${MAX_DREAMS}` }))} />
    {shown === "jee" ? <DreamMeter exam={shown} testID="dream-meter" editable chart="full" onAdd={onAdd} />
      : <Strip form title="Kitne marks door?" testID={`dream-soon-${shown}`}><SoonBody text="Jald aa raha hai" line={`${EXAM_NAME[shown]} ke dream college Wit Cards par jald aa rahe hain. Tab tak JEE Main ka dream jodo.`} /></Strip>}
  </View>;
}

const styles = StyleSheet.create({ wrap: { gap: space.md } });
