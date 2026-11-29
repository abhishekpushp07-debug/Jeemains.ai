import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { colors, space } from "@/src/theme";
import { An, Drill, LEVEL_TONE, Q, SectionProps, TONE, Tone, index, pc, pick } from "./format";
import { Block, Callout, Foot, LinkButton, Meter, Pills, QChips } from "./parts";
import { Bars } from "./charts";
import { FOUR, LEVEL_FILL, LEVEL_KEYS, countLevels, useLevels } from "./levels";

const LEVELS = ["easy", "moderate", "tough", "unrated"];
const COLS: [string, string, Tone][] = [["correct", "Sahi", "good"], ["incorrect", "Galat", "bad"], ["skipped", "Chhode", "mute"]];
/** One level's row: its key, its name (`short` under the chart's bar), its colour, and the right / wrong / left counts. */
type Row = { key: string; label: string; short: string; fill: string; tone: Tone; x: any };

function Table({ an, name, rows, of, onDrill }: { an: An; name: string; rows: Row[]; of: (q: Q) => string; onDrill: Drill }) {
  const ids = (l: string, o: string) => pick(an, q => of(q) === l && q.outcome === o && (name === "all" || q.subject === name));
  return <>
    <View testID="a2-difficulty-table" style={{ gap: 8 }}>
      {rows.map(({ key: l, label: level, fill, tone: levelTone, x }) => {
        const tried = x.correct + x.incorrect, acc = tried ? Math.round((1000 * x.correct) / tried) / 10 : null;
        return <View key={l} style={styles.level}>
          <View style={styles.levelHead}>
            <View style={[styles.dot, { backgroundColor: fill }]} />
            <T w="heavy" size={14} style={{ flex: 1 }}>{level} <T size={12} color={colors.muted}>({x.count} sawaal)</T></T>
            <T w="heavy" size={13}>Accuracy <T w="mono" size={13}>{pc(acc)}</T></T>
          </View>
          <View style={styles.meter}><Meter value={acc || 0} tone={levelTone} fill={fill} /></View>
          <View style={styles.cells}>
            {COLS.map(([k, label, tone]) => {
              const list = ids(l, k), t = TONE[tone];
              return <Press key={k} testID={`a2-difficulty-${l}-${k}`} disabled={!list.length} onPress={() => onDrill(`${level} · ${label}`, list)} accessibilityLabel={`${level} ${label}: ${x[k]} / ${x.count}. Sawaal dekho`}
                style={[styles.cell, { backgroundColor: t.soft, borderColor: t.line }]}>
                <T w="mono" size={14} color={tone === "mute" ? colors.onSurface : t.ink}>{x[k]}<T w="monoRegular" size={11} color={colors.muted}> / {x.count}</T></T>
                <T size={11} w="bold" color={colors.custom_softText}>{label}</T>
              </Press>;
            })}
          </View>
        </View>;
      })}
    </View>
    <Bars testID="a2-difficulty-chart" height={200} data={rows.map(r => ({ label: r.short, values: [r.x.correct, r.x.incorrect, r.x.skipped] }))}
      series={[{ name: "Sahi", tone: "good" }, { name: "Galat", tone: "bad" }, { name: "Chhode", tone: "mute" }]} />
  </>;
}

function Leak({ leak, onDrill }: { leak: any; onDrill: Drill }) {
  const lost = leak.wrong.length + leak.skipped.length;
  return <Callout testID="a2-leak" icon="water-outline" tone={lost ? "warn" : "good"} title="Leak: Easy sawaal">
    <T size={13} color={colors.custom_softText}>{lost ? `${leak.wrong.length} Easy galat aur ${leak.skipped.length} Easy chhoote. Yahan se ${leak.marks} marks bach sakte the. Easy marks sabse sasta Rank hai.` : "Easy sawaalon mein koi leak nahi mila. Shaandaar!"}</T>
    {lost > 0 ? <LinkButton testID="a2-leak-questions" label={`${lost} sawaal dekho`} icon="arrow-right" onPress={() => onDrill("Leak: Easy sawaal", [...leak.wrong, ...leak.skipped])} /> : null}
  </Callout>;
}

export function Difficulty({ an, onDrill, onOpen }: SectionProps) {
  const d = an.difficulty, byId = index(an), L = an.copy.levels;
  const lv = useLevels(an);
  const [name, setName] = useState("all");
  const levels = name === "all" ? d.all : d.by_subject.find((s: any) => s.name === name)?.levels || d.all;
  const tough: string[] = name === "all" ? d.tough_solved : d.tough_solved.filter((i: string) => byId[i]?.subject === name);
  const from: Record<string, string> = an.copy.level_sources || {};
  const sources = Object.entries(d.sources || {}).map(([k, n]) => `${n} sawaal ${from[k] || k}`).join(", ");
  // The Easy-marks leak is only told when the paper has Easy questions (an all "Not rated" paper has nothing to praise).
  const easy = (d.all?.easy?.count || 0) > 0;
  // Four levels (the website sends each question's `level`): the rows are the student's own answers counted under each
  // level. Else the website's three old keys and its own numbers, exactly as always.
  const counted = lv.four ? countLevels(an, lv, name === "all" ? undefined : name) : null;
  const rows: Row[] = counted ? LEVEL_KEYS.filter(k => counted[k].count).map(k => ({ key: k, label: lv.word(k), short: lv.short(k), fill: LEVEL_FILL[k], tone: "mute", x: counted[k] }))
    : LEVELS.filter(l => levels[l]?.count).map(l => ({ key: l, label: L[l], short: L[l], fill: TONE[LEVEL_TONE[l]].fill, tone: LEVEL_TONE[l], x: levels[l] }));
  const kicker = (lv.four ? FOUR.map(lv.word) : [L.easy, L.moderate, L.tough].filter(Boolean)).join(" · ").toUpperCase() || undefined;
  const note = !lv.four ? `${sources ? `Level kahan se aaya: ${sources}. ` : ""}Jahan data kam hai wahan Not rated likha hai, andaaza nahi lagaya.`
    : lv.look ? "PREVIEW: yeh level namoone ke hain, jeelive.ai ke nahi."
    : `${sources ? `Level kahan se aaya: ${sources}. ` : ""}${counted?.unrated.count ? `Jis sawaal ka level nahi aaya, wahan ${lv.word("unrated")} likha hai.` : ""}`.trim() || undefined;
  return <>
    <Pills id="difficulty-subject" value={name} onChange={setName} items={[["all", "Sab subjects"], ...d.by_subject.map((s: any) => [s.name, s.name] as [string, string])]} />
    {easy ? <Leak leak={d.leak} onDrill={onDrill} /> : null}
    <Block id="difficulty" kicker={kicker} title="Difficulty ke hisaab se" note={note}>
      <Table an={an} name={name} rows={rows} of={lv.four ? lv.of : q => q.difficulty} onDrill={onDrill} />
      {d.unlock && !lv.four ? <Foot testID="a2-difficulty-unlock">{d.unlock.unrated} sawaal abhi Not rated hain. Jaise-jaise aur students yeh paper denge, unka level students ke result se pakka hota jaayega.</Foot> : null}
    </Block>
    {tough.length > 0 ? <Block id="tough-solved" kicker="AAPKI TAAQAT" title={lv.four ? `${lv.word("hard")} aur ${lv.word("extreme")} sawaal jo aapne nikale` : `${L.tough || "Tough"} sawaal jo aapne nikale`}
      note={lv.four ? "Inka tareeka yaad rakho." : "Yeh woh sawaal hain jo zyadatar students se nahi bane. Inka tareeka yaad rakho."}>
      <View style={styles.tough}><Icon name="trophy-outline" size={22} color={colors.custom_gold} /><View style={{ flex: 1 }}><QChips id="tough" ids={tough} an={an} onOpen={onOpen} /></View></View>
    </Block> : null}
  </>;
}

const styles = StyleSheet.create({
  level: { gap: 8, padding: space.md, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_bar },
  levelHead: { flexDirection: "row", alignItems: "center", gap: 8 },
  dot: { width: 9, height: 9, borderRadius: 5 },
  meter: { flexDirection: "row" },
  cells: { flexDirection: "row", gap: 6 },
  cell: { flex: 1, minHeight: 52, borderRadius: 12, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingVertical: 6 },
  tough: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
});
