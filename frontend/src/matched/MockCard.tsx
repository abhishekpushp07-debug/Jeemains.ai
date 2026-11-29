// The Matched page's "Mocks" tab: the matched questions of several JEE Main shifts in one paper of the website (the
// owner, 30 Nov 2026: 75 questions at most, 25 a subject at most). Each mock is a card in Matched's own colours, drawn
// without moving parts, so a long list stays light. The paper itself (timer, result, analysis, solutions) is the
// website's ordinary paper page.
import React from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { Empty, T } from "@/src/components/ui";
import { Pill } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { GlossWord } from "@/src/components/GlossWord";
import { colors, space, subjectColor } from "@/src/theme";
import { MockSummary, SHORT, shortDay } from "./api";

const INK = colors.custom_matchedInk, LIGHT = colors.custom_glossYellowHi;

/** "21 Jan S1 · 21 Jan S2 · 22 Jan S1"; more than four shifts: the first three and how many more. */
export function shiftsLine(ids: string[]) {
  const words = ids.map(id => `${shortDay(id.slice(0, 10))} S${id.slice(-1)}`);
  return words.length > 4 ? `${words.slice(0, 3).join(" · ")} +${words.length - 3} aur` : words.join(" · ");
}

export function MockCard({ m, onStart }: { m: MockSummary; onStart: () => void }) {
  const id = `matched-mock-${m.id}`;
  const from = m.shifts.length ? `${m.shifts.length} shift${m.shifts.length === 1 ? "" : "s"} se · ${shiftsLine(m.shifts)}` : "JEE Main ke matched sawaal";
  return <View testID={id} style={styles.card}>
    <LinearGradient colors={[colors.custom_matchedFrom, colors.custom_matchedMid, colors.custom_matchedTo]} locations={[0, 0.6, 1]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.ribbon}>
      <LinearGradient pointerEvents="none" colors={[colors.custom_matchedGloss, colors.custom_clear]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.gloss} />
      <View style={styles.badge}>
        <T w="bold" size={8.5} color={INK} style={styles.caps}>MOCK</T>
        <GlossWord testID={`${id}-number`} size={20} look="ink">{m.number ? String(m.number) : "M"}</GlossWord>
      </View>
      <View style={styles.words}>
        <T testID={`${id}-title`} w="heavy" size={17} color={INK} numberOfLines={1}>{m.title}</T>
        <T testID={`${id}-shifts`} w="semibold" size={12} color={INK} numberOfLines={2}>{from}</T>
      </View>
      <View style={styles.seal}><Glyph name="check" size={15} color={LIGHT} stroke={2.6} /></View>
    </LinearGradient>
    <LinearGradient colors={[colors.custom_card, colors.custom_goldSoft]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.body}>
      <View testID={`${id}-subjects`} style={styles.chips}>
        {m.subjects.map(s => <View key={s.name} style={styles.chip}>
          <View style={[styles.dot, { backgroundColor: subjectColor(s.name) }]} />
          <T w="bold" size={12} color={colors.custom_softText}>{SHORT[s.name] || s.name} {s.n}</T>
        </View>)}
      </View>
      <View testID={`${id}-facts`} style={styles.facts}>
        <View style={styles.fact}><T testID={`${id}-questions`} w="heavy" size={19} color={INK}>{m.questions}</T><T size={11} color={INK}>questions</T></View>
        <View style={[styles.fact, styles.factLine]}><T testID={`${id}-minutes`} w="heavy" size={19} color={INK}>{m.minutes}</T><T size={11} color={INK}>minutes</T></View>
        <View style={[styles.fact, styles.factLine]}><T w="heavy" size={19} color={INK}>+4 / −1</T><T size={11} color={INK}>{m.marks} marks</T></View>
      </View>
      {m.paper_id
        ? <Pill testID={`${id}-start`} label="Mock do" iconRight="arrow-right" bg={INK} ink={LIGHT} size="lg" style={styles.cta} onPress={onStart} />
        : <T testID={`${id}-soon`} w="medium" size={12.5} color={colors.custom_softText} style={styles.soon}>Is mock ka paper jald yahan khulega.</T>}
    </LinearGradient>
  </View>;
}

/** The tab itself: a line on what a mock is, then the mocks, the newest first. */
export function MocksList({ mocks, onStart }: { mocks: MockSummary[]; onStart: (m: MockSummary) => void }) {
  if (!mocks.length) return <Empty testID="matched-mocks-empty" icon="file-document-outline" title="Matched mocks jald aayenge"
    body="JEE Main ke kai shifts ke matched sawaal milakar mock banenge: har mock mein zyada se zyada 75 sawaal, har subject se 25." />;
  return <View testID="matched-mocks" style={{ gap: space.md }}>
    <T testID="matched-mocks-line" w="bold" size={12} color={colors.custom_eyebrow} style={styles.eyebrow}>KAI SHIFTS KE MATCHED SAWAAL · EK PAPER MEIN</T>
    {mocks.map(m => <MockCard key={m.id} m={m} onStart={() => onStart(m)} />)}
  </View>;
}

const styles = StyleSheet.create({
  card: { borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLineStrong, overflow: "hidden", backgroundColor: colors.custom_card },
  ribbon: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 76, paddingVertical: 12, paddingHorizontal: 14 },
  gloss: { position: "absolute", left: 0, right: 0, top: 0, height: "56%" },
  badge: { width: 56, height: 56, borderRadius: 28, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colors.custom_matchedLine, backgroundColor: colors.custom_matchedGlass },
  words: { flex: 1, minWidth: 0, gap: 3 },
  seal: { width: 30, height: 30, borderRadius: 15, alignItems: "center", justifyContent: "center", backgroundColor: INK },
  caps: { letterSpacing: 1.4 },
  eyebrow: { letterSpacing: 1.6 },
  body: { gap: space.md, padding: 14 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { flexDirection: "row", alignItems: "center", gap: 6, height: 28, paddingHorizontal: 11, borderRadius: 14, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLine },
  dot: { width: 8, height: 8, borderRadius: 4 },
  facts: { flexDirection: "row", alignItems: "center", minHeight: 62, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_matchedLine, backgroundColor: colors.custom_matchedGlass, paddingVertical: 10 },
  fact: { flex: 1, minWidth: 0, alignItems: "center", gap: 1, paddingHorizontal: 4 },
  factLine: { borderLeftWidth: 1, borderLeftColor: colors.custom_matchedLine },
  cta: { borderRadius: 16 },
  soon: { textAlign: "center" },
});
