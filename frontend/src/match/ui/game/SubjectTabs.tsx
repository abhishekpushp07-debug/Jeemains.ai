// v5.1 (owner reference): the glossy subject tab row on the play screen - the exam's subjects (JEE: Physics / Chemistry /
// Maths; NEET: Physics / Chemistry / Botany / Zoology). Active = the subjects the NEXT round deals from (a saturated
// gradient pill, white icon + label); the others are white glass. With several subjects chosen, tapping one makes the
// next round deal only from that subject's chosen chapters; tapping it again goes back to all of them. A subject with
// no chosen chapter is shown quietly and can't be tapped. One subject chosen: the tab only shows it.
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useMemo, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { Icon } from "@/src/icons/Icon";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { fonts } from "@/src/theme";
import { loadSyllabus } from "@/src/witcards/data";
import { useWorld } from "@/src/match/ui/World";
import { chaptersOf, EXAM_SUBJECTS, SUBJECT, type MatchSubjectId, type Syllabus } from "@/src/match/ui/setup/subjects";

const PREFIX: [RegExp, MatchSubjectId][] = [[/-phy-/, "physics"], [/-chem-/, "chemistry"], [/-math/, "maths"]];

/** chapter id -> its subject (the syllabus first - NEET Biology's Botany / Zoology groups - then the id's prefix). */
export function useSubjectOf(): (chapter: string) => MatchSubjectId | null {
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const [syl, setSyl] = useState<Syllabus | null>(null);
  useEffect(() => { let live = true; void loadSyllabus(exam).then((v) => { if (live) setSyl(v); }); return () => { live = false; }; }, [exam]);
  return useMemo(() => {
    const map = new Map<string, MatchSubjectId>();
    for (const id of EXAM_SUBJECTS[exam]) for (const c of chaptersOf(syl, id)) for (const ch of c.chapters) map.set(ch.id, id);
    return (chapter: string) => map.get(chapter) ?? PREFIX.find(([re]) => re.test(chapter))?.[1] ?? null;
  }, [syl, exam]);
}

export function SubjectTabs({ ids, deal, onDeal, width }: { ids: string[]; deal: string[] | null; onDeal: (ids: string[] | null) => void; width: number }) {
  const w = useWorld();
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const subjectOf = useSubjectOf();
  const subs = EXAM_SUBJECTS[exam];
  const inPlay = new Set(ids.map(subjectOf).filter((x): x is MatchSubjectId => !!x));
  const active = new Set((deal ?? ids).map(subjectOf).filter((x): x is MatchSubjectId => !!x));
  const tabW = (Math.min(width, 640) - 24 - 8 * (subs.length - 1)) / subs.length, small = tabW < 110;
  const icon = tabW >= 92, short = tabW < (icon ? 116 : 98); // narrow phones with NEET's four: label only, then a short Chemistry
  const tap = (id: MatchSubjectId) => {
    if (inPlay.size <= 1 || !inPlay.has(id)) return;
    if (deal && active.size === 1 && active.has(id)) { onDeal(null); return; }
    onDeal(ids.filter((c) => subjectOf(c) === id));
  };
  const only = deal && active.size === 1 ? SUBJECT[[...active][0]].name : null;
  return (
    <View testID="match-subject-tabs" style={styles.wrap}>
      <View style={styles.row}>
        {subs.map((id) => {
          const on = active.has(id), can = inPlay.has(id) && inPlay.size > 1;
          return <Pressable key={id} testID={`match-subject-tab-${id}`} accessibilityRole="tab" accessibilityState={{ selected: on, disabled: !can }} aria-selected={on} disabled={!can}
            accessibilityLabel={`${SUBJECT[id].name}${on ? ", in the next round" : inPlay.has(id) ? ", tap to play only this next" : ", not chosen for this game"}`}
            onPress={() => tap(id)} style={({ pressed }) => [styles.tab, on ? [styles.on, { shadowColor: w.accent, shadowOpacity: 0.5, shadowRadius: 10, shadowOffset: { width: 0, height: 4 } }] : styles.off, !inPlay.has(id) ? styles.quiet : null, { transform: [{ scale: pressed && can ? 0.96 : 1 }] }]}>
            {on ? <LinearGradient colors={[w.tab[0], w.tab[1]]} start={{ x: 0.3, y: 0 }} end={{ x: 0.7, y: 1 }} style={[StyleSheet.absoluteFill, styles.r]} /> : null}
            <View pointerEvents="none" style={[styles.gloss, styles.r]}><LinearGradient colors={on ? GLOSS_ON : GLOSS_OFF} style={StyleSheet.absoluteFill} /></View>
            {icon ? <Icon name={SUBJECT[id].icon} size={small ? 14 : 16} color={on ? "#FFFFFF" : w.ink} strokeWidth={2} /> : null}
            <Text numberOfLines={1} allowFontScaling={false} style={[styles.label, { fontSize: small ? 12.5 : 14, color: on ? "#FFFFFF" : w.ink }, on ? styles.labelOn : null]}>{short && id === "chemistry" ? "Chem." : SUBJECT[id].name}</Text>
          </Pressable>;
        })}
      </View>
      {only ? <Text testID="match-subject-next" allowFontScaling={false} style={[styles.note, { color: w.inkSoft }]}>{`Next round: ${only} only · tap it again for all`}</Text> : null}
    </View>
  );
}

const GLOSS_ON = ["rgba(255,255,255,0.5)", "rgba(255,255,255,0)"] as const;
const GLOSS_OFF = ["rgba(255,255,255,0.95)", "rgba(255,255,255,0)"] as const;

const styles = StyleSheet.create({
  wrap: { gap: 6 },
  row: { flexDirection: "row", gap: 8 },
  r: { borderRadius: 999 },
  tab: { flex: 1, minHeight: 44, borderRadius: 999, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, paddingHorizontal: 8, overflow: "visible" },
  on: { borderWidth: 2, borderColor: "#FFFFFF" },
  off: { backgroundColor: "rgba(255,255,255,0.78)", borderWidth: 2, borderColor: "#FFFFFF", shadowColor: "#000", shadowOpacity: 0.08, shadowRadius: 6, shadowOffset: { width: 0, height: 2 } },
  quiet: { opacity: 0.55 },
  gloss: { position: "absolute", left: 6, right: 6, top: 2, height: "48%", overflow: "hidden" },
  label: { fontFamily: fonts.bold },
  labelOn: { textShadowColor: "rgba(80,0,40,0.35)", textShadowRadius: 2, textShadowOffset: { width: 0, height: 1 } },
  note: { fontFamily: fonts.medium, fontSize: 12.5, textAlign: "center" },
});
