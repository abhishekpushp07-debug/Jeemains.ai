// The five shapes a question tag can take (./api.ts tells what a tag is). Which tags there are, and every word and
// colour on them, come from our server; these shapes only draw:
//   TagChips   small chips on a question (Solutions, and Analysis > Qs by Qs)
//   TagNotes   short notes under a solution
//   TagJee     the JEE Main question a question matched, under ours in Solutions (the look of Matched's own)
//   TagTables  one table per tag in Analysis > Performance: counted here from the student's own right and wrong answers
//   TagCards   highlight cards in Analysis > Overview, under the Score
// Each draws nothing when the open result has no tags, and a fault inside one hides that one only.
import React, { Component, type PropsWithChildren, useMemo, useState } from "react";
import { StyleSheet, View } from "react-native";
import { Icon, T } from "@/src/components/ui";
import { MathText } from "@/src/components/MathText";
import { colors, space } from "@/src/theme";
import { An, Drill, TONE, index, pc, r1, slug } from "@/src/analysis/format";
import { Block, LinkButton, StatRow, ToneTag } from "@/src/analysis/parts";
import { QuestionBlock } from "@/src/matched/QuestionBlock";
import { BOX, SideHead, cardStyles } from "@/src/matched/parts";
import { Chip, Jee, Note, Table, useTags } from "./api";

const FIRST = 6; // rows of a table shown before "Saare dikhao"

class Quiet extends Component<PropsWithChildren, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: Error) {
    console.error("[tags] a part could not draw:", error);
  }

  render() {
    return this.state.failed ? null : this.props.children;
  }
}

const Chips = ({ chips, testID }: { chips: Chip[]; testID?: string }) => <View testID={testID} style={styles.chips}>
  {chips.map((c, i) => <View key={c.key + i} accessibilityLabel={`${c.name}: ${c.text}`} style={styles.chip}><ToneTag label={c.text} tone={c.tone} /></View>)}
</View>;
export function TagChips({ qid, max = 6, testID }: { qid: string; max?: number; testID?: string }) {
  const chips = useTags()?.questions[qid]?.chips;
  return chips?.length ? <Quiet><Chips chips={chips.slice(0, max)} testID={testID} /></Quiet> : null;
}

const Notes = ({ notes }: { notes: Note[] }) => <View testID="tag-notes" style={styles.list}>
  {notes.map((n, i) => <View key={i} testID={`tag-note-${i}`} style={styles.note}>
    {n.title ? <T w="heavy" size={10.5} color={colors.custom_eyebrow} style={styles.caps}>{n.title.toUpperCase()}</T> : null}
    <MathText testID={`tag-note-text-${i}`} text={n.text} size={14} backgroundColor={colors.custom_bar} />
  </View>)}
</View>;
export function TagNotes({ qid }: { qid: string }) {
  const notes = useTags()?.questions[qid]?.notes;
  return notes?.length ? <Quiet><Notes notes={notes} /></Quiet> : null;
}

const JeeList = ({ jee, qid, width }: { jee: Jee[]; qid: string; width: number }) => <>
  {jee.map((j, i) => <View key={i} testID={`tag-jee-${i}`} style={[cardStyles.panel, cardStyles.jee]}>
    <SideHead label={j.head} tint={colors.custom_flame} detail={j.where} tag={j.tag || undefined} testID={`tag-jee-where-${i}`} />
    <QuestionBlock key={qid + i} side={j.jee} width={Math.max(1, width - 2 * BOX)} testID={`tag-jee-question-${i}`} open paper={colors.custom_flameSoft} />
  </View>)}
</>;
/** `width` = the room the solution card gives a question. The JEE question's own answer and solution are shown too. */
export function TagJee({ qid, width }: { qid: string; width: number }) {
  const jee = useTags()?.questions[qid]?.jee;
  return jee?.length ? <Quiet><JeeList jee={jee} qid={qid} width={width} /></Quiet> : null;
}

const num = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : 0);

function TagTable({ t, an, subject, onDrill }: { t: Table; an: An; subject?: string; onDrill: Drill }) {
  const [all, setAll] = useState(false);
  const rows = useMemo(() => {
    const by = index(an);
    return t.rows.map(r => {
      const qs = r.ids.map(i => by[i]).filter(q => q && (!subject || q.subject === subject));
      const of = (outcome: string) => qs.filter(q => q.outcome === outcome).length;
      const correct = of("correct"), incorrect = of("incorrect"), skipped = of("skipped");
      // As the chapter table counts it: a wrong answer loses its marks and its negative, a left one its marks.
      const lost = qs.reduce((sum, q) => sum + (q.outcome === "incorrect" || q.outcome === "skipped" ? num(q.pos) - num(q.marks) : 0), 0);
      return { name: r.name, ids: qs.map(q => q.id as string), count: qs.length, correct, incorrect, skipped,
        accuracy: correct + incorrect ? r1((100 * correct) / (correct + incorrect)) : null, lost: r1(lost) };
    }).filter(r => r.count);
  }, [t, an, subject]);
  if (!rows.length) return null;
  return <Block id={"tags-" + t.key} kicker={t.kicker || undefined} title={t.title} note={t.note || undefined}>
    <View testID={"a2-tag-table-" + t.key} style={styles.list}>
      {(all ? rows : rows.slice(0, FIRST)).map(r => <StatRow key={r.name} testID={`a2-tag-row-${t.key}-${slug(r.name)}`} title={r.name} onPress={() => onDrill(`${t.title} · ${r.name}`, r.ids)}
        sub={`${r.count} sawaal · ${r.correct} sahi · ${r.incorrect} galat · ${r.skipped} chhode`}>
        <View style={styles.pair}>
          <T size={12} color={colors.custom_softText}>Accuracy <T size={12} w="heavy">{pc(r.accuracy)}</T></T>
          <T size={12} color={colors.custom_softText}>Marks gaye <T size={12} w="heavy" color={r.lost ? TONE.bad.ink : colors.onSurface}>{r.lost ? "−" + r.lost : "0"}</T></T>
        </View>
      </StatRow>)}
    </View>
    {rows.length > FIRST ? <LinkButton testID={`a2-tag-table-more-${t.key}`} label={all ? "Kam dikhao" : `Saare ${rows.length} dikhao`} onPress={() => setAll(!all)} /> : null}
  </Block>;
}

/** `subject` = only that subject's questions are counted (a subject is open in Performance). */
export function TagTables({ an, subject, onDrill }: { an: An; subject?: string; onDrill: Drill }) {
  const tables = useTags()?.tables;
  if (!tables?.length) return null;
  return <Quiet>{tables.map(t => <TagTable key={t.key} t={t} an={an} subject={subject} onDrill={onDrill} />)}</Quiet>;
}

export function TagCards({ an, onDrill }: { an: An; onDrill: Drill }) {
  const cards = useTags()?.cards;
  if (!cards?.length) return null;
  return <Quiet><TagCardList an={an} onDrill={onDrill} /></Quiet>;
}

function TagCardList({ an, onDrill }: { an: An; onDrill: Drill }) {
  const by = index(an);
  return <>{(useTags()?.cards || []).map((c, i) => {
    const ids = c.ids.filter(id => by[id]), t = TONE[c.tone];
    // A card about questions that are not in this attempt (a retry of the mistakes only) says nothing here.
    if (c.ids.length && !ids.length) return null;
    return <View key={i} testID={`a2-tag-card-${i}`} style={[styles.card, { borderColor: t.line, backgroundColor: t.soft }]}>
      <Icon name="star-four-points-outline" size={20} color={t.ink} />
      <View style={styles.cardWords}>
        <T w="heavy" size={15}>{c.title}</T>
        {c.text ? <T size={12.5} color={colors.custom_softText}>{c.text}</T> : null}
        {ids.length ? <LinkButton testID={`a2-tag-card-open-${i}`} label={`${ids.length} sawaal dekho`} icon="arrow-right" onPress={() => onDrill(c.title, ids)} /> : null}
      </View>
    </View>;
  })}</>;
}

const styles = StyleSheet.create({
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { maxWidth: "100%" },
  list: { gap: 8 },
  note: { gap: 4, padding: space.md, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_barLine, backgroundColor: colors.custom_bar },
  caps: { letterSpacing: 1.4 },
  pair: { flexDirection: "row", flexWrap: "wrap", columnGap: 16, rowGap: 2 },
  card: { flexDirection: "row", gap: space.md, padding: 14, borderRadius: 16, borderWidth: 1 },
  cardWords: { flex: 1, minWidth: 0, gap: 2 },
});
