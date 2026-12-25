// Phase 94a (REQ-9403): the exam's subjects as glass chips, several at once. Each chip is a small Home tile: its liquid
// orb (living while chosen, still and dimmed otherwise), the name and a check. No live blur (cards never blur).
import { LinearGradient } from "expo-linear-gradient";
import { memo } from "react";
import { StyleSheet, View } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { LiquidOrb } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { fonts, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { type MatchSubjectId, SUBJECT } from "./subjects";

export function SubjectChips({ ids, on, onToggle, width }: { ids: MatchSubjectId[]; on: MatchSubjectId[]; onToggle: (id: MatchSubjectId) => void; width: number }) {
  const cols = width / ids.length >= 84 ? ids.length : 2; // 4 NEET chips in one row from ~360 wide, else 2 x 2
  const w = (width - (cols - 1) * 10) / cols;
  return (
    <View testID="match-subjects" accessibilityRole="list" style={styles.wrap}>
      {ids.map((id) => <Chip key={id} id={id} on={on.includes(id)} onToggle={onToggle} w={w} />)}
    </View>
  );
}

const Chip = memo(function Chip({ id, on, onToggle, w }: { id: MatchSubjectId; on: boolean; onToggle: (id: MatchSubjectId) => void; w: number }) {
  const { colors } = useTheme();
  const s = SUBJECT[id];
  const hue = useHues()[subjectHueKey(s.group ?? s.syllabus)];
  return (
    <PressScale testID={`match-subject-${id}`} accessibilityRole="checkbox" accessibilityState={{ checked: on }} aria-checked={on} accessibilityLabel={s.name}
      onPress={() => onToggle(id)} style={{ width: w, borderRadius: 20 }}>
      <GlassCard radius={20} tint={on ? hue : undefined} style={styles.chip}>
        <View style={{ opacity: on ? 1 : 0.55 }}>
          <LiquidOrb size={34} tone={s.tone} color={s.color} level={0.56} paused={!on} bubbles={2} autoPause>
            <Icon name={s.icon} size={16} color="#FFFFFF" strokeWidth={1.9} />
          </LiquidOrb>
        </View>
        <T variant="label" numberOfLines={1} style={[styles.name, { color: on ? colors.text : colors.textSecondary }]}>{s.name}</T>
        <View testID={`match-subject-${id}-check`} style={[styles.tick, on ? { backgroundColor: hue.stroke, borderColor: hue.stroke } : { borderColor: colors.hairline }]}>
          {on ? <Icon name="check" size={11} color="#FFFFFF" strokeWidth={2.6} /> : null}
        </View>
      </GlassCard>
    </PressScale>
  );
});

const styles = StyleSheet.create({
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  chip: { minHeight: 92, paddingTop: 14, paddingBottom: 12, paddingHorizontal: 6, alignItems: "center", gap: 8 },
  name: { fontSize: 13.5, lineHeight: 18 },
  tick: { position: "absolute", top: 8, right: 8, width: 18, height: 18, borderRadius: 9, borderWidth: 1.2, alignItems: "center", justifyContent: "center" },
  rim: { borderRadius: 22, padding: 1.5 },
  rimBand: { borderRadius: 22 },
  rimOn: { padding: 2, boxShadow: "0 6px 16px rgba(40,50,120,0.22)" },
  tab: { minHeight: 96, borderRadius: 20.5, paddingTop: 14, paddingBottom: 12, paddingHorizontal: 6, alignItems: "center", gap: 8, overflow: "hidden" },
  gloss: { position: "absolute", left: 0, right: 0, top: 0, height: "45%" },
  orb: { width: 38, height: 38, borderRadius: 19, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: "rgba(255,255,255,0.7)" },
  tabName: { fontSize: 14, lineHeight: 18 },
  count: { position: "absolute", top: 7, right: 7, minWidth: 22, height: 22, borderRadius: 11, paddingHorizontal: 6, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: "#FFFFFF" },
  countT: { color: "#FFFFFF", fontSize: 11.5, lineHeight: 14, fontFamily: fonts.bold, fontVariant: ["tabular-nums"] },
});

// Phase 104 (REQ-10416..10418): the subjects as large glass tabs, each in its own colour (the old portal band colours:
// Physics blue→teal, Chemistry pink→orange, Maths violet→lime; NEET Botany green, Zoology blue). One tab is active; its
// chapters show below. Each tab carries its chosen-chapter count. Cheap: no blur, gradients only, memoised tabs.
export const TAB_BAND: Record<MatchSubjectId, readonly [string, string]> = {
  physics: ["#4F75F3", "#17C6C2"],
  chemistry: ["#EE3FA2", "#FF8C2E"],
  maths: ["#B25AEE", "#A6D52F"],
  botany: ["#7BCB3C", "#1E9A57"],
  zoology: ["#3EA6FF", "#2B4FD0"],
};

export function SubjectTabs({ ids, active, counts, onPick, width }: { ids: MatchSubjectId[]; active: MatchSubjectId; counts: Partial<Record<MatchSubjectId, number>>; onPick: (id: MatchSubjectId) => void; width: number }) {
  const cols = width / ids.length >= 88 ? ids.length : 2; // NEET's 4 tabs in one row from ~380 wide, else 2 x 2
  const w = (width - (cols - 1) * 10) / cols;
  return (
    <View testID="match-subjects" accessibilityRole="tablist" style={styles.wrap}>
      {ids.map((id) => <Tab key={id} id={id} on={id === active} count={counts[id] ?? 0} onPick={onPick} w={w} />)}
    </View>
  );
}

const Tab = memo(function Tab({ id, on, count, onPick, w }: { id: MatchSubjectId; on: boolean; count: number; onPick: (id: MatchSubjectId) => void; w: number }) {
  const { colors } = useTheme();
  const s = SUBJECT[id];
  const band = TAB_BAND[id];
  return (
    <PressScale testID={`match-subject-${id}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} accessibilityLabel={`${s.name}${count ? `, ${count} chosen` : ""}`}
      onPress={() => onPick(id)} style={{ width: w, borderRadius: 22 }}>
      {/* the rim: the subject's band at full strength while active, a faint hairline of it otherwise */}
      <View style={[styles.rim, on && styles.rimOn]}>
        <LinearGradient pointerEvents="none" colors={band} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[StyleSheet.absoluteFill, styles.rimBand, { opacity: on ? 1 : 0.6 }]} />
        <View style={[styles.tab, { backgroundColor: colors.surface }]}>
          <LinearGradient pointerEvents="none" colors={[band[0] + (on ? "40" : "1C"), band[1] + (on ? "33" : "14")]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
          <LinearGradient pointerEvents="none" colors={["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"]} start={{ x: 0.5, y: 0 }} end={{ x: 0.5, y: 1 }} style={styles.gloss} />
          <LinearGradient colors={band} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[styles.orb, { opacity: on ? 1 : 0.85 }]}>
            <Icon name={s.icon} size={18} color="#FFFFFF" strokeWidth={2.1} />
          </LinearGradient>
          <T variant="label" numberOfLines={1} style={[styles.tabName, { color: colors.text }]}>{s.name}</T>
          {count ? (
            <LinearGradient colors={band} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.count}>
              <T testID={`match-subject-${id}-count`} variant="caption" style={styles.countT}>{String(count)}</T>
            </LinearGradient>
          ) : null}
        </View>
      </View>
    </PressScale>
  );
});
