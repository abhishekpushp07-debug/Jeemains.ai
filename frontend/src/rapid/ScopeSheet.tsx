// Scope picker (pocket d, REQ-213): "Choose your battleground". JEE: ALL PCM / English / Logical Reasoning; NEET: ALL PCB.
// Whole subjects or single chapters, Class 11 first then Class 12 (Biology under Botany and Zoology), 30 / 50 / 100 cards.
import { useEffect, useMemo, useState } from "react";
import { Modal, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale, RoundButton } from "@/src/glass/Glass";
import { PlanPicker, TagChip } from "@/src/kit/controls";
import { GlossyCTA } from "@/src/kit/feedback";
import { Icon } from "@/src/icons/Icon";
import { Backdrop } from "@/src/background/Backdrop";
import { CARD_COUNTS, CARD_SECONDS, Catalog, EMPTY_SCOPE, Pick } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Subject = Catalog["tabs"][number]["subjects"][number];
const playable = (s: Subject) => s.blocks.flatMap((b) => b.chapters).filter((c) => c.count > 0).map((c) => c.id);
const tickedOf = (picks: Pick[], s: Subject) => (picks.some((p) => p.subject === s.name && !p.chapter) ? playable(s) : picks.filter((p) => p.subject === s.name && p.chapter).map((p) => p.chapter as string));

/** Ticks one chapter; a subject whose every chapter is ticked is kept as one whole subject (the old app's rule). */
function tick(picks: Pick[], s: Subject, id: string): Pick[] {
  const now = tickedOf(picks, s), next = now.includes(id) ? now.filter((c) => c !== id) : [...now, id];
  const all = playable(s), whole = all.length > 0 && all.every((c) => next.includes(c));
  return [...picks.filter((p) => p.subject !== s.name), ...(whole ? [{ subject: s.name, chapter: null }] : next.map((c) => ({ subject: s.name, chapter: c })))];
}

export function ScopeSheet({ open, catalog, picks, count, onClose, onPlay, cup }: {
  open: boolean; catalog: Catalog | null; picks: Pick[]; count: number; onClose: () => void; onPlay: (picks: Pick[], count: number) => void; cup?: boolean;
}) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const [tab, setTab] = useState(0);
  const [draft, setDraft] = useState<Pick[]>(picks);
  const [n, setN] = useState(count);
  const [note, setNote] = useState("");
  useEffect(() => { if (open) { setDraft(picks); setN(count); setNote(""); } }, [open]); // eslint-disable-line react-hooks/exhaustive-deps
  const t = catalog?.tabs[tab];
  const names = useMemo(() => Object.fromEntries((catalog?.tabs ?? []).flatMap((x) => x.subjects.flatMap((s) => s.blocks.flatMap((b) => b.chapters.map((c) => [c.id, c.name]))))), [catalog]);
  const total = useMemo(() => (catalog?.tabs ?? []).flatMap((x) => x.subjects).reduce((sum, s) => sum + (draft.some((p) => p.subject === s.name && !p.chapter) ? s.total
    : s.blocks.flatMap((b) => b.chapters).filter((c) => draft.some((p) => p.chapter === c.id)).reduce((a, c) => a + c.count, 0)), 0), [catalog, draft]);
  const play = () => {
    if (!draft.length) { setNote("Tick chapters, or tap Select all"); return; }
    if (!total) { setNote(EMPTY_SCOPE); return; } // REQ-235: the picker stays open
    onPlay(draft, n);
  };
  const allOn = !!t && t.subjects.every((s) => playable(s).length && draft.some((p) => p.subject === s.name && !p.chapter));
  const toggleAll = () => t && setDraft((d) => [...d.filter((p) => !t.subjects.some((s) => s.name === p.subject)), ...(allOn ? [] : t.subjects.filter((s) => playable(s).length).map((s) => ({ subject: s.name, chapter: null })))]);

  return (
    <Modal visible={open} animationType="slide" onRequestClose={onClose} transparent={false}>
      <View testID="scope-sheet" style={[styles.root, { backgroundColor: colors.surface }]}>
        <Backdrop />
        <View style={[styles.head, { paddingTop: insets.top + 12 }]}>
          <View style={{ flex: 1 }}>
            <T variant="eyebrow" style={{ color: colors.gold }}>{cup ? "KNOCKOUT CUP" : "QUICK PLAY"}</T>
            <T testID="scope-title" variant="title">Choose your battleground</T>
          </View>
          <RoundButton testID="scope-close" accessibilityLabel="Close picker" icon="close" size={40} onPress={onClose} />
        </View>
        {catalog && catalog.tabs.length > 1 ? (
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipRow} testID="scope-tabs">
            {catalog.tabs.map((x, i) => (
              <PressScale key={x.name} testID={`scope-tab-${x.name.toLowerCase().replace(/\s+/g, "-")}`} accessibilityRole="tab" accessibilityState={{ selected: tab === i }} onPress={() => setTab(i)}
                style={[styles.chip, { borderColor: tab === i ? colors.sapphire : colors.hairline, backgroundColor: tab === i ? colors.sapphireFill : colors.glassTop }]}>
                <T variant="label" numberOfLines={1} style={{ color: tab === i ? colors.text : colors.textSecondary }}>{x.name}</T>
              </PressScale>
            ))}
          </ScrollView>
        ) : catalog ? <T testID={`scope-tab-${catalog.tabs[0].name.toLowerCase().replace(/\s+/g, "-")}`} variant="label" tone="secondary" style={styles.single}>{catalog.tabs[0].name}</T> : null}
        <View style={[styles.pad, styles.allRow]}>
          <T variant="caption" tone="tertiary">{draft.length ? `${total.toLocaleString("en-IN")} cards picked` : "Nothing picked"}</T>
          <PressScale testID="scope-select-all" accessibilityRole="button" onPress={toggleAll} style={styles.allBtn}>
            <T variant="label" style={{ color: colors.sapphire }}>{allOn ? "Clear" : "Select all"}</T>
          </PressScale>
        </View>
        {draft.length ? (
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipRow} testID="scope-picked">
            {draft.map((p) => (
              <TagChip key={`${p.subject}:${p.chapter ?? "*"}`} on testID={`scope-picked-${p.chapter ?? p.subject.toLowerCase().replace(/\s+/g, "-")}`}
                label={p.chapter ? names[p.chapter] ?? p.chapter : `All ${p.subject}`} onPress={() => setDraft((d) => d.filter((x) => x !== p))} />
            ))}
          </ScrollView>
        ) : null}
        <ScrollView style={{ flex: 1 }} contentContainerStyle={[styles.pad, { paddingBottom: 24, gap: 8 }]} showsVerticalScrollIndicator={false}>
          {!catalog ? <T variant="callout" tone="secondary">Loading chapters…</T> : t?.subjects.map((s) => {
            const whole = draft.some((p) => p.subject === s.name && !p.chapter);
            const on = tickedOf(draft, s);
            return (
              <View key={s.name} style={styles.subject}>
                <PressScale testID={`scope-subject-${s.name.toLowerCase().replace(/\s+/g, "-")}`} accessibilityRole="checkbox" accessibilityState={{ checked: whole }}
                  onPress={() => setDraft((d) => [...d.filter((p) => p.subject !== s.name), ...(whole ? [] : [{ subject: s.name, chapter: null }])])} style={styles.subjectRow}>
                  <Tick on={whole} />
                  <T variant="headline" style={{ flex: 1 }}>{s.name}</T>
                  <T variant="caption" tone="tertiary">{s.total ? `${s.total.toLocaleString("en-IN")} cards` : "Cards coming soon"}</T>
                </PressScale>
                {s.blocks.map((b) => (
                  <View key={b.heading}>
                    <T variant="eyebrow" tone="tertiary" style={styles.heading}>{b.heading.toUpperCase()}</T>
                    {b.chapters.map((c) => (
                      <PressScale key={c.id} testID={`scope-chapter-${c.id}`} accessibilityRole="checkbox" accessibilityState={{ checked: on.includes(c.id), disabled: !c.count }} disabled={!c.count}
                        onPress={() => setDraft((d) => tick(d, s, c.id))} style={[styles.chapter, { borderBottomColor: colors.hairline, opacity: c.count ? 1 : 0.5 }]}>
                        <Tick on={on.includes(c.id)} small />
                        <T variant="label" style={{ flex: 1 }} numberOfLines={2}>{c.name}</T>
                        <T variant="caption" tone="tertiary">{c.count || "Soon"}</T>
                      </PressScale>
                    ))}
                  </View>
                ))}
              </View>
            );
          })}
        </ScrollView>
        <View style={[styles.foot, { paddingBottom: insets.bottom + 12, borderTopColor: colors.hairline }]}>
          {note ? <T testID="scope-note" variant="callout" style={{ color: colors.ruby }}>{note}</T> : null}
          {cup ? null : <PlanPicker testID="scope-count" value={n} onChange={setN} options={CARD_COUNTS.map((c) => ({ value: c, title: String(c), sub: `cards · ${CARD_SECONDS} s` }))} />}
          <GlossyCTA testID="scope-play" icon="bolt" label={cup ? "USE THESE CHAPTERS · 15 cards a match" : `PLAY · ${n} cards · ${CARD_SECONDS} s`} onPress={play} />
        </View>
      </View>
    </Modal>
  );
}

function Tick({ on, small }: { on: boolean; small?: boolean }) {
  const { colors } = useTheme();
  const s = small ? 20 : 22;
  return (
    <View style={[styles.tick, { width: s, height: s, borderColor: on ? colors.sapphire : colors.hairline, backgroundColor: on ? colors.sapphireFill : "transparent" }]}>
      {on ? <Icon name="check" size={s - 6} color={colors.sapphire} strokeWidth={2.2} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 12, paddingHorizontal: 20, paddingBottom: 12 },
  pad: { paddingHorizontal: 20 },
  chips: { flexGrow: 0, height: 56 },
  chipRow: { gap: 8, paddingHorizontal: 20, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, borderRadius: 18, borderWidth: 1, paddingHorizontal: 16, justifyContent: "center" },
  single: { paddingHorizontal: 20 },
  allRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", minHeight: 44 },
  allBtn: { minHeight: 44, justifyContent: "center", paddingHorizontal: 4 },
  subject: { gap: 2, marginTop: 8 },
  subjectRow: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 48 },
  heading: { marginTop: 10, marginBottom: 2 },
  chapter: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 46, borderBottomWidth: StyleSheet.hairlineWidth },
  tick: { borderRadius: 7, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  foot: { paddingHorizontal: 20, paddingTop: 12, gap: 10, borderTopWidth: StyleSheet.hairlineWidth },
});
